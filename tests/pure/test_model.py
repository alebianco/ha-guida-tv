"""The guide model: parsing Sky's guide, categories, guide days, matching."""

from __future__ import annotations

import json
import sys
import unittest
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "custom_components" / "guida_tv"))

import model  # noqa: E402

ROME = ZoneInfo("Europe/Rome")
FIXTURES = ROOT / "tests" / "fixtures"
ITALIA_1 = 10454
IRIS = 10467


def load(name: str) -> object:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def rome(*args: int) -> datetime:
    return datetime(*args, tzinfo=ROME)


def event(event_id: object = "1", channel: int = 1, start: str = "2026-12-21T20:00:00Z",
          end: str = "2026-12-21T21:00:00Z", title: str = "T", **content: object) -> dict:
    e = {"eventId": event_id, "channel": {"id": channel}, "starttime": start,
         "endtime": end, "eventTitle": title}
    if content:
        e["content"] = content
    return e


class CategoryTest(unittest.TestCase):
    def test_sky_genres_map_to_the_seven_groups_and_other(self) -> None:
        cases = {
            ("Film", "Azione"): "film",
            ("Intrattenimento", "Fiction"): "fiction",
            ("Intrattenimento", "Talk Show"): "entertainment",
            ("Informazione", None): "news",
            ("Sport", "Calcio"): "sport",
            ("Mondo e Tendenze", "Cucina"): "documentary",
            ("Ragazzi e Musica", "Cartoni"): "kids",
            ("Altri Programmi", "Altri"): "other",
            (None, None): "other",
            ("Qualcosa di nuovo", "Boh"): "other",
        }
        for (genre, subgenre), want in cases.items():
            with self.subTest(genre=genre, subgenre=subgenre):
                self.assertEqual(model.category_for(genre, subgenre), want)

    def test_every_category_is_listed(self) -> None:
        self.assertEqual(model.CATEGORIES, ("film", "fiction", "entertainment", "news",
                                            "sport", "documentary", "kids", "other"))


class ParseChannelsTest(unittest.TestCase):
    def test_the_fixture_has_the_defaults_with_logos(self) -> None:
        channels = {c.id: c for c in model.parse_channels(load("channels.json"))}
        self.assertEqual(len(channels), 144)
        italia1 = channels[ITALIA_1]
        self.assertEqual(italia1.name, "Italia 1 HD")
        self.assertTrue(italia1.logo.startswith("/logo/"))
        self.assertIn("Dark", italia1.logo_dark)

    def test_items_without_an_id_or_name_are_skipped(self) -> None:
        payload = {"channels": [{"id": 1, "name": "A"}, {"name": "B"}, {"id": 3}, "x",
                                {"id": "4", "name": "D"}]}
        self.assertEqual([c.id for c in model.parse_channels(payload)], [1, 4])
        self.assertEqual(model.parse_channels(None), [])
        self.assertEqual(model.parse_channels({"content": [{"id": 5, "name": "E"}]})[0].name, "E")


class TvOrderTest(unittest.TestCase):
    def setUp(self) -> None:
        self.channels = {c.id: c for c in model.parse_channels(load("channels.json"))}

    def names(self, ids: list[int]) -> list[str]:
        return [c.name for c in model.tv_order([self.channels[i] for i in ids])]

    def test_sky_s_number_is_kept(self) -> None:
        self.assertEqual(self.channels[ITALIA_1].number, 106)
        self.assertIsNone(model.parse_channels({"channels": [{"id": 1, "name": "A"}]})[0].number)
        self.assertIsNone(model.Channel(1, "A", None, None).number)

    def test_the_defaults_follow_the_antenna_numbers(self) -> None:
        sky_order = [8195, 12116, 10458, 11342, 10467, 10893, 899, 898, 897, 10464, 10354, 10454, 319, 6608]
        self.assertEqual(self.names(sky_order), [
            "Rai 1 HD", "Rai 2 HD", "Rai 3 HD", "Rete 4 HD", "Canale 5 HD", "Italia 1 HD", "LA7 HD",
            "TV8 HD", "NOVE HD", "20Mediaset HD", "Iris HD", "Rai Movie", "27Twentyseven HD", "Cine34 HD",
        ])

    def test_antenna_only_channels_take_their_number_from_sky_s_5000s(self) -> None:
        # Rai 4 is 5021 on Sky: 21 on the antenna, between 20 and Iris (22).
        self.assertEqual(self.names([10467, 6622, 10458]), ["20Mediaset HD", "Rai 4", "Iris HD"])

    def test_sky_only_channels_come_after_in_sky_s_order(self) -> None:
        # Sky Atlantic (111) and Sky Uno (108) have no antenna number.
        self.assertEqual(self.names([9095, 10893, 9115, 899]),
                         ["Rai 1 HD", "Cine34 HD", "Sky Uno", "Sky Atlantic"])

    def test_a_channel_without_a_number_comes_last(self) -> None:
        loose = model.Channel(1, "Senza numero", None, None)
        self.assertEqual([c.name for c in model.tv_order([loose, self.channels[9115], self.channels[899]])],
                         ["Rai 1 HD", "Sky Uno", "Senza numero"])


class ParseEventsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.programmes = model.parse_events(load("events.json"))

    def dune(self) -> model.Programme:
        return next(p for p in self.programmes if p.title == "Dune")

    def test_dune_is_a_long_film_from_20_31_utc(self) -> None:
        dune = self.dune()
        self.assertEqual(dune.channel_id, ITALIA_1)
        self.assertEqual(dune.start.replace(second=0), datetime(2026, 12, 21, 20, 31, tzinfo=UTC))
        self.assertGreaterEqual(dune.minutes, 180)
        self.assertEqual(dune.category, "film")
        self.assertEqual((dune.genre, dune.subgenre), ("Film", "Azione"))
        self.assertIn("Arrakis", dune.synopsis)

    def test_sorted_by_channel_then_start(self) -> None:
        keys = [(p.channel_id, p.start) for p in self.programmes]
        self.assertEqual(keys, sorted(keys))
        self.assertEqual(len(self.programmes), 154)

    def test_the_series_name_comes_from_the_epg_title(self) -> None:
        csi = next(p for p in self.programmes if p.title.startswith("Ep. 18 - Alice"))
        self.assertEqual(csi.series, "C.S.I. - Scena del crimine")
        self.assertEqual(model.display_title(csi),
                         "C.S.I. - Scena del crimine · Ep. 18 - Alice nel paese delle cattiverie")
        cut = next(p for p in self.programmes if p.title == "Ep. 6 - Parco nazionale del Grand Canyon")
        self.assertEqual(cut.series, "Alla scoperta dei parchi nazionali del")
        self.assertIsNone(self.dune().series)
        self.assertEqual(model.display_title(self.dune()), "Dune")

    def test_a_series_already_in_the_title_is_not_repeated(self) -> None:
        mag = next(p for p in self.programmes if p.title == "STUDIO APERTO MAG")
        self.assertEqual(model.display_title(mag), "STUDIO APERTO MAG")

    def test_broken_events_are_skipped_and_the_rest_kept(self) -> None:
        payload = {"events": [
            event("1", title="No content"),
            event("2", start="2026-12-21T21:00:00Z", end="2026-12-21T21:00:00Z"),
            event("3", start="2026-12-21T22:00:00Z", end="2026-12-21T21:30:00Z"),
            event("4", title="First copy", genre={"name": "Film"}),
            event("4", title="Second copy", genre={"name": "Film"}),
            event("x5", title="Not a number"),
            event("6", channel=None, title="No channel"),
            event("7", start="yesterday", title="Bad time"),
            event("8", title="", content={}),
            {"eventId": "9"},
            "junk",
        ]}
        got = model.parse_events(payload)
        self.assertEqual([(p.event_id, p.title) for p in got], [(1, "No content"), (4, "First copy")])
        self.assertEqual(got[0].category, "other")
        self.assertIsNone(got[0].genre)
        self.assertEqual(model.parse_events(None), [])

    def test_a_programme_across_the_spring_change_keeps_its_true_length(self) -> None:
        # 2027-03-28: 01:30 CET to 04:30 CEST is two hours, not three.
        got = model.parse_events([event("1", start="2027-03-28T00:30:00Z", end="2027-03-28T02:30:00Z")])
        self.assertEqual(got[0].minutes, 120)


class GuideDayTest(unittest.TestCase):
    def test_a_guide_day_runs_from_six_to_six_rome(self) -> None:
        self.assertEqual(model.guide_day_bounds(date(2026, 12, 21), ROME),
                         (rome(2026, 12, 21, 6), rome(2026, 12, 22, 6)))

    def test_half_past_midnight_belongs_to_the_day_before(self) -> None:
        self.assertEqual(model.guide_day_of(rome(2026, 12, 22, 0, 30), ROME), date(2026, 12, 21))
        self.assertEqual(model.guide_day_of(rome(2026, 12, 22, 5, 59), ROME), date(2026, 12, 21))
        self.assertEqual(model.guide_day_of(rome(2026, 12, 22, 6, 0), ROME), date(2026, 12, 22))
        self.assertEqual(model.guide_day_of(datetime(2026, 12, 21, 23, 30, tzinfo=UTC), ROME),
                         date(2026, 12, 21))

    def test_the_boundary_stays_at_six_across_both_clock_changes(self) -> None:
        # The clocks change at night, inside the guide day that began the morning before.
        for day, hours in ((date(2027, 3, 27), 23), (date(2027, 10, 30), 25)):
            with self.subTest(day=day):
                start, end = model.guide_day_bounds(day, ROME)
                self.assertEqual((start.astimezone(ROME).hour, end.astimezone(ROME).hour), (6, 6))
                self.assertEqual(end - start, timedelta(hours=24))
                self.assertEqual(end.astimezone(UTC) - start.astimezone(UTC), timedelta(hours=hours))
                self.assertEqual(model.guide_day_of(rome(day.year, day.month, day.day + 1, 4, 0), ROME), day)


class MatchChannelTest(unittest.TestCase):
    def setUp(self) -> None:
        self.channels = model.parse_channels(load("channels.json"))

    def test_normalise_name(self) -> None:
        self.assertEqual(model.normalise_name("Italia1 HD"), "italia1")
        self.assertEqual(model.normalise_name("Italia 1 HD"), "italia1")
        self.assertEqual(model.normalise_name("Rai 1"), "rai1")
        self.assertEqual(model.normalise_name("Città TV"), "cittatv")
        self.assertEqual(model.normalise_name("HD"), "hd")

    def test_the_tv_name_matches_sky_s_channel(self) -> None:
        self.assertEqual(model.match_channel("Italia1 HD", self.channels, {}).id, ITALIA_1)
        self.assertEqual(model.match_channel("La7", self.channels, {}).name, "LA7 HD")

    def test_an_override_wins(self) -> None:
        self.assertEqual(model.match_channel("Italia1 HD", self.channels, {"italia1": IRIS}).id, IRIS)
        self.assertEqual(model.match_channel("Mediaset Italia Uno", self.channels,
                                             {"mediasetitaliauno": ITALIA_1}).id, ITALIA_1)

    def test_no_match_is_none(self) -> None:
        self.assertIsNone(model.match_channel("HDMI 1", self.channels, {}))
        self.assertIsNone(model.match_channel("", self.channels, {}))
        self.assertIsNone(model.match_channel("Italia1 HD", self.channels, {"italia1": 1}))


class NowAndNextTest(unittest.TestCase):
    def test_dune_is_on_at_21_36_and_the_next_follows(self) -> None:
        italia1 = [p for p in model.parse_events(load("events.json")) if p.channel_id == ITALIA_1]
        now, nxt = model.now_and_next(italia1, rome(2026, 12, 21, 21, 36))
        self.assertEqual(now.title, "Dune")
        # Sky leaves a few seconds between programmes.
        self.assertTrue(now.end <= nxt.start < now.end + timedelta(minutes=1))
        self.assertNotEqual(nxt.title, "Dune")

    def test_in_a_gap_only_the_next(self) -> None:
        progs = model.parse_events([
            event("1", start="2026-12-21T20:00:00Z", end="2026-12-21T21:00:00Z", title="A"),
            event("2", start="2026-12-21T21:30:00Z", end="2026-12-21T22:00:00Z", title="B"),
        ])
        self.assertEqual(model.now_and_next(progs, datetime(2026, 12, 21, 21, 10, tzinfo=UTC)),
                         (None, progs[1]))
        self.assertEqual(model.now_and_next(progs, datetime(2026, 12, 21, 23, 0, tzinfo=UTC)), (None, None))
        self.assertEqual(model.now_and_next([], datetime(2026, 12, 21, 23, 0, tzinfo=UTC)), (None, None))

    def test_a_short_gap_keeps_the_earlier_programme_on(self) -> None:
        # Sky leaves seconds to minutes between programmes: no "nothing on" flicker in them.
        progs = model.parse_events([
            event("1", start="2026-12-21T20:00:00Z", end="2026-12-21T21:00:00Z", title="A"),
            event("2", start="2026-12-21T21:10:40Z", end="2026-12-21T22:00:00Z", title="B"),
        ])
        self.assertEqual(model.now_and_next(progs, datetime(2026, 12, 21, 21, 5, tzinfo=UTC)), (progs[0], progs[1]))
        self.assertEqual(model.now_and_next(progs, datetime(2026, 12, 21, 21, 10, 40, tzinfo=UTC)), (progs[1], None))

    def test_a_long_gap_is_nothing_on(self) -> None:
        progs = model.parse_events([
            event("1", start="2026-12-21T20:00:00Z", end="2026-12-21T21:00:00Z", title="A"),
            event("2", start="2026-12-21T21:15:01Z", end="2026-12-21T22:00:00Z", title="B"),
        ])
        self.assertEqual(model.now_and_next(progs, datetime(2026, 12, 21, 21, 0, tzinfo=UTC)), (None, progs[1]))

    def test_the_last_programme_ends_at_its_end(self) -> None:
        progs = model.parse_events([event("1", start="2026-12-21T20:00:00Z", end="2026-12-21T21:00:00Z", title="A")])
        self.assertEqual(model.now_and_next(progs, datetime(2026, 12, 21, 21, 0, 5, tzinfo=UTC)), (None, None))

    def test_a_programme_ends_exactly_when_the_next_starts(self) -> None:
        progs = model.parse_events([
            event("1", start="2026-12-21T20:00:00Z", end="2026-12-21T21:00:00Z", title="A"),
            event("2", start="2026-12-21T21:00:00Z", end="2026-12-21T22:00:00Z", title="B"),
        ])
        now, nxt = model.now_and_next(progs, datetime(2026, 12, 21, 21, 0, tzinfo=UTC))
        self.assertEqual((now.title, nxt), ("B", None))



def tivu_event(event_id: object = 1, start: str = "21-12-2026 21:00", end: str = "21-12-2026 22:30",
               title: object = "T", categories: tuple[str, ...] = (), genres: tuple[str, ...] = (),
               description: object = None) -> dict:
    return {"id": event_id, "date_start": start, "date_end": end, "program": {
        "title": title, "description": description,
        "categories": [{"name": c} for c in categories], "genres": [{"name": g} for g in genres]}}


K2 = model.TIVU_ID_OFFSET + 67
TIVU_RAI_1 = model.TIVU_ID_OFFSET + 42


class TivuChannelsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.channels = model.parse_tivu_channels(load("tivu_channels.json"))

    def test_only_antenna_channels_are_kept_with_ids_apart_from_sky_s(self) -> None:
        by_name = {c.name: c for c in self.channels}
        self.assertEqual(set(by_name), {"Rai 1 HD", "Boing", "K2", "Cartoonito", "FRISBEE"})
        self.assertEqual(by_name["K2"].id, 1_000_067)
        self.assertTrue(all(model.is_tivu(c.id) for c in self.channels))
        self.assertFalse(model.is_tivu(ITALIA_1))

    def test_a_tivu_channel_carries_its_antenna_number_and_its_logo_for_both_themes(self) -> None:
        k2 = next(c for c in self.channels if c.name == "K2")
        self.assertEqual(k2.number, 5041)
        self.assertEqual(k2.logo, "/uploads/channel/853d68acb1f95c649d08569acc71b51a8aace48b.png")
        self.assertEqual(k2.logo_dark, k2.logo)

    def test_tivu_channels_sit_at_their_antenna_numbers_among_sky_s(self) -> None:
        sky = {c.id: c for c in model.parse_channels(load("channels.json"))}
        tivu = {c.name: c for c in self.channels}
        ordered = model.tv_order([tivu["Cartoonito"], sky[IRIS], tivu["K2"], sky[899], tivu["Boing"]])
        self.assertEqual([c.name for c in ordered], ["Rai 1 HD", "Iris HD", "Boing", "K2", "Cartoonito"])

    def test_items_without_an_id_name_or_antenna_number_are_skipped(self) -> None:
        payload = {"channels": [{"name": "No id", "is_dtt": True, "channel_dtt": 3},
                                {"id": 5, "is_dtt": True, "channel_dtt": 3},
                                {"id": 6, "name": "No number", "is_dtt": True},
                                "junk",
                                {"id": 7, "name": "Ok", "is_dtt": True, "channel_dtt": 7}]}
        self.assertEqual([c.name for c in model.parse_tivu_channels(payload)], ["Ok"])


class TivuEventsTest(unittest.TestCase):
    def test_k2_s_day_parses_with_rome_times_in_utc(self) -> None:
        got = model.parse_tivu_events(load("tivu_events_k2.json")["2026-12-21"], K2)
        self.assertEqual(len(got), 77)
        first = got[0]
        self.assertEqual(first.channel_id, K2)
        self.assertEqual(first.start, datetime(2026, 12, 21, 5, 0, tzinfo=UTC))
        self.assertEqual([p.start for p in got], sorted(p.start for p in got))

    def test_event_ids_are_negative_so_they_never_meet_sky_s(self) -> None:
        [p] = model.parse_tivu_events({"events": [tivu_event(event_id=62650696)]}, K2)
        self.assertEqual(p.event_id, -62650696)

    def test_title_synopsis_and_times(self) -> None:
        [p] = model.parse_tivu_events({"events": [tivu_event(title="Tom & Jerry", description="Gatto")]}, K2)
        self.assertEqual((p.title, p.synopsis, p.series), ("Tom & Jerry", "Gatto", None))
        self.assertEqual((p.start, p.end), (rome(2026, 12, 21, 21, 0), rome(2026, 12, 21, 22, 30)))

    def test_broken_items_are_skipped(self) -> None:
        payload = {"events": [tivu_event(event_id=None), tivu_event(title=" "), tivu_event(start="21/12/2026"),
                              tivu_event(end="21-12-2026 20:00"), "junk", tivu_event(event_id=9)]}
        self.assertEqual([p.event_id for p in model.parse_tivu_events(payload, K2)], [-9])

    def test_tivu_categories_map_to_the_groups(self) -> None:
        cases = {
            ("Film", "Commedia"): "film",
            ("Fiction", "Soap opera"): "fiction",
            ("Serie", "Poliziesco"): "fiction",
            ("Informazione", "Informazione"): "news",
            ("Sport", "Calcio"): "sport",
            ("Documentario", "Cultura"): "documentary",
            ("Intrattenimento", "Varietà"): "entertainment",
            ("Varie", "Intrattenimento"): "entertainment",
        }
        for (category, genre), want in cases.items():
            with self.subTest(category=category):
                [p] = model.parse_tivu_events({"events": [tivu_event(categories=(category,), genres=(genre,))]},
                                              TIVU_RAI_1)
                self.assertEqual((p.genre, p.subgenre, p.category), (category, genre, want))

    def test_a_programme_with_no_category_is_other(self) -> None:
        [p] = model.parse_tivu_events({"events": [tivu_event()]}, TIVU_RAI_1)
        self.assertEqual(p.category, "other")

    def test_on_a_kids_channel_everything_but_a_film_is_kids(self) -> None:
        payload = {"events": [tivu_event(event_id=1), tivu_event(event_id=2, categories=("Serie",)),
                              tivu_event(event_id=3, categories=("Film",), start="21-12-2026 22:30",
                                         end="22-12-2026 00:10")]}
        got = model.parse_tivu_events(payload, K2)
        self.assertEqual([p.category for p in got], ["kids", "kids", "film"])


if __name__ == "__main__":
    unittest.main()
