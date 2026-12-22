"""Tivù's guide API: the free-to-air platform's own guide, for the antenna channels Sky lacks."""

from __future__ import annotations

import asyncio
from collections.abc import Sequence
from datetime import date, datetime, timedelta

import aiohttp

from .const import GUIDE_TZ, TIVU_API
from .model import TIVU_ID_OFFSET, Channel, Programme, parse_tivu_channels, parse_tivu_events
from .sky import SkyError

TIMEOUT = aiohttp.ClientTimeout(total=30)
PARALLEL = 4
# A Tivù day runs 06:00 to 06:00 in Rome, like a guide day.
_DAY_START = timedelta(hours=6)


class TivuError(SkyError):
    """Tivù did not answer with a usable guide."""


def tivu_days(start: datetime, end: datetime) -> list[date]:
    """The Tivù days whose 06:00-to-06:00 span meets ``start`` to ``end``."""
    first = (start.astimezone(GUIDE_TZ) - _DAY_START).date()
    last = (end.astimezone(GUIDE_TZ) - _DAY_START - timedelta(microseconds=1)).date()
    return [first + timedelta(days=n) for n in range((last - first).days + 1)]


class TivuClient:
    """Reads channels and events from Tivù's guide."""

    def __init__(self, session: aiohttp.ClientSession) -> None:
        self._session = session

    async def _get(self, path: str) -> object:
        try:
            async with self._session.get(f"{TIVU_API}/{path}", timeout=TIMEOUT) as resp:
                resp.raise_for_status()
                return await resp.json(content_type=None)
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise TivuError(f"tivu {path}: {err}") from err

    async def channels(self) -> list[Channel]:
        """Tivù's antenna channels."""
        channels = parse_tivu_channels(await self._get("channels.json"))
        if not channels:
            raise TivuError("tivu channels: no channel in the answer")
        return channels

    async def events(self, channel_ids: Sequence[int], start: datetime, end: datetime) -> list[Programme]:
        """The programmes starting from ``start`` to ``end`` on the channels, one request per day each."""
        limit = asyncio.Semaphore(PARALLEL)

        async def one(channel_id: int, day: date) -> list[Programme]:
            async with limit:
                data = await self._get(f"channels/{channel_id - TIVU_ID_OFFSET}/date/{day.isoformat()}")
            if not isinstance(data, dict) or not isinstance(data.get("events"), list):
                raise TivuError("tivu events: no event list in the answer")
            return parse_tivu_events(data, channel_id)

        days = tivu_days(start, end)
        answers = await asyncio.gather(*(one(cid, day) for cid in channel_ids for day in days))
        seen = {p.event_id: p for ps in answers for p in ps if start <= p.start < end}
        return sorted(seen.values(), key=lambda p: (p.channel_id, p.start, p.event_id))
