import type { ChannelDict, ProgrammeDict } from "./types";

/** The programme on air on a channel at `at`, and the one after it. */
export function nowAndNext(
  list: ProgrammeDict[], channelId: number, at: Date,
): { now: ProgrammeDict | null; next: ProgrammeDict | null } {
  const t = at.getTime();
  const mine = list.filter((p) => p.channel_id === channelId);
  const now = mine.find((p) => Date.parse(p.start) <= t && t < Date.parse(p.end)) ?? null;
  const after = now ? Date.parse(now.end) : t;
  const next = mine.find((p) => p !== now && Date.parse(p.start) >= after) ?? null;
  return { now, next };
}

/** The channels with the followed one first; the rest keep their order. */
export function orderChannels(channels: ChannelDict[], followedName: string | null): ChannelDict[] {
  const followed = channels.find((c) => c.name === followedName);
  return followed ? [followed, ...channels.filter((c) => c !== followed)] : channels;
}

/** The Guida TV sensor that says which channel a configured player shows. */
export function followedSensor(entityId: string | undefined): string | null {
  if (!entityId) return null;
  if (entityId.startsWith("sensor.guida_tv_")) return entityId;
  const objectId = entityId.split(".", 2)[1];
  return objectId ? `sensor.guida_tv_${objectId}_programme` : null;
}
