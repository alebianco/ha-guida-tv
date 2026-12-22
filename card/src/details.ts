import { html, nothing, type TemplateResult } from "lit";
import { clock } from "./time";
import type { ProgrammeDict } from "./types";

/** Identifies a programme in the guide: its channel and its start. */
export function programmeKey(p: ProgrammeDict): string {
  return `${p.channel_id}@${p.start}`;
}

/** Genre, subgenre and the times: "Film · Commedia · 11:05–13:15"; without times where the row shows them. */
export function detailsLine(p: ProgrammeDict, times = true): string {
  const span = times ? `${clock(new Date(p.start))}–${clock(new Date(p.end))}` : null;
  return [p.genre, p.subgenre, span].filter(Boolean).join(" · ");
}

/** Whether opening the programme shows more than its times. */
export function hasDetails(p: ProgrammeDict): boolean {
  return Boolean(p.genre || p.subgenre || p.synopsis);
}

/** The opened programme's details, the same in Now and in a day's list. */
export function renderDetails(p: ProgrammeDict, times = true): TemplateResult {
  const line = detailsLine(p, times);
  return html`<div class="synopsis">
    ${line ? html`<div class="details">${line}</div>` : nothing}
    ${p.synopsis ? html`<p>${p.synopsis}</p>` : nothing}
  </div>`;
}
