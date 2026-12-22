import { describe, expect, test } from "vitest";
import { bySection, channelsShowing, filterProgrammes, openingProgramme } from "../src/filter";
import type { ProgrammeDict } from "../src/types";

function p(channel_id: number, title: string, start: string, category = "other"): ProgrammeDict {
  return {
    channel_id, channel: `C${channel_id}`, title, start, end: start, minutes: 0, genre: null, subgenre: null,
    category, synopsis: null,
  };
}

// Tomorrow's guide day, 2026-12-22 06:00 to 2026-12-23 06:00 in Rome (UTC+1).
const LIST = [
  p(1, "Early", "2026-12-22T04:30:00Z"), // 05:30, began before the guide day: it opens the list
  p(1, "Morning news", "2026-12-22T05:00:00Z", "news"), // 06:00
  p(2, "Afternoon film", "2026-12-22T13:10:00Z", "film"), // 14:10
  p(1, "Evening film", "2026-12-22T20:30:00Z", "film"), // 21:30
  p(3, "Late film", "2026-12-22T23:30:00Z", "film"), // 00:30
  p(2, "Kids", "2026-12-22T06:00:00Z", "kids"), // 07:00
];

describe("filterProgrammes", () => {
  test("with a category gives every channel's programmes of it, in start order", () => {
    expect(filterProgrammes(LIST, "film").map((x) => x.title)).toEqual(["Afternoon film", "Evening film", "Late film"]);
    expect(new Set(filterProgrammes(LIST, "film").map((x) => x.channel_id))).toEqual(new Set([1, 2, 3]));
  });
  test("without a category gives them all, in start order", () => {
    expect(filterProgrammes(LIST, null).map((x) => x.title)).toEqual([
      "Early", "Morning news", "Kids", "Afternoon film", "Evening film", "Late film",
    ]);
  });
  test("leaves the list it was given alone", () => {
    const before = LIST.map((x) => x.title);
    filterProgrammes(LIST, null);
    expect(LIST.map((x) => x.title)).toEqual(before);
  });
});

describe("bySection", () => {
  const sections = bySection(filterProgrammes(LIST, null));
  test("has the four sections with night last", () => {
    expect(Object.keys(sections)).toEqual(["morning", "afternoon", "evening", "night"]);
  });
  test("a 00:30 programme lands in night, at the end", () => {
    expect(sections.night.map((x) => x.title)).toEqual(["Late film"]);
  });
  test("a programme that began before 06:00 opens the morning", () => {
    expect(sections.morning.map((x) => x.title)).toEqual(["Early", "Morning news", "Kids"]);
  });
  test("afternoon and evening by the Rome clock", () => {
    expect(sections.afternoon.map((x) => x.title)).toEqual(["Afternoon film"]);
    expect(sections.evening.map((x) => x.title)).toEqual(["Evening film"]);
  });
});

describe("openingProgramme", () => {
  const day = filterProgrammes(LIST.map((x) => ({ ...x, end: new Date(Date.parse(x.start) + 3600e3).toISOString() })), null);
  const at = new Date("2026-12-22T20:45:00Z"); // 21:45
  test("is the shown channel's programme on air", () => {
    expect(openingProgramme(day, 1, null, at)?.title).toBe("Evening film");
  });
  test("with a category is the first of it not over yet, on any channel", () => {
    expect(openingProgramme(day, 2, "film", at)?.title).toBe("Evening film");
  });
  test("is nothing when the channel has nothing left", () => {
    expect(openingProgramme(day, 2, null, at)).toBeUndefined();
  });
});

describe("channelsShowing", () => {
  function span(channel_id: number, title: string, start: string, end: string, category: string): ProgrammeDict {
    return { ...p(channel_id, title, start, category), end };
  }
  // At 21:00 Rome (20:00Z): channel 1 airs a film, channel 2 news with a film next,
  // channel 3 fiction with fiction next, channel 4 nothing at all.
  const NOW = [
    span(1, "Film on", "2026-12-22T19:30:00Z", "2026-12-22T21:30:00Z", "film"),
    span(2, "News", "2026-12-22T19:45:00Z", "2026-12-22T20:10:00Z", "news"),
    span(2, "Film next", "2026-12-22T20:10:00Z", "2026-12-22T22:00:00Z", "film"),
    span(3, "Fiction", "2026-12-22T19:00:00Z", "2026-12-22T20:30:00Z", "fiction"),
    span(3, "More fiction", "2026-12-22T20:30:00Z", "2026-12-22T21:30:00Z", "fiction"),
  ];
  const CHANNELS = [1, 2, 3, 4].map((id) => ({ id, name: `C${id}`, logo: null, logo_dark: null }));
  const at = new Date("2026-12-22T20:00:00Z");

  test("with a category keeps only the channels airing it now, in their order", () => {
    // Channel 2's film is next, not on air: a news row would not be a film.
    expect(channelsShowing(CHANNELS, NOW, "film", at).map((c) => c.id)).toEqual([1]);
    expect(channelsShowing(CHANNELS, NOW, "news", at).map((c) => c.id)).toEqual([2]);
  });
  test("without a category keeps every channel", () => {
    expect(channelsShowing(CHANNELS, NOW, null, at).map((c) => c.id)).toEqual([1, 2, 3, 4]);
  });
  test("a category nobody airs leaves none", () => {
    expect(channelsShowing(CHANNELS, NOW, "sport", at)).toEqual([]);
  });
});
