import type { Category } from "./categories";
import { nowAndNext } from "./data";
import { section, SECTIONS, type Section } from "./time";
import type { ChannelDict, ProgrammeDict } from "./types";

/** The programmes of one category (or all of them), in start order, then by channel. */
export function filterProgrammes(list: ProgrammeDict[], category: Category | null): ProgrammeDict[] {
  return list
    .filter((p) => category === null || p.category === category)
    .sort((a, b) => Date.parse(a.start) - Date.parse(b.start) || a.channel_id - b.channel_id);
}

/**
 * A guide day's programmes (in start order) by section, Night (00–06) last. A programme
 * that began before 06:00 but is still on at the guide day's start opens the morning.
 */
export function bySection(list: ProgrammeDict[]): Record<Section, ProgrammeDict[]> {
  const out = Object.fromEntries(SECTIONS.map((s) => [s, [] as ProgrammeDict[]])) as Record<Section, ProgrammeDict[]>;
  let daytime = false;
  for (const p of list) {
    const s = section(new Date(p.start));
    if (s !== "night") daytime = true;
    out[s === "night" && !daytime ? "morning" : s].push(p);
  }
  return out;
}

/** Where a day list opens: the first programme not over yet, on the shown channel or in the category. */
export function openingProgramme(
  list: ProgrammeDict[], channelId: number | null, category: Category | null, at: Date,
): ProgrammeDict | undefined {
  const t = at.getTime();
  return filterProgrammes(list, category).find(
    (p) => Date.parse(p.end) > t && (category !== null || p.channel_id === channelId),
  );
}

/** The channels airing a category (or anything) now or next, in the order given. */
export function channelsShowing(
  channels: ChannelDict[], list: ProgrammeDict[], category: Category | null, at: Date,
): ChannelDict[] {
  if (category === null) return channels;
  return channels.filter((c) => {
    const { now, next } = nowAndNext(list, c.id, at);
    return now?.category === category || next?.category === category;
  });
}
