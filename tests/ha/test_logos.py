"""Serving the channels' logos from Home Assistant."""

from __future__ import annotations

from pathlib import Path

import asyncio
from dataclasses import replace

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.test_util.aiohttp import AiohttpClientMocker
from pytest_homeassistant.typing import ClientSessionGenerator

from custom_components.guida_tv.const import CONF_CHANNELS, LOGO_BASE, TIVU_HOST

from .conftest import ITALIA_1, K2, PICKED

PNG = b"\x89PNG\r\n\x1a\nfake italia 1"


@pytest.fixture
def hass_config_dir(hass_tmp_config_dir: str) -> str:
    """Cached logos go to a temporary config dir, not the repo."""
    return hass_tmp_config_dir


async def setup(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


def logo_path(entry: MockConfigEntry, variant: str) -> str:
    channel = entry.runtime_data.data.channels[ITALIA_1]
    return (channel.logo_dark if variant == "dark" else channel.logo).split("?")[0]


async def test_a_logo_is_fetched_once_then_served_from_the_cache(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory,
    hass_client_no_auth: ClientSessionGenerator,
) -> None:
    await setup(hass, entry)
    sky.get(f"{LOGO_BASE}{logo_path(entry, 'dark')}", content=PNG, headers={"Content-Type": "image/png"})
    client = await hass_client_no_auth()
    before = sky.call_count

    resp = await client.get(f"/api/guida_tv/logo/{ITALIA_1}/dark")
    assert resp.status == 200
    assert resp.content_type == "image/png"
    assert resp.headers["Cache-Control"] == "public, max-age=86400"
    assert await resp.read() == PNG
    assert sky.call_count == before + 1
    assert Path(hass.config.path(".storage", "guida_tv_logos", f"{ITALIA_1}_dark.png")).read_bytes() == PNG

    resp = await client.get(f"/api/guida_tv/logo/{ITALIA_1}/dark")
    assert resp.status == 200
    assert await resp.read() == PNG
    assert sky.call_count == before + 1


@pytest.mark.parametrize("path", [
    "12345/dark",
    f"{ITALIA_1}/blue",
    f"{ITALIA_1}x/dark",
    "..%2F..%2Fsecrets/dark",
    "%2E%2E/dark",
    "%C2%B2/dark",  # a Unicode digit
])
async def test_anything_else_is_not_found(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory,
    hass_client_no_auth: ClientSessionGenerator, path: str,
) -> None:
    await setup(hass, entry)
    client = await hass_client_no_auth()
    before = sky.call_count
    resp = await client.get(f"/api/guida_tv/logo/{path}")
    # Home Assistant's own middleware answers 400 to an encoded traversal before the view runs.
    assert resp.status in (400, 404)
    assert resp.content_type != "image/png"
    assert sky.call_count == before


async def test_a_logo_sky_will_not_give_is_not_found_and_not_cached(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory,
    hass_client_no_auth: ClientSessionGenerator,
) -> None:
    await setup(hass, entry)
    sky.get(f"{LOGO_BASE}{logo_path(entry, 'light')}", status=500)
    client = await hass_client_no_auth()
    resp = await client.get(f"/api/guida_tv/logo/{ITALIA_1}/light")
    assert resp.status == 404
    assert not Path(hass.config.path(".storage", "guida_tv_logos", f"{ITALIA_1}_light.png")).exists()


async def test_a_page_instead_of_an_image_is_not_served(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory,
    hass_client_no_auth: ClientSessionGenerator,
) -> None:
    await setup(hass, entry)
    sky.get(f"{LOGO_BASE}{logo_path(entry, 'light')}", text="<html>moved</html>",
            headers={"Content-Type": "text/html"})
    client = await hass_client_no_auth()
    resp = await client.get(f"/api/guida_tv/logo/{ITALIA_1}/light")
    assert resp.status == 404


async def test_a_logo_path_that_leaves_sky_s_host_is_not_fetched(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory,
    hass_client_no_auth: ClientSessionGenerator,
) -> None:
    await setup(hass, entry)
    channels = entry.runtime_data.data.channels
    channels[ITALIA_1] = replace(channels[ITALIA_1], logo="@other.example/logo.png")
    sky.get("https://guidatv.sky.it@other.example/logo.png", content=PNG, headers={"Content-Type": "image/png"})
    client = await hass_client_no_auth()
    before = sky.call_count
    resp = await client.get(f"/api/guida_tv/logo/{ITALIA_1}/light")
    assert resp.status == 404
    assert sky.call_count == before


async def test_an_oversized_logo_is_not_served_or_cached(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory,
    hass_client_no_auth: ClientSessionGenerator,
) -> None:
    await setup(hass, entry)
    sky.get(f"{LOGO_BASE}{logo_path(entry, 'light')}", content=PNG + b"\0" * 600_000,
            headers={"Content-Type": "image/png"})
    client = await hass_client_no_auth()
    resp = await client.get(f"/api/guida_tv/logo/{ITALIA_1}/light")
    assert resp.status == 404
    assert not Path(hass.config.path(".storage", "guida_tv_logos", f"{ITALIA_1}_light.png")).exists()


async def test_two_first_requests_for_one_logo_both_get_it(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, now: FrozenDateTimeFactory,
    hass_client_no_auth: ClientSessionGenerator,
) -> None:
    await setup(hass, entry)
    sky.get(f"{LOGO_BASE}{logo_path(entry, 'dark')}", content=PNG, headers={"Content-Type": "image/png"})
    client = await hass_client_no_auth()
    responses = await asyncio.gather(*(client.get(f"/api/guida_tv/logo/{ITALIA_1}/dark") for _ in range(8)))
    assert [r.status for r in responses] == [200] * 8


async def test_a_tivu_channel_s_logo_comes_from_tivu(
    hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker, tivu: AiohttpClientMocker,
    now: FrozenDateTimeFactory, hass_client_no_auth: ClientSessionGenerator,
) -> None:
    entry = MockConfigEntry(domain=entry.domain, title=entry.title, unique_id=entry.unique_id, data={},
                            options={**entry.options, CONF_CHANNELS: [*PICKED, K2]})
    await setup(hass, entry)
    path = entry.runtime_data.data.channels[K2].logo_dark
    assert path == "/uploads/channel/853d68acb1f95c649d08569acc71b51a8aace48b.png"
    sky.get(f"{TIVU_HOST}{path}", content=PNG, headers={"Content-Type": "image/png"})
    client = await hass_client_no_auth()

    for variant in ("dark", "light"):
        resp = await client.get(f"/api/guida_tv/logo/{K2}/{variant}")
        assert resp.status == 200
        assert await resp.read() == PNG
