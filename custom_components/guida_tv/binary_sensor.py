"""The Film sensor of each followed player."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import GuidaTvConfigEntry
from .const import KIND_FILM
from .coordinator import GuideCoordinator
from .entity import PlayerEntity
from .player import PlayerFollower


async def async_setup_entry(
    hass: HomeAssistant, entry: GuidaTvConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(GuidePlayerFilm(coordinator, f) for f in coordinator.followers.values())


class GuidePlayerFilm(PlayerEntity, BinarySensorEntity):
    """On while the player shows a long film, after the dwell and through the grace."""

    def __init__(self, coordinator: GuideCoordinator, follower: PlayerFollower) -> None:
        super().__init__(coordinator, follower, KIND_FILM, "binary_sensor")

    @property
    def is_on(self) -> bool:
        return self.follower.film.on
