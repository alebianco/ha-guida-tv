"""Serves the picked channels' logos from Home Assistant, fetched from Sky once."""

from __future__ import annotations

import logging
from pathlib import Path

import aiohttp
from aiohttp import web
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.http import HomeAssistantView

from .const import LOGO_BASE
from .services import loaded_coordinator

_LOGGER = logging.getLogger(__name__)

VARIANTS = ("dark", "light")
HEADERS = {"Cache-Control": "public, max-age=86400"}
TIMEOUT = aiohttp.ClientTimeout(total=30)


def _read(path: Path) -> bytes | None:
    try:
        return path.read_bytes()
    except FileNotFoundError:
        return None


def _write(path: Path, body: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_suffix(".part")
    partial.write_bytes(body)
    partial.replace(path)


class LogoView(HomeAssistantView):
    """A picked channel's logo. No authentication: an <img> sends no token, and the logos are public."""

    url = "/api/guida_tv/logo/{channel_id}/{variant}"
    name = "api:guida_tv:logo"
    requires_auth = False

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass

    async def get(self, request: web.Request, channel_id: str, variant: str) -> web.Response:
        coordinator = loaded_coordinator(self.hass)
        if variant not in VARIANTS or not channel_id.isdigit() or coordinator is None or coordinator.data is None:
            raise web.HTTPNotFound
        channel = coordinator.data.channels.get(int(channel_id))
        source = (channel.logo_dark if variant == "dark" else channel.logo) if channel else None
        if not source:
            raise web.HTTPNotFound

        path = Path(self.hass.config.path(".storage", "guida_tv_logos", f"{channel.id}_{variant}.png"))
        body = await self.hass.async_add_executor_job(_read, path)
        if body is None:
            body = await self._fetch(source)
            if body is None:
                raise web.HTTPNotFound
            await self.hass.async_add_executor_job(_write, path, body)
        return web.Response(body=body, content_type="image/png", headers=HEADERS)

    async def _fetch(self, source: str) -> bytes | None:
        url = f"{LOGO_BASE}{source}"
        try:
            async with async_get_clientsession(self.hass).get(url, timeout=TIMEOUT) as resp:
                if resp.status != 200 or not resp.content_type.startswith("image/"):
                    _LOGGER.warning("Sky gave no image for %s (%s, %s)", url, resp.status, resp.content_type)
                    return None
                return await resp.read()
        except (aiohttp.ClientError, TimeoutError) as err:
            _LOGGER.warning("Cannot fetch %s: %s", url, err)
            return None
