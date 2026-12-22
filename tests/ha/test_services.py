"""The get_programmes action and the card's websocket commands."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

import pytest
import voluptuous as vol
from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.setup import async_setup_component
from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.test_util.aiohttp import AiohttpClientMocker
from pytest_homeassistant.typing import WebSocketGenerator

from custom_components.guida_tv.const import DOMAIN, GUIDE_TZ

from .conftest import IRIS, ITALIA_1, RAI_1

TOMORROW = (datetime(2026, 12, 22, 6, 0, tzinfo=GUIDE_TZ), datetime(2026, 12, 23, 6, 0, tzinfo=GUIDE_TZ))
KEYS = {"channel_id", "channel", "title", "start", "end", "minutes", "genre", "subgenre", "category", "synopsis"}


async def setup(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def get(hass: HomeAssistant, **data: Any) -> list[dict[str, Any]]:
    response = await hass.services.async_call(DOMAIN, "get_programmes", data, blocking=True, return_response=True)
    return response["programmes"]


async def test_tomorrow_s_films(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory
) -> None:
    await setup(hass, entry)
    films = await get(hass, day="tomorrow", category="film")
    assert films
    assert {p["category"] for p in films} == {"film"}
    assert set(films[0]) == KEYS
    for p in films:
        start, end = datetime.fromisoformat(p["start"]), datetime.fromisoformat(p["end"])
        assert start < TOMORROW[1] and end > TOMORROW[0]
    assert [p["start"] for p in films] == sorted(p["start"] for p in films)
    # It airs twice: the afternoon and, after midnight, still in tomorrow's guide day.
    showings = [p for p in films if p["title"] == "Fermati, o mamma spara"]
    assert {p["channel"] for p in showings} == {"Iris HD"}
    assert 1 in {datetime.fromisoformat(p["start"]).astimezone(GUIDE_TZ).hour for p in showings}
    assert "Dune" not in [p["title"] for p in films]


async def test_a_title_search_ignores_case(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory
) -> None:
    await setup(hass, entry)
    [dune] = await get(hass, title="dune")
    assert (dune["title"], dune["channel_id"], dune["genre"], dune["minutes"]) == ("Dune", ITALIA_1, "Film", 184)


async def test_channels_by_id_or_name_and_a_window(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory
) -> None:
    await setup(hass, entry)
    start = datetime(2026, 12, 21, 21, 0, tzinfo=GUIDE_TZ)
    got = await get(hass, channels=[ITALIA_1, "Rai 1"], start=start.isoformat(),
                    end=(start + timedelta(hours=1)).isoformat())
    assert {p["channel_id"] for p in got} == {ITALIA_1, RAI_1}
    assert "Dune" in [p["title"] for p in got]
    assert await get(hass, channels=["Iris"], genre="film", day="today") == await get(
        hass, channels=[IRIS], genre="FILM", day="today")


async def test_by_default_today(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory
) -> None:
    await setup(hass, entry)
    assert await get(hass) == await get(hass, day="today")


async def test_day_and_start_together_are_refused(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory
) -> None:
    await setup(hass, entry)
    with pytest.raises(vol.Invalid, match="day"):
        await get(hass, day="today", start="2026-12-21T21:00:00+01:00")


async def test_an_unknown_channel_is_refused(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory
) -> None:
    await setup(hass, entry)
    with pytest.raises(ServiceValidationError) as err:
        await get(hass, channels=["Canale 5"])
    assert err.value.translation_key == "unknown_channel"
    assert err.value.translation_placeholders == {"channel": "Canale 5"}


async def test_with_nothing_loaded_the_action_is_refused(hass: HomeAssistant) -> None:
    assert await async_setup_component(hass, DOMAIN, {})
    with pytest.raises(ServiceValidationError) as err:
        await get(hass, day="today")
    assert err.value.translation_key == "not_loaded"


async def test_the_websocket_lists_the_channels_with_logos(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory,
    hass_ws_client: WebSocketGenerator,
) -> None:
    await setup(hass, entry)
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "guida_tv/channels"})
    msg = await client.receive_json()
    assert msg["success"]
    # Picked as Italia 1, Iris, Rai 1: served in the antenna's order.
    assert [c["id"] for c in msg["result"]] == [RAI_1, ITALIA_1, IRIS]
    assert msg["result"][1] == {
        "id": ITALIA_1,
        "name": "Italia 1 HD",
        "logo": f"/api/guida_tv/logo/{ITALIA_1}/light",
        "logo_dark": f"/api/guida_tv/logo/{ITALIA_1}/dark",
    }


async def test_the_websocket_programmes_of_a_channel_today(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory,
    hass_ws_client: WebSocketGenerator,
) -> None:
    await setup(hass, entry)
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "guida_tv/programmes", "day": "today", "channel_id": ITALIA_1})
    msg = await client.receive_json()
    assert msg["success"]
    dune = next(p for p in msg["result"] if p["title"] == "Dune")
    assert dune["category"] == "film"
    assert {p["channel_id"] for p in msg["result"]} == {ITALIA_1}

    await client.send_json_auto_id({"type": "guida_tv/programmes", "day": "tomorrow", "category": "film"})
    msg = await client.receive_json()
    assert msg["success"]
    assert {p["category"] for p in msg["result"]} == {"film"}
    assert {p["channel_id"] for p in msg["result"]} >= {IRIS}


async def test_the_websocket_without_a_loaded_entry_is_an_error(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator
) -> None:
    assert await async_setup_component(hass, DOMAIN, {})
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "guida_tv/channels"})
    msg = await client.receive_json()
    assert not msg["success"]
    assert msg["error"]["code"] == "not_loaded"
