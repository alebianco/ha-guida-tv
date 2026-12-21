"""When the Film sensor is on.

A long Film on the watched channel turns it on, but only after the channel
has been held for the dwell, so flicking through channels does not start
the film scene. Sky's end times are scheduled, not real, so a Film that
was on stays on for the grace after its end, unless the channel changes.
No channel (TV off, HDMI input) turns it off at once.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .model import Programme


@dataclass(frozen=True)
class FilmState:
    """Whether the sensor is on, and when to call ``update`` again with no new input."""

    on: bool
    wake_at: datetime | None


class FilmTracker:
    """The Film sensor's memory: the channel, when it was entered, whether on."""

    def __init__(self, min_minutes: int, dwell: timedelta, grace: timedelta) -> None:
        self._min_minutes = min_minutes
        self._dwell = dwell
        self._grace = grace
        self._channel: int | None = None
        self._entered: datetime | None = None
        self._on = False

    def _is_film(self, p: Programme | None) -> bool:
        return p is not None and p.category == "film" and p.minutes >= self._min_minutes

    def update(self, at: datetime, channel_id: int | None, current: Programme | None,
               previous: Programme | None) -> FilmState:
        """The state at ``at``; ``previous`` is the programme that just ended on this channel."""
        if channel_id != self._channel:
            self._channel, self._entered, self._on = channel_id, at, False
        if channel_id is None:
            return FilmState(False, None)
        if self._on:
            if self._is_film(current):
                return FilmState(True, None)
            if self._is_film(previous) and at < previous.end + self._grace:
                return FilmState(True, previous.end + self._grace)
            self._on = False
            return FilmState(False, None)
        if not self._is_film(current):
            return FilmState(False, None)
        ready = self._entered + self._dwell
        if at < ready:
            return FilmState(False, ready)
        self._on = True
        return FilmState(True, None)
