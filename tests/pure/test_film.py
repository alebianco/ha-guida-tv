"""The Film sensor's state machine: length floor, dwell and grace."""

from __future__ import annotations

import sys
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "custom_components" / "guida_tv"))

from film import FilmState, FilmTracker  # noqa: E402
from model import Programme  # noqa: E402

ITALIA_1 = 10454
IRIS = 10467
DWELL = timedelta(minutes=2)
GRACE = timedelta(minutes=30)


def utc(hour: int, minute: int = 0, second: int = 0) -> datetime:
    day = 21
    if hour >= 24:
        day, hour = 22, hour - 24
    return datetime(2026, 12, day, hour, minute, second, tzinfo=UTC)


def programme(title: str, start: datetime, minutes: int, genre: str = "Film",
              channel: int = ITALIA_1, event_id: int = 1) -> Programme:
    return Programme(event_id=event_id, channel_id=channel, title=title, series=None, start=start,
                     end=start + timedelta(minutes=minutes), genre=genre, subgenre=None, synopsis=None)


DUNE = programme("Dune", utc(20, 31), 184)
AFTER_DUNE = programme("Tg", DUNE.end, 30, genre="Informazione", event_id=2)
SHORT = programme("Wild child", utc(14, 0), 95, event_id=3)


def tracker() -> FilmTracker:
    return FilmTracker(min_minutes=100, dwell=DWELL, grace=GRACE)


class FilmTrackerTest(unittest.TestCase):
    def test_tuning_in_waits_for_the_dwell(self) -> None:
        t = tracker()
        self.assertEqual(t.update(utc(21, 40), ITALIA_1, DUNE), FilmState(False, utc(21, 42)))
        self.assertEqual(t.update(utc(21, 41), ITALIA_1, DUNE), FilmState(False, utc(21, 42)))
        self.assertTrue(t.update(utc(21, 42), ITALIA_1, DUNE).on)

    def test_a_short_film_is_never_on(self) -> None:
        t = tracker()
        for minute in (0, 5, 30, 90):
            with self.subTest(minute=minute):
                state = t.update(SHORT.start + timedelta(minutes=minute), ITALIA_1, SHORT)
                self.assertEqual(state, FilmState(False, None))

    def test_the_length_floor_is_configurable(self) -> None:
        t = FilmTracker(min_minutes=90, dwell=DWELL, grace=GRACE)
        t.update(utc(14, 0), ITALIA_1, SHORT)
        self.assertTrue(t.update(utc(14, 2), ITALIA_1, SHORT).on)

    def test_not_a_film_is_never_on(self) -> None:
        t = tracker()
        news = programme("Tg", utc(19, 0), 120, genre="Informazione")
        t.update(utc(19, 0), ITALIA_1, news)
        self.assertEqual(t.update(utc(19, 10), ITALIA_1, news), FilmState(False, None))

    def on_for_dune(self) -> FilmTracker:
        t = tracker()
        t.update(utc(21, 0), ITALIA_1, DUNE)
        self.assertTrue(t.update(utc(21, 2), ITALIA_1, DUNE).on)
        return t

    def test_the_film_stays_on_for_the_grace_after_its_scheduled_end(self) -> None:
        t = self.on_for_dune()
        end = DUNE.end
        self.assertEqual(t.update(end, ITALIA_1, AFTER_DUNE), FilmState(True, end + GRACE))
        self.assertEqual(t.update(end + timedelta(minutes=10), ITALIA_1, AFTER_DUNE),
                         FilmState(True, end + GRACE))
        self.assertEqual(t.update(end + GRACE, ITALIA_1, AFTER_DUNE), FilmState(False, None))

    def test_the_grace_holds_in_a_gap_in_the_guide(self) -> None:
        t = self.on_for_dune()
        self.assertEqual(t.update(DUNE.end, ITALIA_1, None), FilmState(True, DUNE.end + GRACE))

    def test_a_channel_change_in_the_grace_turns_it_off_at_once(self) -> None:
        t = self.on_for_dune()
        t.update(DUNE.end, ITALIA_1, AFTER_DUNE)
        iris = programme("Tg Iris", DUNE.end, 30, genre="Informazione", channel=IRIS, event_id=9)
        self.assertEqual(t.update(DUNE.end + timedelta(minutes=1), IRIS, iris), FilmState(False, None))

    def test_the_tv_off_or_on_hdmi_turns_it_off_at_once(self) -> None:
        t = self.on_for_dune()
        self.assertEqual(t.update(utc(21, 30), None, None), FilmState(False, None))
        self.assertEqual(t.update(utc(21, 31), ITALIA_1, DUNE), FilmState(False, utc(21, 33)))

    def test_a_film_after_a_film_stays_on_with_no_new_dwell(self) -> None:
        t = self.on_for_dune()
        second = programme("Dune - Parte due", DUNE.end, 166, event_id=2)
        self.assertEqual(t.update(DUNE.end, ITALIA_1, second), FilmState(True, None))

    def test_a_channel_change_and_back_restarts_the_dwell(self) -> None:
        t = tracker()
        iris_film = programme("Il figlio di Kociss", utc(21, 0), 120, channel=IRIS, event_id=8)
        t.update(utc(21, 40), ITALIA_1, DUNE)
        t.update(utc(21, 41), IRIS, iris_film)
        self.assertEqual(t.update(utc(21, 41, 30), ITALIA_1, DUNE),
                         FilmState(False, utc(21, 43, 30)))
        self.assertFalse(t.update(utc(21, 42), ITALIA_1, DUNE).on)
        self.assertTrue(t.update(utc(21, 43, 30), ITALIA_1, DUNE).on)

    def test_the_grace_outlasts_a_short_programme_after_the_film(self) -> None:
        # Natale senza babbo, then a 5-minute Tg1, then a quiz: the film may overrun past all of it.
        t = self.on_for_dune()
        tg = programme("Tg1", DUNE.end, 5, genre="Informazione", event_id=2)
        quiz = programme("Quiz", tg.end, 60, genre="Intrattenimento", event_id=3)
        self.assertEqual(t.update(DUNE.end + timedelta(minutes=3), ITALIA_1, tg),
                         FilmState(True, DUNE.end + GRACE))
        self.assertEqual(t.update(tg.end, ITALIA_1, quiz), FilmState(True, DUNE.end + GRACE))
        self.assertEqual(t.update(DUNE.end + timedelta(minutes=10), ITALIA_1, quiz),
                         FilmState(True, DUNE.end + GRACE))
        self.assertEqual(t.update(DUNE.end + GRACE, ITALIA_1, quiz), FilmState(False, None))

    def test_film_short_programme_gap_film_never_flickers(self) -> None:
        t = self.on_for_dune()
        tg = programme("Tg1", DUNE.end, 5, genre="Informazione", event_id=2)
        second = programme("Dune - Parte due", tg.end + timedelta(seconds=30), 166, event_id=3)
        self.assertTrue(t.update(tg.end + timedelta(seconds=10), ITALIA_1, None).on)
        self.assertEqual(t.update(second.start, ITALIA_1, second), FilmState(True, None))
        # The second film's own end now sets the grace.
        self.assertEqual(t.update(second.end + timedelta(minutes=1), ITALIA_1, None),
                         FilmState(True, second.end + GRACE))

    def test_a_grace_never_starts_from_off(self) -> None:
        t = tracker()
        t.update(DUNE.end - timedelta(minutes=1), ITALIA_1, DUNE)
        self.assertEqual(t.update(DUNE.end, ITALIA_1, AFTER_DUNE), FilmState(False, None))


if __name__ == "__main__":
    unittest.main()
