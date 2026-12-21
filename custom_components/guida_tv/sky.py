"""Sky Italia's guide API."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import UTC, datetime

import aiohttp

from .const import SKY_API, SKY_ENV
from .model import Channel, Programme, parse_channels, parse_events

TIMEOUT = aiohttp.ClientTimeout(total=30)
MAX_PAGES = 20


class SkyError(Exception):
    """Sky did not answer with a usable guide."""


def _iso(at: datetime) -> str:
    return at.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


class SkyClient:
    """Reads channels and events from Sky's guide."""

    def __init__(self, session: aiohttp.ClientSession, page_size: int = 999) -> None:
        self._session = session
        self._page_size = page_size

    async def _get(self, path: str, params: dict[str, str]) -> object:
        try:
            async with self._session.get(f"{SKY_API}/{path}", params=params, timeout=TIMEOUT) as resp:
                resp.raise_for_status()
                return await resp.json(content_type=None)
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise SkyError(f"{path}: {err}") from err

    async def channels(self) -> list[Channel]:
        """Every channel in Sky's guide."""
        channels = parse_channels(await self._get("channels", {"env": SKY_ENV}))
        if not channels:
            raise SkyError("channels: no channel in the answer")
        return channels

    async def events(self, channel_ids: Sequence[int], start: datetime, end: datetime) -> list[Programme]:
        """The programmes starting from ``start`` to ``end`` on the channels, page by page."""
        items: list[object] = []
        for page in range(MAX_PAGES):
            data = await self._get("events", {
                "from": _iso(start),
                "to": _iso(end),
                "pageSize": str(self._page_size),
                "pageNum": str(page),
                "env": SKY_ENV,
                "channels": ",".join(str(i) for i in channel_ids),
            })
            events = data.get("events") if isinstance(data, dict) else None
            if not isinstance(events, list):
                raise SkyError("events: no event list in the answer")
            items.extend(events)
            if len(events) < self._page_size:
                break
        return parse_events(items)
