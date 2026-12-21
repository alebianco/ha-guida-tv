import { describe, expect, test } from "vitest";
import { bySection, filterProgrammes, openingProgramme } from "../src/filter";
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
