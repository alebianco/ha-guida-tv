"""Guida TV: an Italian TV guide for Home Assistant, from Sky Italia's guide."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Guida TV from a config entry."""
    return True
