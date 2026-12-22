"""What the recorder keeps of the channel sensors."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.components.recorder import Recorder
from homeassistant.components.recorder.history import get_significant_states
from homeassistant.core import HomeAssistant
from pytest_homeassistant.common import MockConfigEntry
from pytest_homeassistant.components.recorder.common import async_wait_recording_done
from pytest_homeassistant.test_util.aiohttp import AiohttpClientMocker

from .test_channel_entities import SENSOR, setup

UNRECORDED = {"synopsis", "next_title", "next_start", "next_genre", "next_subgenre", "logo", "logo_dark"}


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(recorder_mock: Recorder, enable_custom_integrations: None) -> None:
    """The recorder must start before hass, so it comes first here."""


async def test_the_recorder_leaves_out_the_synopsis_and_next(
    recorder_mock: Recorder, hass: HomeAssistant, entry: MockConfigEntry, sky: AiohttpClientMocker,
    now: FrozenDateTimeFactory,
) -> None:
    await setup(hass, entry)
    await async_wait_recording_done(hass)
    start = datetime(2026, 12, 21, 20, 0, tzinfo=UTC)
    states = await recorder_mock.async_add_executor_job(
        get_significant_states, hass, start, None, [SENSOR]
    )
    [recorded] = states[SENSOR]
    assert recorded.state == "Dune"
    assert UNRECORDED.isdisjoint(recorded.attributes)
    assert {"genre", "category", "start", "end", "channel"} <= set(recorded.attributes)
