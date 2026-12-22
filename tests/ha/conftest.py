"""Shared fixtures for the Home Assistant tests."""

from __future__ import annotations

import json
from collections.abc import Generator
from datetime import datetime
from pathlib import Path

import pytest
from freezegun.api import FrozenDateTimeFactory
from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.test_util.aiohttp import AiohttpClientMocker

from custom_components.guida_tv.const import (
    CONF_CHANNELS,
    CONF_DWELL_MINUTES,
    CONF_FILM_MINUTES,
    CONF_GRACE_MINUTES,
    DOMAIN,
    GUIDE_TZ,
    SKY_API,
    TIVU_API,
)

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
ITALIA_1 = 10454
IRIS = 10467
RAI_1 = 899
PICKED = [ITALIA_1, IRIS, RAI_1]
K2 = 1_000_067  # Tivù's K2
# During Dune on Italia 1.
NOW = datetime(2026, 12, 21, 21, 36, tzinfo=GUIDE_TZ)


def fixture(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations: None) -> None:
    """Load the integration from custom_components."""


@pytest.fixture
def now(freezer: FrozenDateTimeFactory) -> Generator[FrozenDateTimeFactory]:
    freezer.move_to(NOW)
    yield freezer


@pytest.fixture
def sky(aioclient_mock: AiohttpClientMocker) -> AiohttpClientMocker:
    """Sky answering with the captured guide."""
    aioclient_mock.get(f"{SKY_API}/channels", json=fixture("channels.json"))
    aioclient_mock.get(f"{SKY_API}/events", json=fixture("events.json"))
    return aioclient_mock


@pytest.fixture
def sky_down(aioclient_mock: AiohttpClientMocker) -> AiohttpClientMocker:
    aioclient_mock.get(f"{SKY_API}/channels", status=500)
    aioclient_mock.get(f"{SKY_API}/events", status=500)
    return aioclient_mock


@pytest.fixture
def entry() -> MockConfigEntry:
    return MockConfigEntry(
        domain=DOMAIN,
        title="Guida TV",
        unique_id=DOMAIN,
        data={},
        options={
            CONF_CHANNELS: PICKED,
            CONF_FILM_MINUTES: 100,
            CONF_DWELL_MINUTES: 2,
            CONF_GRACE_MINUTES: 30,
        },
    )


@pytest.fixture
def tivu(aioclient_mock: AiohttpClientMocker) -> AiohttpClientMocker:
    """Tivù answering with its captured channel list and K2's days."""
    aioclient_mock.get(f"{TIVU_API}/channels.json", json=fixture("tivu_channels.json"))
    for day, payload in fixture("tivu_events_k2.json").items():
        aioclient_mock.get(f"{TIVU_API}/channels/67/date/{day}", json=payload)
    return aioclient_mock


@pytest.fixture
def tivu_down(aioclient_mock: AiohttpClientMocker) -> AiohttpClientMocker:
    aioclient_mock.get(f"{TIVU_API}/channels.json", status=500)
    for day in ("2026-12-20", "2026-12-21", "2026-12-22"):
        aioclient_mock.get(f"{TIVU_API}/channels/67/date/{day}", status=500)
    return aioclient_mock
