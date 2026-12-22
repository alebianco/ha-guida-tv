"""The watch action: switch an LG webOS TV to a picked channel, by the TV's own name for it.

Home Assistant's LG integration switches channel only by the TV's own name or number, and
the TV spells names its own way ("Italia1 HD" for Sky's "Italia 1 HD"). The list of the
TV's channels lives in that integration's client, read here without changing it.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

import voluptuous as vol
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import entity_registry as er

from .const import CONF_NAME_OVERRIDES, DOMAIN
from .model import Channel, normalise_name
from .services import _channel_ids

WEBOS = "webostv"

SCHEMA = vol.Schema({
    vol.Required("entity_id"): cv.entity_id,
    vol.Required("channel"): vol.Any(int, cv.string),
})


def _is_hd(name: str) -> bool:
    return name.strip().lower().endswith("hd")


def tv_channel_name(channel: Channel, tv_channels: Iterable[Mapping[str, Any]],
                    overrides: Mapping[str, int]) -> str | None:
    """The TV's name for a channel: one an override gives it first, then the same name, HD as Sky has it."""
    names = [n for c in tv_channels if isinstance(n := c.get("channelName"), str) and n.strip()]
    overridden = {normalise_name(name) for name, cid in overrides.items() if cid == channel.id}
    for name in names:
        if normalise_name(name) in overridden:
            return name
    key = normalise_name(channel.name)
    same = [name for name in names if normalise_name(name) == key]
    return next((name for name in same if _is_hd(name) == _is_hd(channel.name)), same[0] if same else None)


def _webos_channels(hass: HomeAssistant, entity_id: str) -> list[Mapping[str, Any]] | None:
    """The channel list the LG integration holds for a player, None until the TV has sent it."""
    registered = er.async_get(hass).async_get(entity_id)
    entry = hass.config_entries.async_get_entry(registered.config_entry_id) if registered and registered.config_entry_id else None
    if entry is None or entry.domain != WEBOS:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="not_webos",
                                     translation_placeholders={"player": entity_id})
    client = getattr(getattr(entry, "runtime_data", None), "client", None)
    return getattr(getattr(client, "tv_state", None), "channels", None)


async def _watch(call: ServiceCall) -> None:
    hass = call.hass
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    coordinator = entries[0].runtime_data if entries else None
    if coordinator is None or coordinator.data is None:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="not_loaded")
    [channel_id] = _channel_ids(coordinator, [call.data["channel"]])
    channel = coordinator.data.channels[channel_id]
    player = call.data["entity_id"]
    tv_channels = _webos_channels(hass, player)
    if not tv_channels:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="no_channel_list",
                                     translation_placeholders={"player": player})
    name = tv_channel_name(channel, tv_channels, entries[0].options.get(CONF_NAME_OVERRIDES, {}))
    if name is None:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="not_on_tv",
                                     translation_placeholders={"channel": channel.name, "player": player})
    await hass.services.async_call("media_player", "play_media", {
        "entity_id": player, "media_content_type": "channel", "media_content_id": name,
    }, blocking=True)


def async_register_watch(hass: HomeAssistant) -> None:
    hass.services.async_register(DOMAIN, "watch", _watch, schema=SCHEMA)
