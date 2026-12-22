"""Setting up Guida TV and changing its options."""

from __future__ import annotations

from collections.abc import Generator
from typing import Any
from unittest.mock import patch

import pytest
from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType, InvalidData
from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.test_util.aiohttp import AiohttpClientMocker

from custom_components.guida_tv.const import (
    CONF_CHANNEL_ATTRIBUTE,
    CONF_CHANNELS,
    CONF_DWELL_MINUTES,
    CONF_FILM_MINUTES,
    CONF_GRACE_MINUTES,
    CONF_NAME_OVERRIDES,
    CONF_PLAYERS,
    DOMAIN,
    SKY_API,
)

from .conftest import IRIS, ITALIA_1, K2, RAI_1, fixture

DEFAULT_IDS = {899, 898, 897, 6608, 10464, 10354, 10454, 10467, 10893, 10458, 11342, 319, 12116, 8195}


@pytest.fixture(autouse=True)
def no_setup() -> Generator[None]:
    """The flow alone: setting the entry up is the coordinator tests' job."""
    with patch("custom_components.guida_tv.async_setup_entry", return_value=True):
        yield


def default_of(result: dict[str, Any], key: str) -> Any:
    for marker in result["data_schema"].schema:
        if marker == key:
            return marker.default()
    raise KeyError(key)


def selector_options(result: dict[str, Any], key: str) -> list[dict[str, str]]:
    for marker, sel in result["data_schema"].schema.items():
        if marker == key:
            return sel.config["options"]
    raise KeyError(key)


@pytest.fixture
def sky(sky: AiohttpClientMocker, tivu: AiohttpClientMocker) -> AiohttpClientMocker:
    """The flows list Tivù's channels too."""
    return sky


@pytest.fixture
def sky_only(aioclient_mock: AiohttpClientMocker, tivu_down: AiohttpClientMocker) -> AiohttpClientMocker:
    aioclient_mock.get(f"{SKY_API}/channels", json=fixture("channels.json"))
    return aioclient_mock


async def test_the_user_step_lists_sky_s_channels_with_the_defaults_ticked(
    hass: HomeAssistant, sky: AiohttpClientMocker
) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"
    assert {int(i) for i in default_of(result, CONF_CHANNELS)} == DEFAULT_IDS
    options = selector_options(result, CONF_CHANNELS)
    assert len(options) == 144 + 5
    assert {"value": "10454", "label": "Italia 1 HD"} in options
    # In the order a TV lists them, and the ticked defaults too.
    assert [o["label"] for o in options[:4]] == ["Rai 1 HD", "Rai 1 HD · Tivù", "Rai 2 HD", "Rai 3 HD"]
    assert default_of(result, CONF_CHANNELS)[:2] == ["899", "898"]


async def test_submitting_creates_the_entry_with_default_options(
    hass: HomeAssistant, sky: AiohttpClientMocker
) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_CHANNELS: [str(ITALIA_1), str(RAI_1)]}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Guida TV"
    assert result["data"] == {}
    assert result["options"] == {
        CONF_CHANNELS: [ITALIA_1, RAI_1],
        CONF_PLAYERS: [],
        CONF_CHANNEL_ATTRIBUTE: {},
        CONF_NAME_OVERRIDES: {},
        CONF_FILM_MINUTES: 100,
        CONF_DWELL_MINUTES: 2,
        CONF_GRACE_MINUTES: 30,
    }
    assert len(hass.config_entries.async_entries(DOMAIN)) == 1


async def test_no_channel_is_an_error(hass: HomeAssistant, sky: AiohttpClientMocker) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_CHANNELS: []})
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {CONF_CHANNELS: "no_channels"}


async def test_a_second_setup_aborts(hass: HomeAssistant, sky: AiohttpClientMocker, entry: MockConfigEntry) -> None:
    entry.add_to_hass(hass)
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


async def test_without_sky_the_setup_aborts(hass: HomeAssistant, sky_down: AiohttpClientMocker) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "cannot_connect"


async def options_form(hass: HomeAssistant, entry: MockConfigEntry) -> dict[str, Any]:
    entry.add_to_hass(hass)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "init"
    return result


VALID = {
    CONF_CHANNELS: [str(ITALIA_1), str(IRIS)],
    CONF_PLAYERS: ["media_player.tv"],
    CONF_FILM_MINUTES: 95,
    CONF_DWELL_MINUTES: 1,
    CONF_GRACE_MINUTES: 20,
    "overrides": "Mediaset Italia Uno = Italia 1 HD\nIris = Iris",
    "attributes": "media_player.tv = source",
}


async def test_the_options_save_every_key(
    hass: HomeAssistant, sky: AiohttpClientMocker, entry: MockConfigEntry
) -> None:
    result = await options_form(hass, entry)
    assert {int(i) for i in default_of(result, CONF_CHANNELS)} == {ITALIA_1, IRIS, RAI_1}
    assert default_of(result, CONF_FILM_MINUTES) == 100
    result = await hass.config_entries.options.async_configure(result["flow_id"], VALID)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options == {
        CONF_CHANNELS: [ITALIA_1, IRIS],
        CONF_PLAYERS: ["media_player.tv"],
        CONF_CHANNEL_ATTRIBUTE: {"media_player.tv": "source"},
        CONF_NAME_OVERRIDES: {"mediasetitaliauno": ITALIA_1, "iris": IRIS},
        CONF_FILM_MINUTES: 95,
        CONF_DWELL_MINUTES: 1,
        CONF_GRACE_MINUTES: 20,
    }
    for key in (CONF_FILM_MINUTES, CONF_DWELL_MINUTES, CONF_GRACE_MINUTES):
        assert type(entry.options[key]) is int


async def test_the_options_show_the_saved_overrides(
    hass: HomeAssistant, sky: AiohttpClientMocker, entry: MockConfigEntry
) -> None:
    entry = MockConfigEntry(domain=DOMAIN, data={}, options={
        **entry.options,
        CONF_PLAYERS: ["media_player.tv"],
        CONF_NAME_OVERRIDES: {"mediasetitaliauno": ITALIA_1},
        CONF_CHANNEL_ATTRIBUTE: {"media_player.tv": "source"},
    })
    result = await options_form(hass, entry)
    assert default_of(result, "overrides") == "mediasetitaliauno = Italia 1 HD"
    assert default_of(result, "attributes") == "media_player.tv = source"


@pytest.mark.parametrize(("key", "value"), [
    (CONF_FILM_MINUTES, 29), (CONF_DWELL_MINUTES, -1), (CONF_GRACE_MINUTES, -1),
])
async def test_the_options_reject_out_of_range_times(
    hass: HomeAssistant, sky: AiohttpClientMocker, entry: MockConfigEntry, key: str, value: int
) -> None:
    result = await options_form(hass, entry)
    with pytest.raises(InvalidData):
        await hass.config_entries.options.async_configure(result["flow_id"], {**VALID, key: value})


@pytest.mark.parametrize(("field", "text", "error"), [
    ("overrides", "Mediaset Italia Uno", "bad_override"),
    ("overrides", "Mediaset Italia Uno = Not a channel", "unknown_channel"),
    ("overrides", "Rai Uno = Rai 1 HD", "channel_not_picked"),
    ("attributes", "media_player.other = source", "unknown_player"),
    ("attributes", "media_player.tv", "bad_attribute"),
])
async def test_the_options_check_overrides_and_attributes(
    hass: HomeAssistant, sky: AiohttpClientMocker, entry: MockConfigEntry, field: str, text: str, error: str
) -> None:
    result = await options_form(hass, entry)
    result = await hass.config_entries.options.async_configure(result["flow_id"], {**VALID, field: text})
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {field: error}


async def test_the_options_need_a_channel(
    hass: HomeAssistant, sky: AiohttpClientMocker, entry: MockConfigEntry
) -> None:
    result = await options_form(hass, entry)
    result = await hass.config_entries.options.async_configure(result["flow_id"], {**VALID, CONF_CHANNELS: [], "overrides": ""})
    assert result["errors"] == {CONF_CHANNELS: "no_channels"}


async def test_without_sky_the_options_abort(
    hass: HomeAssistant, sky_down: AiohttpClientMocker, entry: MockConfigEntry
) -> None:
    entry.add_to_hass(hass)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "cannot_connect"


async def test_tivu_s_antenna_channels_are_listed_marked_at_their_antenna_numbers(
    hass: HomeAssistant, sky: AiohttpClientMocker
) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    labels = [o["label"] for o in selector_options(result, CONF_CHANNELS)]
    assert {"value": str(K2), "label": "K2 · Tivù"} in selector_options(result, CONF_CHANNELS)
    # Sky's own Boing stays listed; Tivù's sits next to it, at 40, with K2 at 41.
    at = labels.index("Boing · Tivù")
    assert labels[at + 1] == "K2 · Tivù"
    assert "Boing" in labels
    # Defaults stay Sky's.
    assert not [i for i in default_of(result, CONF_CHANNELS) if int(i) >= 1_000_000]


async def test_without_tivu_the_setup_lists_sky_s_channels(
    hass: HomeAssistant, sky_only: AiohttpClientMocker
) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["type"] is FlowResultType.FORM
    assert len(selector_options(result, CONF_CHANNELS)) == 144


async def test_without_tivu_the_options_still_open_when_no_tivu_channel_is_picked(
    hass: HomeAssistant, sky_only: AiohttpClientMocker, entry: MockConfigEntry
) -> None:
    result = await options_form(hass, entry)
    assert len(selector_options(result, CONF_CHANNELS)) == 144


async def test_without_tivu_the_options_abort_when_a_tivu_channel_is_picked(
    hass: HomeAssistant, sky_only: AiohttpClientMocker
) -> None:
    entry = MockConfigEntry(domain=DOMAIN, title="Guida TV", unique_id=DOMAIN, data={},
                            options={CONF_CHANNELS: [ITALIA_1, K2]})
    entry.add_to_hass(hass)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "cannot_connect"


async def test_an_override_names_the_picked_one_of_two_channels_with_one_name(
    hass: HomeAssistant, sky: AiohttpClientMocker, entry: MockConfigEntry
) -> None:
    result = await options_form(hass, entry)
    tivu_boing = str(1_000_029)
    result = await hass.config_entries.options.async_configure(result["flow_id"], {
        **VALID, CONF_CHANNELS: [str(ITALIA_1), tivu_boing], "overrides": "Boing HD = Boing", "attributes": "",
    })
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options[CONF_NAME_OVERRIDES] == {"boing": 1_000_029}
