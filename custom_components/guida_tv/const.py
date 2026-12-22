"""Constants for Guida TV."""

from __future__ import annotations

from datetime import time, timedelta
from zoneinfo import ZoneInfo

DOMAIN = "guida_tv"

# The guide's own clock: a guide day runs 06:00 to 06:00 in Rome.
GUIDE_TZ = ZoneInfo("Europe/Rome")
ROLLOVER = time(6, 5)

SKY_API = "https://apid.sky.it/gtv/v1"
SKY_ENV = "DTH"
LOGO_BASE = "https://guidatv.sky.it"
TIVU_HOST = "https://services.tivulaguida.it"
TIVU_API = f"{TIVU_HOST}/api/epg"

UPDATE_INTERVAL = timedelta(hours=6)
RETRY_FIRST = timedelta(minutes=5)
RETRY_MAX = timedelta(hours=1)
# Sky's events query filters on start time, so a fetch starts this much
# earlier to catch the programme already running at the guide day's start.
LOOKBACK = timedelta(hours=4)

STORE_VERSION = 1

# The entities of a followed player, by the kind in their unique id.
KIND_PROGRAMME = "programme"
KIND_FILM = "film"

CONF_CHANNELS = "channels"
CONF_PLAYERS = "players"
CONF_CHANNEL_ATTRIBUTE = "channel_attribute"
CONF_NAME_OVERRIDES = "name_overrides"
CONF_FILM_MINUTES = "film_minutes"
CONF_DWELL_MINUTES = "dwell_minutes"
CONF_GRACE_MINUTES = "grace_minutes"

DEFAULT_FILM_MINUTES = 100
DEFAULT_DWELL_MINUTES = 2
DEFAULT_GRACE_MINUTES = 30

# Pre-ticked in the config flow, matched on normalised names.
DEFAULT_CHANNEL_NAMES = (
    "Rai 1", "Rai 2", "Rai 3", "Rai Movie",
    "Rete 4", "Canale 5", "Italia 1", "Iris", "Cine34", "20Mediaset", "27Twentyseven",
    "La7", "Nove", "TV8",
)


def logo_url(channel_id: int, variant: str) -> str:
    """Where Home Assistant serves a picked channel's logo: variant is "light" or "dark"."""
    return f"/api/guida_tv/logo/{channel_id}/{variant}"
