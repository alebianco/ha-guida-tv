"""Fetches the guide, keeps the last good one, and tells entities when a programme ends."""

from __future__ import annotations

import logging
from collections.abc import Callable, Iterable
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.helpers.event import async_track_point_in_utc_time
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import (
    CONF_CHANNELS,
    DOMAIN,
    GUIDE_TZ,
    LOOKBACK,
    RETRY_FIRST,
    RETRY_MAX,
    ROLLOVER,
    STORE_VERSION,
    UPDATE_INTERVAL,
)
from .model import Channel, Programme, guide_day_bounds, guide_day_of, is_tivu, now_and_next
from .sky import SkyError
from .source import GuideClient

if TYPE_CHECKING:
    from .player import PlayerFollower

_LOGGER = logging.getLogger(__name__)


@dataclass
class Guide:
    """The picked channels and their programmes, sorted by start."""

    channels: dict[int, Channel]
    programmes: dict[int, list[Programme]]
    fetched_at: datetime


def _guide_to_json(guide: Guide) -> dict[str, Any]:
    def programme(p: Programme) -> dict[str, Any]:
        d = asdict(p)
        d["start"], d["end"] = p.start.isoformat(), p.end.isoformat()
        return d

    return {
        "fetched_at": guide.fetched_at.isoformat(),
        "channels": [asdict(c) for c in guide.channels.values()],
        "programmes": [programme(p) for ps in guide.programmes.values() for p in ps],
    }


def _guide_from_json(data: object) -> Guide | None:
    """The stored guide, or None when the store holds nothing usable."""
    if not isinstance(data, dict):
        return None
    try:
        channels = {c["id"]: Channel(**c) for c in data["channels"]}
        programmes: dict[int, list[Programme]] = {cid: [] for cid in channels}
        for d in data["programmes"]:
            p = Programme(**{**d, "start": datetime.fromisoformat(d["start"]),
                             "end": datetime.fromisoformat(d["end"])})
            programmes.setdefault(p.channel_id, []).append(p)
        for ps in programmes.values():
            ps.sort(key=lambda p: p.start)
        return Guide(channels, programmes, datetime.fromisoformat(data["fetched_at"]))
    except (KeyError, TypeError, ValueError) as err:
        _LOGGER.warning("Ignoring the stored guide: %s", err)
        return None


def _next_rollover(at: datetime) -> datetime:
    local = at.astimezone(GUIDE_TZ)
    today = datetime.combine(local.date(), ROLLOVER, tzinfo=GUIDE_TZ)
    return today if local < today else datetime.combine(local.date() + timedelta(days=1), ROLLOVER, tzinfo=GUIDE_TZ)


class GuideCoordinator(DataUpdateCoordinator[Guide]):
    """Fetches today's and tomorrow's guide days for the picked channels."""

    config_entry: ConfigEntry

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, client: GuideClient) -> None:
        super().__init__(hass, _LOGGER, config_entry=entry, name=DOMAIN, update_interval=UPDATE_INTERVAL)
        self._client = client
        self._store: Store[dict[str, Any]] = Store(hass, STORE_VERSION, f"{DOMAIN}.{entry.entry_id}")
        self._retry: timedelta | None = None
        # Set up by __init__: one per followed player, keyed by entity id.
        self.followers: dict[str, PlayerFollower] = {}

    @property
    def channel_ids(self) -> list[int]:
        return list(self.config_entry.options.get(CONF_CHANNELS, []))

    async def async_load_stored(self) -> None:
        """Start from the stored guide, if there is one."""
        stored = _guide_from_json(await self._store.async_load())
        if stored is not None:
            self.data = stored

    def stored_is_fresh(self, at: datetime) -> bool:
        """Whether the stored guide can stand in for a fetch at ``at``.

        It was fetched less than UPDATE_INTERVAL ago, with no rollover since,
        and holds every picked channel.
        """
        if self.data is None:
            return False
        fetched = self.data.fetched_at
        return (
            at - UPDATE_INTERVAL < fetched <= at
            and _next_rollover(fetched) > at
            and set(self.channel_ids) <= set(self.data.programmes)
        )

    def use_stored(self, at: datetime) -> None:
        """Answer from the stored guide; the next fetch is due UPDATE_INTERVAL after it was fetched."""
        assert self.data is not None
        self.update_interval = self.data.fetched_at + UPDATE_INTERVAL - at

    async def _async_update_data(self) -> Guide:
        ids = self.channel_ids
        now = dt_util.utcnow()
        today = guide_day_of(now, GUIDE_TZ)
        start = guide_day_bounds(today, GUIDE_TZ)[0]
        end = guide_day_bounds(today + timedelta(days=1), GUIDE_TZ)[1]
        try:
            channels = await self._client.channels(tivu=any(is_tivu(i) for i in ids))
            programmes = await self._client.events(ids, start - LOOKBACK, end)
            if ids and not programmes:
                raise SkyError("events: no programme for the picked channels")
        except SkyError as err:
            self._retry = min(self._retry * 2, RETRY_MAX) if self._retry else RETRY_FIRST
            self.update_interval = self._retry
            if self.data is None:
                raise UpdateFailed(f"The guide is unavailable: {err}") from err
            raise UpdateFailed(f"The guide is unavailable, keeping the stored one: {err}") from err
        self._retry = None
        self.update_interval = UPDATE_INTERVAL

        by_id = {c.id: c for c in channels}
        guide = Guide(
            channels={cid: by_id[cid] for cid in ids if cid in by_id},
            programmes={cid: [] for cid in ids},
            fetched_at=now,
        )
        for p in programmes:
            if p.channel_id in guide.programmes and p.end > start:
                guide.programmes[p.channel_id].append(p)
        await self._store.async_save(_guide_to_json(guide))
        return guide

    @callback
    def async_start_rollover(self) -> CALLBACK_TYPE:
        """Refresh soon after 06:00 Rome every day, when the guide day rolls over."""
        unsub: CALLBACK_TYPE | None = None

        @callback
        def fire(at: datetime) -> None:
            nonlocal unsub
            self.hass.async_create_task(self.async_request_refresh())
            unsub = async_track_point_in_utc_time(self.hass, fire, _next_rollover(at + timedelta(seconds=1)))

        unsub = async_track_point_in_utc_time(self.hass, fire, _next_rollover(dt_util.utcnow()))

        @callback
        def stop() -> None:
            if unsub is not None:
                unsub()

        return stop

    def now_next(self, channel_id: int, at: datetime) -> tuple[Programme | None, Programme | None]:
        if self.data is None:
            return None, None
        return now_and_next(self.data.programmes.get(channel_id, []), at)

    def covers(self, channel_id: int, at: datetime) -> bool:
        """Whether the stored guide reaches over ``at`` on the channel."""
        ps = self.data.programmes.get(channel_id) if self.data else None
        return bool(ps) and ps[0].start <= at < max(p.end for p in ps)

    def programmes(self, channel_ids: Iterable[int] | None, start: datetime, end: datetime) -> list[Programme]:
        """The programmes on air at any time from ``start`` to ``end``, sorted by start."""
        if self.data is None:
            return []
        ids = self.data.programmes.keys() if channel_ids is None else channel_ids
        found = [p for cid in ids for p in self.data.programmes.get(cid, []) if p.start < end and p.end > start]
        return sorted(found, key=lambda p: (p.start, p.channel_id))

    def _next_boundary(self, channel_id: int, after: datetime) -> datetime | None:
        if self.data is None:
            return None
        times = (t for p in self.data.programmes.get(channel_id, []) for t in (p.start, p.end) if t > after)
        return min(times, default=None)

    @callback
    def async_track_boundary(self, channel_id: int, action: Callable[[], None]) -> CALLBACK_TYPE:
        """Call ``action`` at each programme start and end on the channel."""
        timer: CALLBACK_TYPE | None = None

        @callback
        def arm(after: datetime | None = None) -> None:
            nonlocal timer
            if timer is not None:
                timer()
                timer = None
            at = self._next_boundary(channel_id, max(after or dt_util.utcnow(), dt_util.utcnow()))
            if at is not None:
                timer = async_track_point_in_utc_time(self.hass, fire, at)

        @callback
        def fire(at: datetime) -> None:
            nonlocal timer
            timer = None
            action()
            arm(at)

        stop_listening = self.async_add_listener(arm)
        arm()

        @callback
        def stop() -> None:
            stop_listening()
            if timer is not None:
                timer()

        return stop
