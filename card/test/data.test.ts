import { describe, expect, test } from "vitest";
import { followedSensor, nowAndNext, orderChannels, watchablePlayer } from "../src/data";
import type { ChannelDict, ProgrammeDict } from "../src/types";

function p(channel_id: number, title: string, start: string, end: string): ProgrammeDict {
  return {
    channel_id, channel: `C${channel_id}`, title, start, end, minutes: 0, genre: null, subgenre: null,
    category: "other", synopsis: null,
  };
}

const LIST = [
  p(1, "News", "2026-12-21T19:00:00Z", "2026-12-21T20:31:34Z"),
  p(2, "Quiz", "2026-12-21T19:30:00Z", "2026-12-21T20:30:00Z"),
  p(1, "Dune", "2026-12-21T20:31:34Z", "2026-12-21T23:35:34Z"),
  p(1, "Late", "2026-12-21T23:35:58Z", "2026-12-22T01:00:00Z"),
];

describe("nowAndNext", () => {
  test("gives the programme on air and the one after it", () => {
    const { now, next } = nowAndNext(LIST, 1, new Date("2026-12-21T21:36:00Z"));
    expect(now?.title).toBe("Dune");
    expect(next?.title).toBe("Late");
  });
  test("in a gap gives no programme now but the next one", () => {
    const { now, next } = nowAndNext(LIST, 1, new Date("2026-12-21T23:35:40Z"));
    expect(now).toBeNull();
    expect(next?.title).toBe("Late");
  });
  test("a channel with nothing left gives nulls", () => {
    expect(nowAndNext(LIST, 2, new Date("2026-12-21T21:36:00Z"))).toEqual({ now: null, next: null });
  });
  test("a programme counts from its start, up to but not at its end", () => {
    expect(nowAndNext(LIST, 1, new Date("2026-12-21T20:31:34Z")).now?.title).toBe("Dune");
  });
});

describe("orderChannels", () => {
  const channels: ChannelDict[] = [
    { id: 1, name: "Italia 1 HD", logo: null, logo_dark: null },
    { id: 2, name: "Iris HD", logo: null, logo_dark: null },
    { id: 3, name: "Rai 1 HD", logo: null, logo_dark: null },
  ];
  test("puts the followed channel first and keeps the rest in order", () => {
    expect(orderChannels(channels, "Rai 1 HD").map((c) => c.id)).toEqual([3, 1, 2]);
  });
  test("leaves the order alone without a followed channel or with an unknown one", () => {
    expect(orderChannels(channels, null).map((c) => c.id)).toEqual([1, 2, 3]);
    expect(orderChannels(channels, "Canale 5").map((c) => c.id)).toEqual([1, 2, 3]);
  });
});

describe("followedSensor", () => {
  test("a media player maps to its Guida TV programme sensor", () => {
    expect(followedSensor("media_player.lg_tv")).toBe("sensor.guida_tv_lg_tv_programme");
  });
  test("a Guida TV sensor is taken as it is", () => {
    expect(followedSensor("sensor.guida_tv_lg_tv_programme")).toBe("sensor.guida_tv_lg_tv_programme");
  });
  test("nothing configured is nothing", () => {
    expect(followedSensor(undefined)).toBeNull();
  });
});

describe("watchablePlayer", () => {
  const states = (player: string, state: string) => ({
    [player]: { state, attributes: {} },
    "sensor.guida_tv_lg_tv_programme": { state: "Dune", attributes: { player: "media_player.lg_tv" } },
  });
  test("a followed media player that is on can be switched", () => {
    expect(watchablePlayer("media_player.lg_tv", states("media_player.lg_tv", "on"))).toBe("media_player.lg_tv");
  });
  test("a followed Guida TV sensor leads to its player", () => {
    expect(watchablePlayer("sensor.guida_tv_lg_tv_programme", states("media_player.lg_tv", "playing"))).toBe("media_player.lg_tv");
  });
  test.each(["off", "standby", "unavailable", "unknown"])("a player that is %s cannot", (state) => {
    expect(watchablePlayer("media_player.lg_tv", states("media_player.lg_tv", state))).toBeNull();
  });
  test("no followed player, or one missing, cannot", () => {
    expect(watchablePlayer(undefined, {})).toBeNull();
    expect(watchablePlayer("media_player.gone", {})).toBeNull();
  });
});
