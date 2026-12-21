import { describe, expect, test } from "vitest";
import { CATEGORIES, CATEGORY_COLOURS, CATEGORY_LABELS, categoryColour } from "../src/categories";

describe("categories", () => {
  test("are the integration's eight, in its order", () => {
    expect(CATEGORIES).toEqual(["film", "fiction", "entertainment", "news", "sport", "documentary", "kids", "other"]);
  });
  test("each has a dark and a light colour and a label in both languages", () => {
    for (const c of CATEGORIES) {
      expect(CATEGORY_COLOURS[c].light).toMatch(/^#[0-9a-f]{6}$/);
      expect(CATEGORY_COLOURS[c].dark).toMatch(/^#[0-9a-f]{6}$/);
      expect(CATEGORY_LABELS.en[c]).toBeTruthy();
      expect(CATEGORY_LABELS.it[c]).toBeTruthy();
    }
  });
  test("the seven groups have distinct colours in each theme", () => {
    for (const mode of ["light", "dark"] as const) {
      const seven = CATEGORIES.filter((c) => c !== "other").map((c) => CATEGORY_COLOURS[c][mode]);
      expect(new Set(seven).size).toBe(7);
    }
  });
  test("an unknown category falls back to other", () => {
    expect(categoryColour("weather", true)).toBe(CATEGORY_COLOURS.other.dark);
    expect(categoryColour("film", false)).toBe(CATEGORY_COLOURS.film.light);
  });
});
