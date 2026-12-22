"""Config and options flow for Guida TV."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlowWithReload
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    TextSelector,
    TextSelectorConfig,
)

from .const import (
    CONF_CHANNEL_ATTRIBUTE,
    CONF_CHANNELS,
    CONF_DWELL_MINUTES,
    CONF_FILM_MINUTES,
    CONF_GRACE_MINUTES,
    CONF_NAME_OVERRIDES,
    CONF_PLAYERS,
    DEFAULT_CHANNEL_NAMES,
    DEFAULT_DWELL_MINUTES,
    DEFAULT_FILM_MINUTES,
    DEFAULT_GRACE_MINUTES,
    DOMAIN,
)
from .model import Channel, is_tivu, normalise_name, tv_order
from .sky import SkyError
from .source import GuideClient
from .tivu import TivuError

# Form fields that are edited as text and stored as dicts.
FIELD_OVERRIDES = "overrides"
FIELD_ATTRIBUTES = "attributes"


class InvalidLines(Exception):
    """A line of a text field that cannot be saved; the argument is the error key."""


def _channel_selector(channels: list[Channel]) -> SelectSelector:
    return SelectSelector(SelectSelectorConfig(
        options=[SelectOptionDict(value=str(c.id), label=f"{c.name} · Tivù" if is_tivu(c.id) else c.name)
                 for c in channels],
        multiple=True,
    ))


def _minutes(minimum: int, maximum: int) -> NumberSelector:
    return NumberSelector(NumberSelectorConfig(
        min=minimum, max=maximum, step=1, mode=NumberSelectorMode.BOX, unit_of_measurement="min",
    ))


def _pairs(text: str, error: str) -> list[tuple[str, str]]:
    pairs = []
    for line in text.splitlines():
        if not line.strip():
            continue
        left, sep, right = line.partition("=")
        if not sep or not left.strip() or not right.strip():
            raise InvalidLines(error)
        pairs.append((left.strip(), right.strip()))
    return pairs


def parse_overrides(text: str, channels: list[Channel], picked: list[int]) -> dict[str, int]:
    """``TV name = Sky name`` lines as normalised TV name → picked channel id.

    Of two channels with one name (Sky's Boing and Tivù's), the picked one is meant.
    """
    by_name = {normalise_name(c.name): c.id for c in sorted(channels, key=lambda c: c.id in picked)}
    out = {}
    for tv_name, sky_name in _pairs(text, "bad_override"):
        channel_id = by_name.get(normalise_name(sky_name))
        if channel_id is None:
            raise InvalidLines("unknown_channel")
        if channel_id not in picked:
            raise InvalidLines("channel_not_picked")
        out[normalise_name(tv_name)] = channel_id
    return out


def parse_attributes(text: str, players: list[str]) -> dict[str, str]:
    """``media_player.x = attribute`` lines for followed players."""
    out = {}
    for player, attribute in _pairs(text, "bad_attribute"):
        if player not in players:
            raise InvalidLines("unknown_player")
        out[player] = attribute
    return out


async def _guide_channels(flow: ConfigFlow | OptionsFlowWithReload, picked: list[int]) -> list[Channel]:
    """Sky's and Tivù's channels. Without Tivù, Sky's alone, unless a Tivù channel is picked."""
    client = GuideClient(async_get_clientsession(flow.hass))
    channels = await client.sky.channels()
    try:
        channels += await client.tivu.channels()
    except TivuError:
        if any(is_tivu(i) for i in picked):
            raise
    return tv_order(channels)


class GuidaTvConfigFlow(ConfigFlow, domain=DOMAIN):
    """Picks the channels; everything else is in the options."""

    VERSION = 1

    def __init__(self) -> None:
        self._channels: list[Channel] = []

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> GuidaTvOptionsFlow:
        return GuidaTvOptionsFlow()

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        if not self._channels:
            try:
                self._channels = await _guide_channels(self, [])
            except SkyError:
                return self.async_abort(reason="cannot_connect")

        errors: dict[str, str] = {}
        if user_input is not None:
            picked = [int(i) for i in user_input.get(CONF_CHANNELS, [])]
            if picked:
                return self.async_create_entry(title="Guida TV", data={}, options={
                    CONF_CHANNELS: picked,
                    CONF_PLAYERS: [],
                    CONF_CHANNEL_ATTRIBUTE: {},
                    CONF_NAME_OVERRIDES: {},
                    CONF_FILM_MINUTES: DEFAULT_FILM_MINUTES,
                    CONF_DWELL_MINUTES: DEFAULT_DWELL_MINUTES,
                    CONF_GRACE_MINUTES: DEFAULT_GRACE_MINUTES,
                })
            errors[CONF_CHANNELS] = "no_channels"

        wanted = {normalise_name(n) for n in DEFAULT_CHANNEL_NAMES}
        defaults = [str(c.id) for c in self._channels if not is_tivu(c.id) and normalise_name(c.name) in wanted]
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({
                vol.Required(CONF_CHANNELS, default=defaults): _channel_selector(self._channels),
            }),
            errors=errors,
        )


class GuidaTvOptionsFlow(OptionsFlowWithReload):
    """Channels, followed players, name overrides and the Film sensor's times."""

    def __init__(self) -> None:
        self._channels: list[Channel] = []

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if not self._channels:
            try:
                self._channels = await _guide_channels(self, self.config_entry.options.get(CONF_CHANNELS, []))
            except SkyError:
                return self.async_abort(reason="cannot_connect")
        names = {c.id: c.name for c in self._channels}
        current = self.config_entry.options

        errors: dict[str, str] = {}
        if user_input is not None:
            picked = [int(i) for i in user_input.get(CONF_CHANNELS, [])]
            players = list(user_input.get(CONF_PLAYERS, []))
            if not picked:
                errors[CONF_CHANNELS] = "no_channels"
            try:
                overrides = parse_overrides(user_input.get(FIELD_OVERRIDES, ""), self._channels, picked)
            except InvalidLines as err:
                errors[FIELD_OVERRIDES] = str(err)
            try:
                attributes = parse_attributes(user_input.get(FIELD_ATTRIBUTES, ""), players)
            except InvalidLines as err:
                errors[FIELD_ATTRIBUTES] = str(err)
            if not errors:
                return self.async_create_entry(data={
                    CONF_CHANNELS: picked,
                    CONF_PLAYERS: players,
                    CONF_CHANNEL_ATTRIBUTE: attributes,
                    CONF_NAME_OVERRIDES: overrides,
                    CONF_FILM_MINUTES: int(user_input[CONF_FILM_MINUTES]),
                    CONF_DWELL_MINUTES: int(user_input[CONF_DWELL_MINUTES]),
                    CONF_GRACE_MINUTES: int(user_input[CONF_GRACE_MINUTES]),
                })

        overrides_text = "\n".join(
            f"{tv} = {names.get(cid, cid)}" for tv, cid in current.get(CONF_NAME_OVERRIDES, {}).items()
        )
        attributes_text = "\n".join(f"{p} = {a}" for p, a in current.get(CONF_CHANNEL_ATTRIBUTE, {}).items())
        schema = vol.Schema({
            vol.Required(CONF_CHANNELS, default=[str(i) for i in current.get(CONF_CHANNELS, [])]):
                _channel_selector(self._channels),
            vol.Optional(CONF_PLAYERS, default=current.get(CONF_PLAYERS, [])):
                EntitySelector(EntitySelectorConfig(domain="media_player", multiple=True)),
            vol.Required(CONF_FILM_MINUTES, default=current.get(CONF_FILM_MINUTES, DEFAULT_FILM_MINUTES)):
                _minutes(30, 600),
            vol.Required(CONF_DWELL_MINUTES, default=current.get(CONF_DWELL_MINUTES, DEFAULT_DWELL_MINUTES)):
                _minutes(0, 60),
            vol.Required(CONF_GRACE_MINUTES, default=current.get(CONF_GRACE_MINUTES, DEFAULT_GRACE_MINUTES)):
                _minutes(0, 240),
            vol.Optional(FIELD_OVERRIDES, default=overrides_text): TextSelector(TextSelectorConfig(multiline=True)),
            vol.Optional(FIELD_ATTRIBUTES, default=attributes_text): TextSelector(TextSelectorConfig(multiline=True)),
        })
        if user_input is not None:
            schema = self.add_suggested_values_to_schema(schema, user_input)
        return self.async_show_form(step_id="init", data_schema=schema, errors=errors)
