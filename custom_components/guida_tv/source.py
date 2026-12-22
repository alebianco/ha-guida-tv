"""The guide's sources together: Sky for its channels, Tivù for the ones picked from Tivù."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime

import aiohttp

from .model import Channel, Programme, is_tivu
from .sky import SkyClient
from .tivu import TivuClient


class GuideClient:
    """Sky's and Tivù's guides behind one interface. Either raises a SkyError."""

    def __init__(self, session: aiohttp.ClientSession) -> None:
        self.sky = SkyClient(session)
        self.tivu = TivuClient(session)

    async def channels(self, tivu: bool) -> list[Channel]:
        """Sky's channels, and Tivù's when ``tivu``: Tivù is asked only when needed."""
        channels = await self.sky.channels()
        return channels + await self.tivu.channels() if tivu else channels

    async def events(self, channel_ids: Sequence[int], start: datetime, end: datetime) -> list[Programme]:
        """The programmes starting from ``start`` to ``end``, each channel from its own source."""
        sky_ids = [i for i in channel_ids if not is_tivu(i)]
        tivu_ids = [i for i in channel_ids if is_tivu(i)]
        programmes = await self.sky.events(sky_ids, start, end) if sky_ids else []
        if tivu_ids:
            programmes += await self.tivu.events(tivu_ids, start, end)
        return programmes
