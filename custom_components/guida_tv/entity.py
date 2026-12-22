"""What every Guida TV entity shares: the device, the naming, the attributes."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util
from homeassistant.util import slugify

from .const import DOMAIN, logo_url
from .coordinator import GuideCoordinator
from .model import Channel, Programme, display_title
from .player import PlayerFollower

# Home Assistant's limit on a state's length.
MAX_STATE = 255

# The logos follow the channel and say nothing a recorded "channel" does not.
UNRECORDED = frozenset({"synopsis", "next_title", "next_start", "next_genre", "next_subgenre", "logo", "logo_dark"})


def _iso(at: datetime | None) -> str | None:
    return at.isoformat() if at else None


def state_title(p: Programme | None) -> str | None:
    return display_title(p)[:MAX_STATE] if p else None


def programme_attributes(now: Programme | None, nxt: Programme | None, channel: Channel | None) -> dict[str, Any]:
    """The attributes of a now/next sensor."""
    return {
        "genre": now.genre if now else None,
        "subgenre": now.subgenre if now else None,
        "category": now.category if now else None,
        "start": _iso(now.start if now else None),
        "end": _iso(now.end if now else None),
        "synopsis": now.synopsis if now else None,
        "channel": channel.name if channel else None,
        "logo": logo_url(channel.id, "light") if channel and channel.logo else None,
        "logo_dark": logo_url(channel.id, "dark") if channel and channel.logo_dark else None,
        "next_title": display_title(nxt) if nxt else None,
        "next_start": _iso(nxt.start if nxt else None),
        "next_genre": nxt.genre if nxt else None,
        "next_subgenre": nxt.subgenre if nxt else None,
    }


class GuidaTvEntity(CoordinatorEntity[GuideCoordinator]):
    """An entity on the one Guida TV device."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: GuideCoordinator, key: str) -> None:
        super().__init__(coordinator)
        entry_id = coordinator.config_entry.entry_id
        self._attr_unique_id = f"{entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry_id)},
            name="Guida TV",
            entry_type=DeviceEntryType.SERVICE,
        )


class ChannelEntity(GuidaTvEntity):
    """An entity about one picked channel, named after it."""

    def __init__(self, coordinator: GuideCoordinator, channel: Channel, platform: str) -> None:
        super().__init__(coordinator, f"channel_{channel.id}")
        self._channel_id = channel.id
        self._attr_name = channel.name
        self.entity_id = f"{platform}.{DOMAIN}_channel_{slugify(channel.name)}"

    @property
    def channel(self) -> Channel | None:
        data = self.coordinator.data
        return data.channels.get(self._channel_id) if data else None

    @property
    def available(self) -> bool:
        """Available while the stored guide covers the present, whether or not the last fetch worked."""
        return self.coordinator.covers(self._channel_id, dt_util.utcnow())


class PlayerEntity(GuidaTvEntity):
    """An entity about one followed player, updated by its follower."""

    def __init__(self, coordinator: GuideCoordinator, follower: PlayerFollower, kind: str, platform: str) -> None:
        super().__init__(coordinator, f"player_{follower.entity_id}_{kind}")
        self.follower = follower
        object_id = follower.entity_id.split(".", 1)[1]
        self.entity_id = f"{platform}.{DOMAIN}_{object_id}_{kind}"
        self._attr_translation_key = f"player_{kind}"
        self._attr_translation_placeholders = {"player": follower.player_name}

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(self.follower.add_listener(self.async_write_ha_state))

    @property
    def available(self) -> bool:
        """Unknown, not unavailable, when the player is on no picked channel."""
        return self.coordinator.data is not None
