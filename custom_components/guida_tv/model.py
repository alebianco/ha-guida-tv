"""The guide model: Sky's and Tivù's guides as plain data, with no Home Assistant import.

Neither guide API is documented, so every field is optional: an item that
lacks what it needs is skipped and the rest are kept.

Sky is the main source. Tivù, the free-to-air platform's own guide, fills in
the antenna channels Sky lists without a schedule (Boing, Cartoonito) or
leaves out (K2, Frisbee).

Episodes often carry only the episode title in ``eventTitle`` (``Ep. 18 -
Alice nel paese delle cattiverie``). The series name is in
``epgEventTitle``, as ``S12 Ep18 - C.S.I. - Scena del crimine``, sometimes
cut short with ``..``.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

CATEGORIES = ("film", "fiction", "entertainment", "news", "sport", "documentary", "kids", "other")

_GENRES = {
    "film": "film",
    "informazione": "news",
    "sport": "sport",
    "mondo e tendenze": "documentary",
    "ragazzi e musica": "kids",
    # Tivù's categories.
    "fiction": "fiction",
    "serie": "fiction",
    "documentario": "documentary",
    "varie": "entertainment",
}
_SERIES = re.compile(r"^S\d+\s*Ep\d+\s*-\s*(?P<series>.+)$")
_DAY_START = time(6)


@dataclass(frozen=True)
class Channel:
    """A Sky or Tivù channel. Logo paths are relative to the source's own host."""

    id: int
    name: str
    logo: str | None
    logo_dark: str | None
    number: int | None = None  # Sky's own channel number; see parse_tivu_channels for Tivù's


@dataclass(frozen=True)
class Programme:
    """One event in the guide. Times are aware, in UTC."""

    event_id: int
    channel_id: int
    title: str
    series: str | None
    start: datetime
    end: datetime
    genre: str | None
    subgenre: str | None
    synopsis: str | None

    @property
    def category(self) -> str:
        return category_for(self.genre, self.subgenre)

    @property
    def minutes(self) -> int:
        return int((self.end - self.start).total_seconds() // 60)


def category_for(genre: str | None, subgenre: str | None) -> str:
    """The colour group of a Sky genre and subgenre, or a Tivù category and genre."""
    g = (genre or "").strip().casefold()
    if g == "intrattenimento":
        return "fiction" if (subgenre or "").strip().casefold() == "fiction" else "entertainment"
    return _GENRES.get(g, "other")


def _items(payload: object, *keys: str) -> list:
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in keys:
            if isinstance(payload.get(key), list):
                return payload[key]
    return []


def _int(value: object) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.strip().isdigit():
        return int(value)
    return None


def _str(value: object) -> str | None:
    return value.strip() or None if isinstance(value, str) else None


def _name(value: object) -> str | None:
    return _str(value.get("name")) if isinstance(value, dict) else None


def parse_channels(payload: object) -> list[Channel]:
    """Sky's channel list (``{"channels": [...]}``) as Channels."""
    out = []
    for item in _items(payload, "channels", "content"):
        if not isinstance(item, dict):
            continue
        cid, name = _int(item.get("id")), _str(item.get("name"))
        if cid is None or name is None:
            continue
        out.append(Channel(cid, name, _str(item.get("logo")), _str(item.get("logoDark")), _int(item.get("number"))))
    return out


# The national antenna (digitale terrestre) numbers of channels Sky numbers
# in its own range, by Sky channel id: Rai 1 is 101 on Sky and 1 on the
# antenna. Checked against the national list of September 2026. Channels
# only on the antenna are 5000 + their number on Sky, so they need no entry.
_ANTENNA_NUMBERS: dict[int, int] = {
    899: 1, 898: 2, 897: 3, 10464: 4, 10354: 5, 10454: 6, 319: 7, 8195: 8, 12116: 9,
    10458: 20, 10467: 22, 8133: 26, 11342: 27, 7588: 28, 11430: 29, 10466: 30, 12117: 31,
    12123: 33, 10893: 34, 10470: 35, 12126: 38, 10468: 39, 6460: 47, 895: 48, 10469: 49,
    9117: 50, 10473: 51, 12120: 52, 10465: 55, 12127: 56, 807: 58,
}
_ANTENNA_ON_SKY = range(5001, 6000)


def tv_order(channels: Iterable[Channel]) -> list[Channel]:
    """Channels as a TV lists them: antenna numbers first, then Sky's numbers, then the rest."""
    def key(c: Channel) -> tuple[int, int, str]:
        if c.id in _ANTENNA_NUMBERS:
            return 0, _ANTENNA_NUMBERS[c.id], c.name
        if c.number in _ANTENNA_ON_SKY:
            return 0, c.number - 5000, c.name
        if c.number is not None:
            return 1, c.number, c.name
        return 2, 0, c.name
    return sorted(channels, key=key)


# Tivù channels get ids of their own, far above Sky's, so the two never meet:
# Tivù's K2 (67) is 1000067 here.
TIVU_ID_OFFSET = 1_000_000

# Tivù's kids channels, by Tivù id: their programmes are kids unless a film,
# since Tivù mostly gives them no category at all.
_TIVU_KIDS = frozenset({
    29,   # Boing
    67,   # K2
    68,   # Frisbee
    84,   # Cartoonito
    133,  # Rai Gulp
    134,  # Rai Yoyo
    141,  # Super!
    272,  # Boing Plus
})
_TIVU_TZ = ZoneInfo("Europe/Rome")


def is_tivu(channel_id: int) -> bool:
    """Whether a channel id is one of Tivù's."""
    return channel_id >= TIVU_ID_OFFSET


def parse_tivu_channels(payload: object) -> list[Channel]:
    """Tivù's antenna channels (``{"channels": [...]}``) as Channels.

    ``number`` is 5000 + the antenna number, as Sky numbers its antenna-only
    channels, so tv_order puts them where a TV does. The logos are white, drawn
    for a dark background, so one serves both themes.
    """
    out = []
    for item in _items(payload, "channels"):
        if not isinstance(item, dict) or item.get("is_dtt") is not True:
            continue
        tid, name, antenna = _int(item.get("id")), _str(item.get("name")), _int(item.get("channel_dtt"))
        if tid is None or name is None or not antenna:
            continue
        path = _str(item.get("icon3x")) or _str(item.get("icon"))
        logo = "/" + path.lstrip("/") if path else None
        out.append(Channel(TIVU_ID_OFFSET + tid, name, logo, logo, 5000 + antenna))
    return out


def _tivu_time(value: object) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        return datetime.strptime(value.strip(), "%d-%m-%Y %H:%M").replace(tzinfo=_TIVU_TZ).astimezone(UTC)
    except ValueError:
        return None


def _first_name(value: object) -> str | None:
    return next((n for n in (_name(v) for v in value) if n), None) if isinstance(value, list) else None


def parse_tivu_events(payload: object, channel_id: int) -> list[Programme]:
    """One Tivù channel's events (``{"events": [...]}``), sorted by start.

    Event ids are negated, so they never meet Sky's.
    """
    kids = channel_id - TIVU_ID_OFFSET in _TIVU_KIDS
    seen: dict[int, Programme] = {}
    for item in _items(payload, "events"):
        if not isinstance(item, dict):
            continue
        program = item.get("program") if isinstance(item.get("program"), dict) else {}
        event_id = _int(item.get("id"))
        start, end = _tivu_time(item.get("date_start")), _tivu_time(item.get("date_end"))
        title = _str(program.get("title"))
        if event_id is None or start is None or end is None or title is None or end <= start:
            continue
        genre, subgenre = _first_name(program.get("categories")), _first_name(program.get("genres"))
        if kids and (genre or "").casefold() != "film":
            genre, subgenre = "Ragazzi e Musica", genre
        seen.setdefault(-event_id, Programme(
            event_id=-event_id, channel_id=channel_id, title=title, series=None, start=start, end=end,
            genre=genre, subgenre=subgenre, synopsis=_str(program.get("description")),
        ))
    return sorted(seen.values(), key=lambda p: (p.start, p.event_id))


def _time(value: object) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    return parsed if parsed.tzinfo is not None else None


def _series(epg_title: str | None) -> str | None:
    match = _SERIES.match(epg_title or "")
    if not match:
        return None
    return match["series"].strip().rstrip(".").strip() or None


def _programme(item: object) -> Programme | None:
    if not isinstance(item, dict):
        return None
    content = item.get("content") if isinstance(item.get("content"), dict) else {}
    event_id = _int(item.get("eventId"))
    channel_id = _int(item["channel"].get("id")) if isinstance(item.get("channel"), dict) else None
    start, end = _time(item.get("starttime")), _time(item.get("endtime"))
    title = _str(item.get("eventTitle")) or _str(content.get("contentTitle"))
    if event_id is None or channel_id is None or start is None or end is None or title is None:
        return None
    if end <= start:
        return None
    return Programme(
        event_id=event_id,
        channel_id=channel_id,
        title=title,
        series=_series(_str(item.get("epgEventTitle"))),
        start=start,
        end=end,
        genre=_name(content.get("genre")),
        subgenre=_name(content.get("subgenre")),
        synopsis=_str(item.get("eventSynopsis")),
    )


def parse_events(payload: object) -> list[Programme]:
    """Sky's events (``{"events": [...]}``), sorted by channel then start.

    A duplicate ``eventId`` keeps its first copy.
    """
    seen: dict[int, Programme] = {}
    for item in _items(payload, "events", "content"):
        programme = _programme(item)
        if programme is not None and programme.event_id not in seen:
            seen[programme.event_id] = programme
    return sorted(seen.values(), key=lambda p: (p.channel_id, p.start, p.event_id))


def guide_day_bounds(day: date, tz: ZoneInfo) -> tuple[datetime, datetime]:
    """06:00 on ``day`` to 06:00 the next day, in ``tz``."""
    return (datetime.combine(day, _DAY_START, tzinfo=tz),
            datetime.combine(day + timedelta(days=1), _DAY_START, tzinfo=tz))


def guide_day_of(at: datetime, tz: ZoneInfo) -> date:
    """The guide day ``at`` falls in: before 06:00 it is the day before."""
    local = at.astimezone(tz)
    return local.date() if local.time() >= _DAY_START else local.date() - timedelta(days=1)


def normalise_name(name: str) -> str:
    """Lowercase ASCII letters and digits, without a trailing ``hd``."""
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    flat = re.sub(r"[^a-z0-9]", "", ascii_name.lower())
    return flat[:-2] if flat.endswith("hd") and len(flat) > 2 else flat


def match_channel(name: str, channels: Iterable[Channel], overrides: Mapping[str, int]) -> Channel | None:
    """The channel a TV's channel name means: an override first, then by name."""
    key = normalise_name(name or "")
    if not key:
        return None
    channels = list(channels)
    wanted = {normalise_name(k): v for k, v in overrides.items()}.get(key)
    if wanted is not None:
        return next((c for c in channels if c.id == wanted), None)
    return next((c for c in channels if normalise_name(c.name) == key), None)


SHORT_GAP = timedelta(minutes=15)


def now_and_next(programmes: Sequence[Programme], at: datetime) -> tuple[Programme | None, Programme | None]:
    """The programme on air at ``at`` and the one after it, from one channel's sorted list.

    Sky leaves seconds to minutes between programmes. In a gap of up to ``SHORT_GAP`` the
    earlier programme counts as still on, so sensors do not flicker to unknown at each change.
    """
    current = next((p for p in programmes if p.start <= at < p.end), None)
    if current is not None:
        return current, next((p for p in programmes if p.start >= current.end), None)
    nxt = next((p for p in programmes if p.start > at), None)
    last = next((p for p in reversed(programmes) if p.end <= at), None)
    if last is not None and nxt is not None and nxt.start - last.end <= SHORT_GAP:
        return last, nxt
    return None, nxt


def display_title(p: Programme) -> str:
    """The title to show: the series name first when the title is an episode's."""
    if p.series and p.series.casefold() not in p.title.casefold():
        return f"{p.series} · {p.title}"
    return p.title
