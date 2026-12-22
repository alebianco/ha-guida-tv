"""Websocket commands for the Guida TV card."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.util import dt as dt_util

from .model import CATEGORIES, tv_order
from .services import DAYS, day_window, find_programmes, loaded_coordinator


def logo_url(channel_id: int, variant: str) -> str:
    return f"/api/guida_tv/logo/{channel_id}/{variant}"


@callback
@websocket_api.websocket_command({vol.Required("type"): "guida_tv/channels"})
def ws_channels(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """The picked channels in the order a TV lists them, with their logo URLs."""
    coordinator = loaded_coordinator(hass)
    if coordinator is None or coordinator.data is None:
        connection.send_error(msg["id"], "not_loaded", "Guida TV is not loaded")
        return
    channels = coordinator.data.channels
    connection.send_result(msg["id"], [
        {
            "id": c.id,
            "name": c.name,
            "logo": logo_url(c.id, "light") if c.logo else None,
            "logo_dark": logo_url(c.id, "dark") if c.logo_dark else None,
        }
        for c in tv_order(channels[cid] for cid in coordinator.channel_ids if cid in channels)
    ])


@callback
@websocket_api.websocket_command({
    vol.Required("type"): "guida_tv/programmes",
    vol.Required("day"): vol.In(DAYS),
    vol.Optional("channel_id"): int,
    vol.Optional("category"): vol.In(CATEGORIES),
})
def ws_programmes(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """The programmes of a guide day, for one channel or all, as the action returns them."""
    coordinator = loaded_coordinator(hass)
    if coordinator is None or coordinator.data is None:
        connection.send_error(msg["id"], "not_loaded", "Guida TV is not loaded")
        return
    start, end = day_window(msg["day"], dt_util.utcnow())
    ids = [msg["channel_id"]] if "channel_id" in msg else None
    connection.send_result(msg["id"], find_programmes(coordinator, ids, start, end, msg.get("category")))


@callback
def async_register_websocket(hass: HomeAssistant) -> None:
    websocket_api.async_register_command(hass, ws_channels)
    websocket_api.async_register_command(hass, ws_programmes)
