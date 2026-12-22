"""Now/next sensors."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from . import GuidaTvConfigEntry
from .const import KIND_PROGRAMME
from .coordinator import GuideCoordinator
from .entity import UNRECORDED, ChannelEntity, PlayerEntity, programme_attributes, state_title
from .model import Channel
from .player import PlayerFollower


async def async_setup_entry(
    hass: HomeAssistant, entry: GuidaTvConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(
        GuideChannelSensor(coordinator, channel)
        for cid in coordinator.channel_ids
        if (channel := coordinator.data.channels.get(cid)) is not None
    )
    async_add_entities(GuidePlayerSensor(coordinator, f) for f in coordinator.followers.values())


class GuideChannelSensor(ChannelEntity, SensorEntity):
    """What is on a picked channel now, and what comes next."""

    _unrecorded_attributes = UNRECORDED

    def __init__(self, coordinator: GuideCoordinator, channel: Channel) -> None:
        super().__init__(coordinator, channel, "sensor")

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(self.coordinator.async_track_boundary(self._channel_id, self.async_write_ha_state))

    @property
    def native_value(self) -> str | None:
        now, _ = self.coordinator.now_next(self._channel_id, dt_util.utcnow())
        return state_title(now)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        now, nxt = self.coordinator.now_next(self._channel_id, dt_util.utcnow())
        return programme_attributes(now, nxt, self.channel)


class GuidePlayerSensor(PlayerEntity, SensorEntity):
    """What a followed player is showing, from its channel's guide."""

    _unrecorded_attributes = UNRECORDED

    def __init__(self, coordinator: GuideCoordinator, follower: PlayerFollower) -> None:
        super().__init__(coordinator, follower, KIND_PROGRAMME, "sensor")

    @property
    def native_value(self) -> str | None:
        return state_title(self.follower.now)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        # The player lets a card that follows this sensor reach the player itself.
        return programme_attributes(self.follower.now, self.follower.next, self.follower.channel) | {
            "player": self.follower.entity_id,
        }
