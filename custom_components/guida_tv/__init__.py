"""Guida TV: Sky Italia's TV guide, with Tivù's for the antenna channels Sky lacks, in Home Assistant."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.util import dt as dt_util
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.typing import ConfigType

from .const import CONF_CHANNELS, CONF_PLAYERS, DOMAIN, KIND_FILM, KIND_PROGRAMME
from .coordinator import GuideCoordinator
from .logos import LogoView
from .player import PlayerFollower
from .services import async_register_services
from .watch import async_register_watch
from .source import GuideClient
from .websocket import async_register_websocket

PLATFORMS: list[Platform] = [Platform.BINARY_SENSOR, Platform.CALENDAR, Platform.SENSOR]

type GuidaTvConfigEntry = ConfigEntry[GuideCoordinator]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register the action and the card's websocket commands, once per start."""
    async_register_services(hass)
    async_register_watch(hass)
    async_register_websocket(hass)
    hass.http.register_view(LogoView(hass))
    return True


def _prune_entities(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Remove the entities of channels no longer picked and players no longer followed."""
    eid = entry.entry_id
    wanted = {f"{eid}_channel_{c}" for c in entry.options.get(CONF_CHANNELS, [])} | {
        f"{eid}_player_{p}_{kind}" for p in entry.options.get(CONF_PLAYERS, []) for kind in (KIND_PROGRAMME, KIND_FILM)
    }
    registry = er.async_get(hass)
    for entity in er.async_entries_for_config_entry(registry, eid):
        if (entity.platform == DOMAIN and entity.unique_id.startswith((f"{eid}_channel_", f"{eid}_player_"))
                and entity.unique_id not in wanted):
            registry.async_remove(entity.entity_id)


async def async_setup_entry(hass: HomeAssistant, entry: GuidaTvConfigEntry) -> bool:
    """Load the stored guide, fetch a fresh one if it is not, and set up the entities."""
    coordinator = GuideCoordinator(hass, entry, GuideClient(async_get_clientsession(hass)))
    await coordinator.async_load_stored()
    if coordinator.stored_is_fresh(dt_util.utcnow()):
        coordinator.use_stored(dt_util.utcnow())
    else:
        await coordinator.async_refresh()
    if coordinator.data is None:
        raise ConfigEntryNotReady("The guide is unavailable and nothing is stored")
    entry.runtime_data = coordinator
    _prune_entities(hass, entry)
    entry.async_on_unload(coordinator.async_start_rollover())
    for player in entry.options.get(CONF_PLAYERS, []):
        follower = PlayerFollower(hass, coordinator, player, dict(entry.options))
        coordinator.followers[player] = follower
        entry.async_on_unload(follower.start())
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: GuidaTvConfigEntry) -> bool:
    """Unload the entities."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
