import { describe, expect, test } from "vitest";
import { checkConfig, configForm } from "../src/config";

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

describe("configForm", () => {
  const form = configForm("en");
  const field = (name: string) => form.schema.find((f) => f.name === name)!;

  test("offers the three options, in the order the README lists them", () => {
    expect(form.schema.map((f) => f.name)).toEqual(["followed_player", "default_view", "height"]);
  });

  test("the followed player is a media player or a Guida TV programme sensor", () => {
    expect(field("followed_player").selector).toEqual({
      entity: { filter: [{ domain: "media_player" }, { domain: "sensor", integration: "guida_tv" }] },
    });
  });

  test("the default view is picked from the three views", () => {
    const select = field("default_view").selector as { select: { options: { value: string }[] } };
    expect(select.select.options.map((o) => o.value)).toEqual(["now", "today", "tomorrow"]);
  });

  test("labels follow the language", () => {
    expect(form.computeLabel(field("height"))).toBe("Height");
    expect(configForm("it-IT").computeLabel(field("height"))).toBe("Altezza");
    expect(configForm("it").computeHelper(field("height"))).toMatch(/calc\(100vh/);
  });

  test("a bad height sends the editor back to YAML with the reason", () => {
    expect(() => form.assertConfig({ ...base, height: "1px; x" })).toThrow(/height/);
    expect(() => form.assertConfig({ ...base, height: "600px" })).not.toThrow();
  });
});
