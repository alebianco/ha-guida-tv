"""The programme and Film sensors of a followed media player."""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.const import STATE_OFF, STATE_ON, STATE_UNKNOWN
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant.common import MockConfigEntry, async_fire_time_changed
from pytest_homeassistant.test_util.aiohttp import AiohttpClientMocker

from custom_components.guida_tv.const import CONF_CHANNEL_ATTRIBUTE, CONF_NAME_OVERRIDES, CONF_PLAYERS, GUIDE_TZ

from .conftest import IRIS

PLAYER = "media_player.tv"
PROGRAMME = "sensor.guida_tv_tv_programme"
FILM = "binary_sensor.guida_tv_tv_film"
DUNE_END = datetime(2026, 12, 22, 0, 35, 34, tzinfo=GUIDE_TZ)


def rome(day: int, hour: int, minute: int = 0) -> datetime:
    return datetime(2026, 12, day, hour, minute, tzinfo=GUIDE_TZ)


@pytest.fixture
def followed(entry: MockConfigEntry) -> MockConfigEntry:
    return MockConfigEntry(domain=entry.domain, unique_id=entry.unique_id, data={},
                           options={**entry.options, CONF_PLAYERS: [PLAYER]})


def tv(hass: HomeAssistant, title: str | None = "Italia1 HD", state: str = STATE_ON, **extra: Any) -> None:
    attributes = {"friendly_name": "TV", **extra}
    if title is not None:
        attributes |= {"media_content_type": "channel", "media_title": title}
    hass.states.async_set(PLAYER, state, attributes)


async def setup(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def tick(hass: HomeAssistant, freezer: FrozenDateTimeFactory, at: datetime) -> None:
    freezer.move_to(at)
    async_fire_time_changed(hass, at)
    await hass.async_block_till_done()


async def test_the_player_s_channel_drives_both_sensors(
    hass: HomeAssistant, followed: MockConfigEntry, sky: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    freezer.move_to(rome(21, 21, 40))
    tv(hass)
    await setup(hass, followed)
    programme = hass.states.get(PROGRAMME)
    assert programme.state == "Dune"
    assert programme.attributes["channel"] == "Italia 1 HD"
    assert programme.attributes["friendly_name"] == "Guida TV TV programme"
    assert programme.attributes["logo"] == "/api/guida_tv/logo/10454/light"
    assert programme.attributes["logo_dark"] == "/api/guida_tv/logo/10454/dark"
    assert programme.attributes["player"] == PLAYER
    assert hass.states.get(FILM).state == STATE_OFF

    await tick(hass, freezer, rome(21, 21, 41))
    assert hass.states.get(FILM).state == STATE_OFF
    await tick(hass, freezer, rome(21, 21, 42))
    assert hass.states.get(FILM).state == STATE_ON

    registry = er.async_get(hass)
    assert registry.async_get(PROGRAMME).unique_id == f"{followed.entry_id}_player_{PLAYER}_programme"
    assert registry.async_get(FILM).unique_id == f"{followed.entry_id}_player_{PLAYER}_film"


@pytest.mark.parametrize("title", ["HDMI 1", "Canale 5 HD"])
async def test_an_unmatched_or_unpicked_channel_is_unknown_and_logged_once(
    hass: HomeAssistant, followed: MockConfigEntry, sky: AiohttpClientMocker, freezer: FrozenDateTimeFactory,
    caplog: pytest.LogCaptureFixture, title: str,
) -> None:
    caplog.set_level(logging.INFO)
    freezer.move_to(rome(21, 21, 40))
    tv(hass, title)
    await setup(hass, followed)
    for volume in (0.1, 0.2, 0.3):
        tv(hass, title, volume_level=volume)
        await hass.async_block_till_done()
    await tick(hass, freezer, rome(21, 21, 45))
    assert hass.states.get(PROGRAMME).state == STATE_UNKNOWN
    assert hass.states.get(PROGRAMME).attributes["channel"] is None
    assert hass.states.get(PROGRAMME).attributes["logo"] is None
    assert hass.states.get(FILM).state == STATE_OFF
    assert sum(title in r.getMessage() for r in caplog.records) == 1


async def test_a_name_override_matches(
    hass: HomeAssistant, followed: MockConfigEntry, sky: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    entry = MockConfigEntry(domain=followed.domain, unique_id=followed.unique_id, data={},
                            options={**followed.options, CONF_NAME_OVERRIDES: {"mediasetiris": IRIS}})
    freezer.move_to(rome(21, 21, 40))
    tv(hass, "Mediaset Iris")
    await setup(hass, entry)
    assert hass.states.get(PROGRAMME).attributes["channel"] == "Iris HD"


async def test_a_configured_attribute_carries_the_channel(
    hass: HomeAssistant, followed: MockConfigEntry, sky: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    entry = MockConfigEntry(domain=followed.domain, unique_id=followed.unique_id, data={},
                            options={**followed.options, CONF_CHANNEL_ATTRIBUTE: {PLAYER: "source"}})
    freezer.move_to(rome(21, 21, 40))
    tv(hass, None, source="Italia 1")
    await setup(hass, entry)
    assert hass.states.get(PROGRAMME).state == "Dune"


async def test_media_channel_wins_over_the_title(
    hass: HomeAssistant, followed: MockConfigEntry, sky: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    freezer.move_to(rome(21, 21, 40))
    hass.states.async_set(PLAYER, STATE_ON, {"media_channel": "Italia 1 HD", "media_title": "Dune",
                                             "media_content_type": "tvshow"})
    await setup(hass, followed)
    assert hass.states.get(PROGRAMME).state == "Dune"


async def test_turning_the_player_off_turns_film_off_at_once(
    hass: HomeAssistant, followed: MockConfigEntry, sky: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    freezer.move_to(rome(21, 21, 40))
    tv(hass)
    await setup(hass, followed)
    await tick(hass, freezer, rome(21, 21, 42))
    assert hass.states.get(FILM).state == STATE_ON
    tv(hass, state=STATE_OFF)
    await hass.async_block_till_done()
    assert hass.states.get(FILM).state == STATE_OFF
    assert hass.states.get(PROGRAMME).state == STATE_UNKNOWN


async def test_leaving_live_tv_turns_film_off_at_once(
    hass: HomeAssistant, followed: MockConfigEntry, sky: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    freezer.move_to(rome(21, 21, 40))
    tv(hass)
    await setup(hass, followed)
    await tick(hass, freezer, rome(21, 21, 42))
    hass.states.async_set(PLAYER, STATE_ON, {"media_content_type": "app", "media_title": "Netflix"})
    await hass.async_block_till_done()
    assert hass.states.get(FILM).state == STATE_OFF


async def test_zapping_in_the_grace_turns_film_off_at_once(
    hass: HomeAssistant, followed: MockConfigEntry, sky: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    freezer.move_to(rome(21, 22, 0))
    tv(hass)
    await setup(hass, followed)
    await tick(hass, freezer, rome(21, 22, 2))
    assert hass.states.get(FILM).state == STATE_ON

    await tick(hass, freezer, DUNE_END)
    assert hass.states.get(FILM).state == STATE_ON
    assert hass.states.get(PROGRAMME).state == "Dune"  # until the next programme starts
    await tick(hass, freezer, rome(22, 0, 50))
    assert hass.states.get(FILM).state == STATE_ON
    assert hass.states.get(PROGRAMME).state != "Dune"

    tv(hass, "Iris HD")
    await hass.async_block_till_done()
    assert hass.states.get(FILM).state == STATE_OFF


async def test_the_grace_ends_on_its_own(
    hass: HomeAssistant, followed: MockConfigEntry, sky: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    freezer.move_to(rome(21, 22, 0))
    tv(hass)
    await setup(hass, followed)
    await tick(hass, freezer, rome(21, 22, 2))
    await tick(hass, freezer, DUNE_END)
    assert hass.states.get(FILM).state == STATE_ON
    await tick(hass, freezer, rome(22, 1, 5).replace(second=34))
    assert hass.states.get(FILM).state == STATE_OFF


async def test_the_grace_outlasts_the_short_tg_after_a_film(
    hass: HomeAssistant, followed: MockConfigEntry, sky: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    # Rai 1: Natale senza babbo to 23:40, then a 5-minute Tg1, then the next programme.
    freezer.move_to(rome(22, 22, 0))
    tv(hass, "Rai 1")
    await setup(hass, followed)
    await tick(hass, freezer, rome(22, 22, 2))
    assert hass.states.get(FILM).state == STATE_ON
    await tick(hass, freezer, rome(22, 23, 43))
    assert hass.states.get(FILM).state == STATE_ON
    await tick(hass, freezer, rome(22, 23, 50))
    assert hass.states.get(FILM).state == STATE_ON
    await tick(hass, freezer, rome(23, 0, 10))
    assert hass.states.get(FILM).state == STATE_OFF
