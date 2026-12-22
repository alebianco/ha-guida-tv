"""The sensor and the calendar of each picked channel."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from freezegun.api import FrozenDateTimeFactory
from homeassistant.const import EVENT_STATE_CHANGED, STATE_UNAVAILABLE
from homeassistant.core import Event, HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant.common import MockConfigEntry, async_fire_time_changed
from pytest_homeassistant.test_util.aiohttp import AiohttpClientMocker

from custom_components.guida_tv.const import GUIDE_TZ

from .conftest import ITALIA_1

SENSOR = "sensor.guida_tv_channel_italia_1_hd"
CALENDAR = "calendar.guida_tv_channel_italia_1_hd"
DUNE_END = datetime(2026, 12, 21, 23, 35, 34, tzinfo=UTC)


async def setup(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


def changes(hass: HomeAssistant, entity_id: str) -> list[Event]:
    seen: list[Event] = []
    hass.bus.async_listen(EVENT_STATE_CHANGED, lambda e: seen.append(e) if e.data["entity_id"] == entity_id else None)
    return seen


async def test_the_channel_sensor_shows_now_and_next(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory
) -> None:
    await setup(hass, entry)
    state = hass.states.get(SENSOR)
    assert state.state == "Dune"
    a = state.attributes
    assert (a["genre"], a["subgenre"], a["category"], a["channel"]) == ("Film", "Azione", "film", "Italia 1 HD")
    assert a["start"] == "2026-12-21T20:31:34+00:00"
    assert a["end"] == DUNE_END.isoformat()
    assert "Arrakis" in a["synopsis"]
    assert a["next_title"] and a["next_start"] >= a["end"]
    assert {"next_genre", "next_subgenre"} <= set(a)
    assert a["friendly_name"] == "Guida TV Italia 1 HD"

    entity = er.async_get(hass).async_get(SENSOR)
    assert entity.unique_id == f"{entry.entry_id}_channel_{ITALIA_1}"
    assert er.async_get(hass).async_get(CALENDAR).device_id == entity.device_id


async def test_the_state_changes_only_at_a_programme_boundary(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory
) -> None:
    await setup(hass, entry)
    seen = changes(hass, SENSOR)
    middle = datetime(2026, 12, 21, 22, 30, tzinfo=UTC)
    now.move_to(middle)
    async_fire_time_changed(hass, middle)
    await hass.async_block_till_done()
    assert seen == []

    now.move_to(DUNE_END)
    async_fire_time_changed(hass, DUNE_END)
    await hass.async_block_till_done()
    # Sky's few seconds between programmes: Dune stays on, no state is written.
    assert seen == []
    nxt = hass.states.get(SENSOR).attributes["next_start"]
    at = datetime.fromisoformat(nxt)
    assert DUNE_END < at
    now.move_to(at)
    async_fire_time_changed(hass, at)
    await hass.async_block_till_done()
    assert len(seen) == 1
    assert seen[0].data["new_state"].state not in ("Dune", "unknown")


async def test_a_failed_fetch_keeps_the_sensor_available(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory
) -> None:
    await setup(hass, entry)
    sky.clear_requests()
    sky.get("https://apid.sky.it/gtv/v1/channels", status=500)
    sky.get("https://apid.sky.it/gtv/v1/events", status=500)
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert hass.states.get(SENSOR).state == "Dune"


async def test_past_the_stored_guide_the_sensor_is_unavailable(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory
) -> None:
    await setup(hass, entry)
    sky.clear_requests()
    sky.get("https://apid.sky.it/gtv/v1/channels", status=500)
    sky.get("https://apid.sky.it/gtv/v1/events", status=500)
    later = datetime(2026, 12, 23, 6, 30, tzinfo=GUIDE_TZ)
    now.move_to(later)
    async_fire_time_changed(hass, later)
    await hass.async_block_till_done()
    assert hass.states.get(SENSOR).state == STATE_UNAVAILABLE


async def test_the_calendar_lists_tomorrow_s_programmes(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory
) -> None:
    await setup(hass, entry)
    state = hass.states.get(CALENDAR)
    assert state.state == "on"
    assert state.attributes["message"] == "Dune"

    entity = hass.data["entity_components"]["calendar"].get_entity(CALENDAR)
    start = datetime(2026, 12, 22, 6, 0, tzinfo=GUIDE_TZ)
    events = await entity.async_get_events(hass, start, start + timedelta(days=1))
    assert len(events) > 10
    assert all(e.end > start and e.start < start + timedelta(days=1) for e in events)
    films = [e for e in events if e.description.startswith("Film · ")]
    assert films
    dune = (await entity.async_get_events(hass, DUNE_END - timedelta(hours=1), DUNE_END))[0]
    assert dune.summary == "Dune"
    assert dune.description.startswith("Film · Azione\n\n")
    assert "Arrakis" in dune.description


async def test_the_channel_calendars_start_hidden_and_the_sensors_do_not(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory
) -> None:
    # Fifteen channel calendars would crowd the Calendar page; hidden, they still serve automations and cards.
    await setup(hass, entry)
    registry = er.async_get(hass)
    assert registry.async_get(CALENDAR).hidden_by is er.RegistryEntryHider.INTEGRATION
    assert registry.async_get(SENSOR).hidden_by is None
    assert hass.states.get(CALENDAR) is not None
