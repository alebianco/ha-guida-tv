"""The watch action: switch an LG webOS TV to a picked channel by the TV's own name for it."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant.common import MockConfigEntry, async_mock_service
from pytest_homeassistant.test_util.aiohttp import AiohttpClientMocker

from custom_components.guida_tv.const import CONF_NAME_OVERRIDES, DOMAIN

from .conftest import ITALIA_1

TV = "media_player.tv"
LG_CHANNELS = [
    {"channelName": "Rai 1", "channelNumber": "1", "channelId": "rai1"},
    {"channelName": "Italia1", "channelNumber": "6", "channelId": "it1-sd"},
    {"channelName": "Italia1 HD", "channelNumber": "506", "channelId": "it1-hd"},
]


async def setup(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


def lg_tv(hass: HomeAssistant, channels: list[dict[str, Any]] | None, domain: str = "webostv") -> None:
    """A media player whose config entry holds a webOS client, the way the LG integration keeps it."""
    tv_entry = MockConfigEntry(domain=domain)
    tv_entry.add_to_hass(hass)
    tv_entry.runtime_data = SimpleNamespace(client=SimpleNamespace(tv_state=SimpleNamespace(channels=channels)))
    er.async_get(hass).async_get_or_create("media_player", domain, "tv", config_entry=tv_entry, suggested_object_id="tv")


async def watch(hass: HomeAssistant, channel: int | str) -> None:
    await hass.services.async_call(DOMAIN, "watch", {"entity_id": TV, "channel": channel}, blocking=True)


@pytest.mark.parametrize("channel", [ITALIA_1, "Italia 1 HD"])
async def test_watch_asks_the_tv_for_its_own_name_preferring_hd(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, channel: int | str
) -> None:
    await setup(hass, entry)
    lg_tv(hass, LG_CHANNELS)
    calls = async_mock_service(hass, "media_player", "play_media")
    await watch(hass, channel)
    assert len(calls) == 1
    assert calls[0].data == {"entity_id": TV, "media_content_type": "channel", "media_content_id": "Italia1 HD"}


async def test_a_name_override_finds_the_tv_s_name(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker
) -> None:
    entry = MockConfigEntry(domain=entry.domain, unique_id=entry.unique_id, data={},
                            options={**entry.options, CONF_NAME_OVERRIDES: {"Italia Uno": ITALIA_1}})
    await setup(hass, entry)
    lg_tv(hass, [{"channelName": "Italia Uno", "channelNumber": "6", "channelId": "x"}])
    calls = async_mock_service(hass, "media_player", "play_media")
    await watch(hass, ITALIA_1)
    assert calls[0].data["media_content_id"] == "Italia Uno"


@pytest.mark.parametrize(("domain", "channels", "key"), [
    ("cast", LG_CHANNELS, "not_webos"),
    ("webostv", None, "no_channel_list"),
    ("webostv", [{"channelName": "Rai 1", "channelNumber": "1", "channelId": "rai1"}], "not_on_tv"),
])
async def test_watch_says_why_it_cannot_switch(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker,
    domain: str, channels: list[dict[str, Any]] | None, key: str,
) -> None:
    await setup(hass, entry)
    lg_tv(hass, channels, domain)
    calls = async_mock_service(hass, "media_player", "play_media")
    with pytest.raises(ServiceValidationError) as raised:
        await watch(hass, ITALIA_1)
    assert raised.value.translation_key == key
    assert not calls


async def test_watch_refuses_a_channel_that_is_not_picked(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker
) -> None:
    await setup(hass, entry)
    lg_tv(hass, LG_CHANNELS)
    with pytest.raises(ServiceValidationError) as raised:
        await watch(hass, "Canale 5 HD")
    assert raised.value.translation_key == "unknown_channel"
