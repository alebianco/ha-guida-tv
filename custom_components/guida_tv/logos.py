"""Serves the picked channels' logos from Home Assistant, fetched from Sky or Tivù once."""

from __future__ import annotations

import logging
import os
import tempfile
from pathlib import Path

import aiohttp
from aiohttp import web
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.http import HomeAssistantView

from .const import LOGO_BASE, TIVU_HOST
from .model import is_tivu
from .services import loaded_coordinator

_LOGGER = logging.getLogger(__name__)

VARIANTS = ("dark", "light")
HEADERS = {"Cache-Control": "public, max-age=86400"}
TIMEOUT = aiohttp.ClientTimeout(total=30)
MAX_BYTES = 512 * 1024


def _read(path: Path) -> bytes | None:
    try:
        return path.read_bytes()
    except FileNotFoundError:
        return None


def _write(path: Path, body: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # A name of its own per write: two first requests for one logo must not share a file.
    fd, partial = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".part")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(body)
        os.replace(partial, path)
    except BaseException:
        Path(partial).unlink(missing_ok=True)
        raise


class LogoView(HomeAssistantView):
    """A picked channel's logo. No authentication: an <img> sends no token, and the logos are public."""

    url = "/api/guida_tv/logo/{channel_id}/{variant}"
    name = "api:guida_tv:logo"
    requires_auth = False

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass

    async def get(self, request: web.Request, channel_id: str, variant: str) -> web.Response:
        coordinator = loaded_coordinator(self.hass)
        if variant not in VARIANTS or not (channel_id.isascii() and channel_id.isdigit()) or coordinator is None or coordinator.data is None:
            raise web.HTTPNotFound
        channel = coordinator.data.channels.get(int(channel_id))
        source = (channel.logo_dark if variant == "dark" else channel.logo) if channel else None
        # Logo paths are absolute paths on the source's own host; anything else is not fetched.
        if not source or not source.startswith("/") or source.startswith("//"):
            raise web.HTTPNotFound

        path = Path(self.hass.config.path(".storage", "guida_tv_logos", f"{channel.id}_{variant}.png"))
        body = await self.hass.async_add_executor_job(_read, path)
        if body is None:
            body = await self._fetch(f"{TIVU_HOST if is_tivu(channel.id) else LOGO_BASE}{source}")
            if body is None:
                raise web.HTTPNotFound
            await self.hass.async_add_executor_job(_write, path, body)
        return web.Response(body=body, content_type="image/png", headers=HEADERS)

    async def _fetch(self, url: str) -> bytes | None:
        try:
            async with async_get_clientsession(self.hass).get(url, timeout=TIMEOUT) as resp:
                if resp.status != 200 or not resp.content_type.startswith("image/"):
                    _LOGGER.warning("No image at %s (%s, %s)", url, resp.status, resp.content_type)
                    return None
                body = bytearray()
                async for chunk in resp.content.iter_chunked(64 * 1024):
                    body += chunk
                    if len(body) > MAX_BYTES:
                        _LOGGER.warning("The logo at %s is over %s bytes", url, MAX_BYTES)
                        return None
                return bytes(body)
        except (aiohttp.ClientError, TimeoutError) as err:
            _LOGGER.warning("Cannot fetch %s: %s", url, err)
            return None
