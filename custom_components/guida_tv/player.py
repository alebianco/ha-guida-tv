"""Follows a media player's channel for its programme and Film sensors."""

from __future__ import annotations

import logging
from collections.abc import Callable
from datetime import datetime, timedelta
from typing import Any

from homeassistant.const import STATE_OFF, STATE_STANDBY, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import CALLBACK_TYPE, Event, EventStateChangedData, HomeAssistant, State, callback
from homeassistant.helpers.event import async_track_point_in_utc_time, async_track_state_change_event
from homeassistant.util import dt as dt_util

from .const import (
    CONF_CHANNEL_ATTRIBUTE,
    CONF_DWELL_MINUTES,
    CONF_FILM_MINUTES,
    CONF_GRACE_MINUTES,
    CONF_NAME_OVERRIDES,
    DEFAULT_DWELL_MINUTES,
    DEFAULT_FILM_MINUTES,
    DEFAULT_GRACE_MINUTES,
)
from .coordinator import GuideCoordinator
from .film import FilmState, FilmTracker
from .model import Channel, Programme, match_channel

_LOGGER = logging.getLogger(__name__)

NOT_WATCHING = {STATE_OFF, STATE_STANDBY, STATE_UNAVAILABLE, STATE_UNKNOWN}


def channel_name(state: State | None, attribute: str | None) -> str | None:
    """The channel name a player reports: the configured attribute, else media_channel, else a channel's title."""
    if state is None or state.state in NOT_WATCHING:
        return None
    attrs = state.attributes
    if attribute:
        value = attrs.get(attribute)
    elif attrs.get("media_channel"):
        value = attrs.get("media_channel")
    elif attrs.get("media_content_type") == "channel":
        value = attrs.get("media_title")
    else:
        value = None
    return value.strip() or None if isinstance(value, str) else None


class PlayerFollower:
    """One followed player: its matched channel, the programmes on it, and the Film state."""

    def __init__(self, hass: HomeAssistant, coordinator: GuideCoordinator, entity_id: str,
                 options: dict[str, Any]) -> None:
        self.hass = hass
        self.coordinator = coordinator
        self.entity_id = entity_id
        self._attribute: str | None = options.get(CONF_CHANNEL_ATTRIBUTE, {}).get(entity_id)
        self._overrides: dict[str, int] = options.get(CONF_NAME_OVERRIDES, {})
        self._tracker = FilmTracker(
            min_minutes=options.get(CONF_FILM_MINUTES, DEFAULT_FILM_MINUTES),
            dwell=timedelta(minutes=options.get(CONF_DWELL_MINUTES, DEFAULT_DWELL_MINUTES)),
            grace=timedelta(minutes=options.get(CONF_GRACE_MINUTES, DEFAULT_GRACE_MINUTES)),
        )
        self._grace = timedelta(minutes=options.get(CONF_GRACE_MINUTES, DEFAULT_GRACE_MINUTES))
        self.channel: Channel | None = None
        self.now: Programme | None = None
        self.next: Programme | None = None
        self.film = FilmState(False, None)
        self._listeners: list[Callable[[], None]] = []
        self._unmatched_logged: set[str] = set()
        self._wake: CALLBACK_TYPE | None = None
        self._boundary: CALLBACK_TYPE | None = None
        self._boundary_channel: int | None = None

    @property
    def player_name(self) -> str:
        state = self.hass.states.get(self.entity_id)
        return state.name if state else self.entity_id.split(".", 1)[1]

    @callback
    def add_listener(self, action: Callable[[], None]) -> CALLBACK_TYPE:
        self._listeners.append(action)

        @callback
        def remove() -> None:
            self._listeners.remove(action)

        return remove

    @callback
    def start(self) -> CALLBACK_TYPE:
        """Follow the player and the guide until the returned callback is called."""
        stop_state = async_track_state_change_event(self.hass, [self.entity_id], self._on_state)
        stop_guide = self.coordinator.async_add_listener(self._update)
        self._update()

        @callback
        def stop() -> None:
            stop_state()
            stop_guide()
            for unsub in (self._wake, self._boundary):
                if unsub is not None:
                    unsub()
            self._wake = self._boundary = None

        return stop

    @callback
    def _on_state(self, event: Event[EventStateChangedData]) -> None:
        self._update()

    def _match(self, name: str | None) -> Channel | None:
        if name is None or self.coordinator.data is None:
            return None
        picked = list(self.coordinator.data.channels.values())
        channel = match_channel(name, picked, self._overrides)
        if channel is None and name not in self._unmatched_logged:
            self._unmatched_logged.add(name)
            _LOGGER.info(
                "%s is on '%s', which matches no picked channel; add the channel or a name override "
                "in Guida TV's options if it should", self.entity_id, name,
            )
        return channel

    def _previous(self, channel_id: int, at: datetime) -> Programme | None:
        ended = [p for p in self.coordinator.programmes([channel_id], at - self._grace, at) if p.end <= at]
        return max(ended, key=lambda p: p.end, default=None)

    @callback
    def _update(self, *_: Any) -> None:
        at = dt_util.utcnow()
        name = channel_name(self.hass.states.get(self.entity_id), self._attribute)
        self.channel = self._match(name)
        cid = self.channel.id if self.channel else None
        self.now, self.next = self.coordinator.now_next(cid, at) if cid is not None else (None, None)
        previous = self._previous(cid, at) if cid is not None else None
        self.film = self._tracker.update(at, cid, self.now, previous)

        if self._wake is not None:
            self._wake()
            self._wake = None
        if self.film.wake_at is not None:
            self._wake = async_track_point_in_utc_time(self.hass, self._woken, self.film.wake_at)
        if cid != self._boundary_channel:
            if self._boundary is not None:
                self._boundary()
            self._boundary = self.coordinator.async_track_boundary(cid, self._update) if cid is not None else None
            self._boundary_channel = cid

        for action in list(self._listeners):
            action()

    @callback
    def _woken(self, _: datetime) -> None:
        self._wake = None
        self._update()
