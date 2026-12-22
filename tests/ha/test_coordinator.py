"""Fetching, storing and scheduling the guide."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from pytest_homeassistant.common import MockConfigEntry, async_fire_time_changed
from pytest_homeassistant.test_util.aiohttp import AiohttpClientMocker

from custom_components.guida_tv.const import CONF_CHANNELS, GUIDE_TZ, SKY_API, TIVU_API, UPDATE_INTERVAL
from custom_components.guida_tv.sky import SkyClient, SkyError

from .conftest import IRIS, ITALIA_1, K2, PICKED, RAI_1, fixture


async def setup(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


def events_query(aioclient_mock: AiohttpClientMocker) -> list[dict[str, str]]:
    return [dict(url.query) for method, url, *_ in aioclient_mock.mock_calls if url.path.endswith("/events")]


def utc(text: str) -> datetime:
    return datetime.fromisoformat(text).astimezone(UTC)


async def test_the_first_refresh_fetches_today_and_tomorrow(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory
) -> None:
    await setup(hass, entry)
    assert entry.state is ConfigEntryState.LOADED
    queries = events_query(sky)
    # One request per channel: see test_a_channel_that_takes_over_a_combined_answer_hides_no_other.
    assert sorted(q["channels"] for q in queries) == ["10454", "10467", "899"]
    for query in queries:
        # 06:00 Rome on the 21st, less the four-hour lookback, to 06:00 on the 23rd.
        assert (query["from"], query["to"]) == ("2026-12-21T01:00:00Z", "2026-12-23T05:00:00Z")
        assert query["env"] == "DTH"
    guide = entry.runtime_data.data
    assert set(guide.channels) == set(PICKED)
    assert guide.channels[ITALIA_1].name == "Italia 1 HD"
    assert {p.channel_id for ps in guide.programmes.values() for p in ps} == set(PICKED)
    assert sum(len(ps) for ps in guide.programmes.values()) == 154


async def test_before_six_the_guide_day_is_yesterday_s(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    freezer.move_to(datetime(2026, 12, 22, 3, 0, tzinfo=GUIDE_TZ))
    await setup(hass, entry)
    assert {(q["from"], q["to"]) for q in events_query(sky)} == {("2026-12-21T01:00:00Z", "2026-12-23T05:00:00Z")}


async def test_the_programme_on_at_six_is_kept_and_older_ones_dropped(
    hass: HomeAssistant, entry: MockConfigEntry, aioclient_mock: AiohttpClientMocker, now: FrozenDateTimeFactory
) -> None:
    def ev(title: str, start: str, end: str) -> dict[str, Any]:
        return {"eventId": str(abs(hash(title)) % 10**9), "channel": {"id": ITALIA_1}, "eventTitle": title,
                "starttime": start, "endtime": end}

    aioclient_mock.get(f"{SKY_API}/channels", json=fixture("channels.json"))
    aioclient_mock.get(f"{SKY_API}/events", json={"events": [
        ev("ended", "2026-12-21T03:00:00Z", "2026-12-21T05:00:00Z"),
        ev("running", "2026-12-21T04:30:00Z", "2026-12-21T05:30:00Z"),
        ev("later", "2026-12-21T05:30:00Z", "2026-12-21T06:30:00Z"),
    ]})
    await setup(hass, entry)
    assert [p.title for p in entry.runtime_data.data.programmes[ITALIA_1]] == ["running", "later"]


async def test_a_failed_fetch_keeps_the_old_guide_and_retries_sooner(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory
) -> None:
    await setup(hass, entry)
    coordinator = entry.runtime_data
    good = coordinator.data
    sky.clear_requests()
    sky.get(f"{SKY_API}/channels", status=500)
    sky.get(f"{SKY_API}/events", status=500)
    await coordinator.async_refresh()
    assert coordinator.data is good
    assert coordinator.last_update_success is False
    assert coordinator.update_interval == timedelta(minutes=5)
    await coordinator.async_refresh()
    assert coordinator.update_interval == timedelta(minutes=10)

    sky.clear_requests()
    sky.get(f"{SKY_API}/channels", json=fixture("channels.json"))
    sky.get(f"{SKY_API}/events", json=fixture("events.json"))
    await coordinator.async_refresh()
    assert coordinator.last_update_success is True
    assert coordinator.update_interval == UPDATE_INTERVAL


async def test_an_empty_answer_counts_as_a_failure(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory
) -> None:
    await setup(hass, entry)
    coordinator = entry.runtime_data
    good = coordinator.data
    sky.clear_requests()
    sky.get(f"{SKY_API}/channels", json=fixture("channels.json"))
    sky.get(f"{SKY_API}/events", json={"events": [], "total": 0})
    await coordinator.async_refresh()
    assert coordinator.data is good
    assert coordinator.last_update_success is False


async def test_a_restart_without_sky_answers_from_the_store(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    sky: AiohttpClientMocker,
    now: FrozenDateTimeFactory,
    hass_storage: dict[str, Any],
) -> None:
    await setup(hass, entry)
    assert hass_storage[f"guida_tv.{entry.entry_id}"]["version"] == 1
    assert await hass.config_entries.async_unload(entry.entry_id)

    # Old enough that the restart asks Sky again.
    now.tick(UPDATE_INTERVAL + timedelta(minutes=1))
    sky.clear_requests()
    sky.get(f"{SKY_API}/channels", status=500)
    sky.get(f"{SKY_API}/events", status=500)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    coordinator = entry.runtime_data
    assert coordinator.last_update_success is False
    current, following = coordinator.now_next(ITALIA_1, NOW_UTC)
    assert current.title == "Dune"
    assert current.start == utc("2026-12-21T20:31:34Z")
    assert following.start >= current.end
    assert coordinator.data.channels[ITALIA_1].logo_dark


async def restart(hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker) -> None:
    """Unload and set the entry up again, with Sky answering and its request log empty."""
    assert await hass.config_entries.async_unload(entry.entry_id)
    sky.clear_requests()
    sky.get(f"{SKY_API}/channels", json=fixture("channels.json"))
    sky.get(f"{SKY_API}/events", json=fixture("events.json"))
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED


async def test_a_restart_soon_after_a_fetch_answers_from_the_store_without_sky(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory
) -> None:
    await setup(hass, entry)
    now.tick(timedelta(hours=1))
    await restart(hass, entry, sky)
    assert sky.call_count == 0
    current, _ = entry.runtime_data.now_next(ITALIA_1, NOW_UTC)
    assert current.title == "Dune"

    # The next fetch is due six hours after the stored one, not after the restart.
    due = NOW_UTC + UPDATE_INTERVAL + timedelta(seconds=1)
    now.move_to(due)
    async_fire_time_changed(hass, due)
    await hass.async_block_till_done()
    assert len(events_query(sky)) == len(PICKED)


async def test_a_restart_after_six_hours_fetches(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory
) -> None:
    await setup(hass, entry)
    now.tick(UPDATE_INTERVAL + timedelta(minutes=1))
    await restart(hass, entry, sky)
    assert len(events_query(sky)) == len(PICKED)


async def test_a_restart_after_the_rollover_fetches(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    freezer.move_to(datetime(2026, 12, 22, 5, 0, tzinfo=GUIDE_TZ))
    await setup(hass, entry)
    freezer.move_to(datetime(2026, 12, 22, 6, 10, tzinfo=GUIDE_TZ))
    await restart(hass, entry, sky)
    assert {q["from"] for q in events_query(sky)} == {"2026-12-22T01:00:00Z"}


async def test_a_newly_picked_channel_fetches(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory
) -> None:
    await setup(hass, entry)
    hass.config_entries.async_update_entry(entry, options={**entry.options, CONF_CHANNELS: [*PICKED, 6608]})
    await restart(hass, entry, sky)
    assert sorted(q["channels"] for q in events_query(sky)) == sorted(str(c) for c in [*PICKED, 6608])


async def test_without_sky_and_without_a_store_setup_retries(
    hass: HomeAssistant, entry: MockConfigEntry, sky_down: AiohttpClientMocker, now: FrozenDateTimeFactory
) -> None:
    await setup(hass, entry)
    assert entry.state is ConfigEntryState.SETUP_RETRY


async def test_programmes_in_a_window(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory
) -> None:
    await setup(hass, entry)
    coordinator = entry.runtime_data
    start, end = utc("2026-12-21T21:00:00Z"), utc("2026-12-21T22:00:00Z")
    got = coordinator.programmes([ITALIA_1, IRIS], start, end)
    assert "Dune" in [p.title for p in got]
    assert all(p.start < end and p.end > start for p in got)
    assert {p.channel_id for p in got} == {ITALIA_1, IRIS}
    assert [p.start for p in got] == sorted(p.start for p in got)
    assert {p.channel_id for p in coordinator.programmes(None, start, end)} == set(PICKED)
    assert coordinator.programmes([12345], start, end) == []


async def test_the_boundary_callback_fires_at_each_programme_start_and_end(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory
) -> None:
    await setup(hass, entry)
    coordinator = entry.runtime_data
    dune, following = coordinator.now_next(ITALIA_1, NOW_UTC)
    calls: list[datetime] = []
    unsub = coordinator.async_track_boundary(ITALIA_1, lambda: calls.append(datetime.now(UTC)))

    # Sky leaves a few seconds between Dune's end and the next start: both are boundaries.
    assert following.start > dune.end
    steps = ((dune.end - timedelta(seconds=1), 0), (dune.end, 1), (following.start, 2), (following.end, 3))
    for at, count in steps:
        now.move_to(at)
        async_fire_time_changed(hass, at)
        await hass.async_block_till_done()
        assert len(calls) == count, at

    unsub()
    _, after = coordinator.now_next(ITALIA_1, following.end)
    now.move_to(after.end)
    async_fire_time_changed(hass, after.end)
    await hass.async_block_till_done()
    assert len(calls) == 3


async def test_the_guide_refreshes_after_six(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, freezer: FrozenDateTimeFactory
) -> None:
    freezer.move_to(datetime(2026, 12, 22, 5, 0, tzinfo=GUIDE_TZ))
    await setup(hass, entry)
    rollover = datetime(2026, 12, 22, 6, 5, tzinfo=GUIDE_TZ)
    freezer.move_to(rollover)
    async_fire_time_changed(hass, rollover)
    await hass.async_block_till_done()
    queries = events_query(sky)
    # Two refreshes, one request per picked channel each.
    assert len(queries) == 2 * len(PICKED)
    assert {q["from"] for q in queries[len(PICKED):]} == {"2026-12-22T01:00:00Z"}


async def test_sky_pages_are_followed(hass: HomeAssistant, aioclient_mock: AiohttpClientMocker) -> None:
    events = fixture("events.json")["events"]
    for page in range(4):
        aioclient_mock.get(f"{SKY_API}/events", params={"pageNum": str(page)},
                           json={"events": events[page * 50:(page + 1) * 50]})
    client = SkyClient(async_get_clientsession(hass), page_size=50)
    got = await client.events([ITALIA_1], utc("2026-12-21T05:00:00Z"), utc("2026-12-23T05:00:00Z"))
    assert len(got) == 154
    assert aioclient_mock.call_count == 4


async def test_a_channel_that_takes_over_a_combined_answer_hides_no_other(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker
) -> None:
    # Sky's quirk, seen 2026-12-22: asked for several channels at once, some (Rai Gulp,
    # Rai Yoyo, DeAKids) answer alone and every other channel's events are left out.
    events = fixture("events.json")["events"]

    def of(cid: int) -> dict[str, Any]:
        return {"events": [e for e in events if e["channel"]["id"] == cid]}

    aioclient_mock.get(f"{SKY_API}/events", params={"channels": "10454,10467,899"}, json=of(RAI_1))
    for cid in PICKED:
        aioclient_mock.get(f"{SKY_API}/events", params={"channels": str(cid)}, json=of(cid))
    client = SkyClient(async_get_clientsession(hass))
    got = await client.events(PICKED, utc("2026-12-21T05:00:00Z"), utc("2026-12-23T05:00:00Z"))
    assert {p.channel_id for p in got} == set(PICKED)
    assert len(got) == 154


@pytest.mark.parametrize("answer", [{"status": 500}, {"text": "<html>down</html>"}, {"json": {"oops": 1}}])
async def test_a_bad_answer_is_a_sky_error(
    hass: HomeAssistant, aioclient_mock: AiohttpClientMocker, answer: dict[str, Any]
) -> None:
    aioclient_mock.get(f"{SKY_API}/events", **answer)
    client = SkyClient(async_get_clientsession(hass))
    with pytest.raises(SkyError):
        await client.events([RAI_1], utc("2026-12-21T05:00:00Z"), utc("2026-12-22T05:00:00Z"))


NOW_UTC = datetime(2026, 12, 21, 20, 36, tzinfo=UTC)


def tivu_calls(aioclient_mock: AiohttpClientMocker) -> list[str]:
    return [url.path for method, url, *_ in aioclient_mock.mock_calls if str(url).startswith(TIVU_API)]


def with_k2(entry: MockConfigEntry) -> MockConfigEntry:
    return MockConfigEntry(domain=entry.domain, title=entry.title, unique_id=entry.unique_id, data={},
                           options={**entry.options, CONF_CHANNELS: [*PICKED, K2]})


async def test_a_tivu_channel_comes_from_tivu_s_guide_days(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, tivu: AiohttpClientMocker,
    now: FrozenDateTimeFactory,
) -> None:
    entry = with_k2(entry)
    await setup(hass, entry)
    assert entry.state is ConfigEntryState.LOADED
    # Sky is asked only for its own channels.
    assert sorted(q["channels"] for q in events_query(sky)) == ["10454", "10467", "899"]
    # Tivù's days run 06:00 to 06:00: the 20th's reaches into the lookback, the 22nd's ends the guide.
    assert sorted(p for p in tivu_calls(tivu) if "/date/" in p) == [
        f"/api/epg/channels/67/date/2026-12-{d}" for d in (20, 21, 22)]
    guide = entry.runtime_data.data
    assert guide.channels[K2].name == "K2"
    k2 = guide.programmes[K2]
    assert k2[0].start <= utc("2026-12-21T06:00:00+01:00") < k2[0].end
    assert k2[-1].end == utc("2026-12-23T06:00:00+01:00")
    assert all(p.start < utc("2026-12-23T06:00:00+01:00") for p in k2)
    assert {p.category for p in k2} <= {"kids", "film"}


async def test_without_a_tivu_channel_tivu_is_never_asked(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, tivu_down: AiohttpClientMocker,
    now: FrozenDateTimeFactory,
) -> None:
    await setup(hass, entry)
    assert entry.state is ConfigEntryState.LOADED
    assert tivu_calls(sky) == []


async def test_without_tivu_and_without_a_store_a_picked_tivu_channel_setup_retries(
    hass: HomeAssistant, entry: MockConfigEntry, aioclient_mock: AiohttpClientMocker, now: FrozenDateTimeFactory,
) -> None:
    entry = with_k2(entry)
    aioclient_mock.get(f"{SKY_API}/channels", json=fixture("channels.json"))
    aioclient_mock.get(f"{SKY_API}/events", json=fixture("events.json"))
    aioclient_mock.get(f"{TIVU_API}/channels.json", status=500)
    await setup(hass, entry)
    assert entry.state is ConfigEntryState.SETUP_RETRY
