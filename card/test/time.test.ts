import { describe, expect, test } from "vitest";
import { guideDay, progress, section } from "../src/time";

// Dune on Italia 1, from the fixture.
const START = new Date("2026-12-21T20:31:34Z");
const END = new Date("2026-12-21T23:35:34Z");

describe("progress", () => {
  test("is 0 at the start and 1 at the end", () => {
    expect(progress(START, END, START)).toBe(0);
    expect(progress(START, END, END)).toBe(1);
  });
  test("is clamped before the start and after the end", () => {
    expect(progress(START, END, new Date("2026-12-21T20:00:00Z"))).toBe(0);
    expect(progress(START, END, new Date("2026-12-22T00:00:00Z"))).toBe(1);
  });
  test("is the share of the programme gone by", () => {
    expect(progress(START, END, new Date("2026-12-21T22:03:34Z"))).toBeCloseTo(0.5, 6);
  });
  test("of a zero-length programme is 1 once it starts", () => {
    expect(progress(START, START, START)).toBe(1);
  });
});

describe("section, in Rome time", () => {
  test.each([
    ["2026-12-21T23:30:00Z", "night"], // 00:30 in Rome
    ["2026-12-22T05:00:00Z", "morning"], // 06:00
    ["2026-12-22T10:59:59Z", "morning"], // 11:59:59
    ["2026-12-22T11:00:00Z", "afternoon"], // 12:00
    ["2026-12-22T17:00:00Z", "evening"], // 18:00
    ["2026-12-22T22:59:00Z", "evening"], // 23:59
    ["2026-12-22T04:59:00Z", "night"], // 05:59
  ])("%s is %s", (at, expected) => {
    expect(section(new Date(at))).toBe(expected);
  });
  test("follows the clock change on 2027-03-28", () => {
    expect(section(new Date("2027-03-27T23:30:00Z"))).toBe("night"); // 00:30 CET
    expect(section(new Date("2027-03-28T04:00:00Z"))).toBe("morning"); // 06:00 CEST
    expect(section(new Date("2027-03-28T16:00:00Z"))).toBe("evening"); // 18:00 CEST
    expect(section(new Date("2027-03-28T03:59:00Z"))).toBe("night"); // 05:59 CEST
  });
});

describe("guideDay", () => {
  test.each([
    ["2026-12-21T23:30:00Z", "2026-12-21"], // 00:30 in Rome still belongs to the 21st
    ["2026-12-22T04:59:59Z", "2026-12-21"], // 05:59:59
    ["2026-12-22T05:00:00Z", "2026-12-22"], // 06:00
    ["2027-03-28T03:59:00Z", "2027-03-27"], // 05:59 CEST
    ["2027-03-28T04:00:00Z", "2027-03-28"], // 06:00 CEST
  ])("%s is the guide day of %s", (at, day) => {
    expect(guideDay(new Date(at))).toBe(day);
  });
});
