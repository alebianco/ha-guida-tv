import { describe, expect, test } from "vitest";
import { checkConfig } from "../src/config";

const base = { type: "custom:guida-tv-card" };

describe("checkConfig", () => {
  test("without a height the card grows with its lists", () => {
    expect(checkConfig(base).height).toBeUndefined();
  });

  test("a CSS length is kept as it is", () => {
    expect(checkConfig({ ...base, height: "calc(100vh - 160px)" }).height).toBe("calc(100vh - 160px)");
    expect(checkConfig({ ...base, height: "600px" }).height).toBe("600px");
  });

  test("a bare number is pixels", () => {
    expect(checkConfig({ ...base, height: 600 as unknown as string }).height).toBe("600px");
  });

  test.each([[""], ["  "], [{}], ["600px; color: red"], [-5]])("%j is refused", (height) => {
    expect(() => checkConfig({ ...base, height: height as unknown as string })).toThrow(/height/);
  });

  test("an unknown default view is refused", () => {
    expect(() => checkConfig({ ...base, default_view: "later" as never })).toThrow(/default_view/);
  });
});
