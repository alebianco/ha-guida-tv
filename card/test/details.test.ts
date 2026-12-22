import { describe, expect, test } from "vitest";
import { detailsLine, hasDetails } from "../src/details";
import type { ProgrammeDict } from "../src/types";

function programme(over: Partial<ProgrammeDict> = {}): ProgrammeDict {
  return {
    channel_id: 10893, channel: "Cine34 HD", title: "Scusate il ritardo",
    start: "2026-12-22T10:05:00Z", end: "2026-12-22T12:15:00Z", minutes: 130,
    genre: "Film", subgenre: "Commedia", category: "film", synopsis: "Vincenzo, giovane napoletano...",
    ...over,
  };
}

describe("detailsLine", () => {
  test("is genre, subgenre and the Rome times", () => {
    expect(detailsLine(programme())).toBe("Film · Commedia · 11:05–13:15");
  });
  test("leaves out the times where the row already shows them", () => {
    expect(detailsLine(programme(), false)).toBe("Film · Commedia");
    expect(detailsLine(programme({ genre: null, subgenre: null }), false)).toBe("");
  });
  test("leaves out a missing genre or subgenre but keeps the times", () => {
    expect(detailsLine(programme({ subgenre: null }))).toBe("Film · 11:05–13:15");
    expect(detailsLine(programme({ genre: null, subgenre: null }))).toBe("11:05–13:15");
  });
});

describe("hasDetails", () => {
  test("a programme with a genre or a synopsis has something to open", () => {
    expect(hasDetails(programme())).toBe(true);
    expect(hasDetails(programme({ genre: null, subgenre: null }))).toBe(true);
    expect(hasDetails(programme({ synopsis: null }))).toBe(true);
  });
  test("one with neither has nothing to open", () => {
    expect(hasDetails(programme({ genre: null, subgenre: null, synopsis: null }))).toBe(false);
  });
});
