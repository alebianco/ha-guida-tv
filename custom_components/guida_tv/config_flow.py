"""Config flow for Guida TV."""

from __future__ import annotations

from homeassistant.config_entries import ConfigFlow

from .const import DOMAIN


class GuidaTvConfigFlow(ConfigFlow, domain=DOMAIN):
    """Sets up Guida TV."""

    VERSION = 1
