"""The get_programmes action, and the queries it shares with the card's websocket commands."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime, timedelta
from typing import Any

import voluptuous as vol
from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.util import dt as dt_util

from .const import DOMAIN, GUIDE_TZ
from .coordinator import GuideCoordinator
from .model import CATEGORIES, Programme, display_title, guide_day_bounds, guide_day_of, normalise_name

DAYS = ("today", "tomorrow")


def _one_window(data: dict[str, Any]) -> dict[str, Any]:
    if "day" in data and ("start" in data or "end" in data):
        raise vol.Invalid("give either day or start/end, not both")
    return data


SCHEMA = vol.All(
    vol.Schema({
        vol.Optional("channels"): vol.All(cv.ensure_list, [vol.Any(int, cv.string)]),
        vol.Optional("day"): vol.In(DAYS),
        vol.Optional("start"): cv.datetime,
        vol.Optional("end"): cv.datetime,
        vol.Optional("category"): vol.In(CATEGORIES),
        vol.Optional("genre"): cv.string,
        vol.Optional("title"): cv.string,
    }),
    _one_window,
)


def loaded_coordinator(hass: HomeAssistant) -> GuideCoordinator | None:
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    return entries[0].runtime_data if entries else None


def day_window(day: str, at: datetime) -> tuple[datetime, datetime]:
    today = guide_day_of(at, GUIDE_TZ)
    return guide_day_bounds(today + timedelta(days=DAYS.index(day)), GUIDE_TZ)


def _aware(at: datetime) -> datetime:
    return at if at.tzinfo else at.replace(tzinfo=dt_util.get_default_time_zone())


def programme_dict(p: Programme, coordinator: GuideCoordinator) -> dict[str, Any]:
    channel = coordinator.data.channels.get(p.channel_id) if coordinator.data else None
    return {
        "channel_id": p.channel_id,
        "channel": channel.name if channel else None,
        "title": display_title(p),
        "start": p.start.isoformat(),
        "end": p.end.isoformat(),
        "minutes": p.minutes,
        "genre": p.genre,
        "subgenre": p.subgenre,
        "category": p.category,
        "synopsis": p.synopsis,
    }


def find_programmes(
    coordinator: GuideCoordinator,
    channel_ids: Iterable[int] | None,
    start: datetime,
    end: datetime,
    category: str | None = None,
    genre: str | None = None,
    title: str | None = None,
) -> list[dict[str, Any]]:
    """The programmes on air from ``start`` to ``end``, filtered, as dicts sorted by start."""
    found = coordinator.programmes(channel_ids, start, end)
    if category:
        found = [p for p in found if p.category == category]
    if genre:
        found = [p for p in found if (p.genre or "").casefold() == genre.casefold()]
    if title:
        needle = title.casefold()
        found = [p for p in found if needle in display_title(p).casefold()]
    return [programme_dict(p, coordinator) for p in found]


def _channel_ids(coordinator: GuideCoordinator, wanted: list[int | str] | None) -> list[int] | None:
    if not wanted:
        return None
    channels = coordinator.data.channels.values() if coordinator.data else []
    by_name = {normalise_name(c.name): c.id for c in channels}
    ids = []
    for item in wanted:
        cid = item if isinstance(item, int) else by_name.get(normalise_name(item))
        if cid is None and isinstance(item, str) and item.strip().isdigit():
            cid = int(item)
        if cid is None or cid not in by_name.values():
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="unknown_channel",
                                         translation_placeholders={"channel": str(item)})
        ids.append(cid)
    return ids


async def _get_programmes(call: ServiceCall) -> ServiceResponse:
    coordinator = loaded_coordinator(call.hass)
    if coordinator is None or coordinator.data is None:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="not_loaded")
    data = call.data
    now = dt_util.utcnow()
    if "start" in data or "end" in data:
        start = _aware(data.get("start", now))
        end = _aware(data["end"]) if "end" in data else day_window("tomorrow", now)[1]
    else:
        start, end = day_window(data.get("day", "today"), now)
    return {"programmes": find_programmes(
        coordinator, _channel_ids(coordinator, data.get("channels")), start, end,
        data.get("category"), data.get("genre"), data.get("title"),
    )}


@callback
def async_register_services(hass: HomeAssistant) -> None:
    hass.services.async_register(DOMAIN, "get_programmes", _get_programmes, schema=SCHEMA,
                                 supports_response=SupportsResponse.ONLY)
