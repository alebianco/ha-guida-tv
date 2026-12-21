"""Guida TV: Sky Italia's TV guide in Home Assistant."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .coordinator import GuideCoordinator
from .sky import SkyClient

PLATFORMS: list[Platform] = [Platform.CALENDAR, Platform.SENSOR]

type GuidaTvConfigEntry = ConfigEntry[GuideCoordinator]


async def async_setup_entry(hass: HomeAssistant, entry: GuidaTvConfigEntry) -> bool:
    """Load the stored guide, fetch a fresh one, and set up the entities."""
    coordinator = GuideCoordinator(hass, entry, SkyClient(async_get_clientsession(hass)))
    await coordinator.async_load_stored()
    await coordinator.async_refresh()
    if coordinator.data is None:
        raise ConfigEntryNotReady("Sky's guide is unavailable and nothing is stored")
    entry.runtime_data = coordinator
    entry.async_on_unload(coordinator.async_start_rollover())
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: GuidaTvConfigEntry) -> bool:
    """Unload the entities."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
