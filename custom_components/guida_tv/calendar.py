"""A calendar per picked channel, with today's and tomorrow's programmes."""

from __future__ import annotations

from datetime import datetime

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from . import GuidaTvConfigEntry
from .coordinator import GuideCoordinator
from .entity import ChannelEntity
from .model import Channel, Programme, display_title


async def async_setup_entry(
    hass: HomeAssistant, entry: GuidaTvConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(
        GuideChannelCalendar(coordinator, channel)
        for cid in coordinator.channel_ids
        if (channel := coordinator.data.channels.get(cid)) is not None
    )


def calendar_event(p: Programme) -> CalendarEvent:
    """A programme as a calendar event: the description starts with genre · subgenre."""
    kind = " · ".join(x for x in (p.genre, p.subgenre) if x)
    description = "\n\n".join(x for x in (kind, p.synopsis) if x) or None
    return CalendarEvent(start=p.start, end=p.end, summary=display_title(p), description=description,
                         uid=str(p.event_id))


class GuideChannelCalendar(ChannelEntity, CalendarEntity):
    """A picked channel's programmes as calendar events.

    Hidden when created, so a calendar per channel does not crowd the Calendar
    page; automations and cards still use them, and Settings can show one.
    """

    _attr_entity_registry_visible_default = False

    def __init__(self, coordinator: GuideCoordinator, channel: Channel) -> None:
        super().__init__(coordinator, channel, "calendar")

    @property
    def event(self) -> CalendarEvent | None:
        now, nxt = self.coordinator.now_next(self._channel_id, dt_util.utcnow())
        p = now or nxt
        return calendar_event(p) if p else None

    async def async_get_events(self, hass: HomeAssistant, start_date: datetime, end_date: datetime) -> list[CalendarEvent]:
        return [calendar_event(p) for p in self.coordinator.programmes([self._channel_id], start_date, end_date)]
