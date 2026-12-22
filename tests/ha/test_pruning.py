"""Entities of channels no longer picked and players no longer followed are removed."""

from __future__ import annotations

from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.test_util.aiohttp import AiohttpClientMocker

from custom_components.guida_tv.const import CONF_CHANNELS, CONF_PLAYERS, DOMAIN

from .conftest import ITALIA_1, PICKED

BOING = 6628  # once picked, now not


def register(hass: HomeAssistant, entry: MockConfigEntry, platform: str, key: str,
             integration: str = DOMAIN) -> str:
    return er.async_get(hass).async_get_or_create(
        platform, integration, f"{entry.entry_id}_{key}", config_entry=entry if integration == DOMAIN else None,
    ).entity_id


async def setup(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def test_an_unpicked_channel_s_sensor_and_calendar_are_removed(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory
) -> None:
    entry.add_to_hass(hass)
    stale = [register(hass, entry, "sensor", f"channel_{BOING}"), register(hass, entry, "calendar", f"channel_{BOING}")]
    kept = register(hass, entry, "sensor", f"channel_{ITALIA_1}")
    await setup(hass, entry)
    registry = er.async_get(hass)
    assert [e for e in stale if registry.async_get(e)] == []
    assert registry.async_get(kept) is not None
    assert hass.states.get(kept).state == "Dune"
    assert len([e for e in er.async_entries_for_config_entry(registry, entry.entry_id)
                if e.unique_id.endswith(tuple(f"_channel_{c}" for c in PICKED))]) == 2 * len(PICKED)


async def test_an_unfollowed_player_s_entities_are_removed_and_a_followed_one_s_kept(
    hass: HomeAssistant, sky: AiohttpClientMocker, now: FrozenDateTimeFactory
) -> None:
    entry = MockConfigEntry(domain=DOMAIN, title="Guida TV", unique_id=DOMAIN, data={},
                            options={CONF_CHANNELS: PICKED, CONF_PLAYERS: ["media_player.tv"]})
    entry.add_to_hass(hass)
    stale = [register(hass, entry, "sensor", "player_media_player.old_tv_programme"),
             register(hass, entry, "binary_sensor", "player_media_player.old_tv_film")]
    kept = register(hass, entry, "binary_sensor", "player_media_player.tv_film")
    # A followed player whose id starts like another's is not mistaken for it.
    stale.append(register(hass, entry, "binary_sensor", "player_media_player.tv_2_film"))
    await setup(hass, entry)
    registry = er.async_get(hass)
    assert [e for e in stale if registry.async_get(e)] == []
    assert registry.async_get(kept) is not None


async def test_other_integrations_entities_are_left_alone(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory
) -> None:
    entry.add_to_hass(hass)
    other = register(hass, entry, "sensor", f"channel_{BOING}", integration="other")
    await setup(hass, entry)
    assert er.async_get(hass).async_get(other) is not None
