import { css, html, nothing, type TemplateResult } from "lit";
import { categoryColour, categoryLabel, type Category } from "./categories";
import { categoryChips } from "./chips";
import { bySection, filterProgrammes } from "./filter";
import { logo } from "./now-view";
import { t } from "./strings";
import { clock, SECTIONS } from "./time";
import type { ChannelDict, ProgrammeDict } from "./types";

export interface DayContext {
  channels: ChannelDict[];
  programmes: ProgrammeDict[];
  channelId: number | null;
  category: Category | null;
  open: string | null;
  now: Date;
  dark: boolean;
  language: string;
  pickChannel(id: number): void;
  pickCategory(category: Category | null): void;
  toggle(key: string): void;
  jump(section: string): void;
}

export function programmeKey(p: ProgrammeDict): string {
  return `${p.channel_id}@${p.start}`;
}

function item(p: ProgrammeDict, ctx: DayContext, byId: Map<number, ChannelDict>): TemplateResult {
  const key = programmeKey(p);
  const t0 = ctx.now.getTime();
  const past = Date.parse(p.end) <= t0;
  const onAir = Date.parse(p.start) <= t0 && t0 < Date.parse(p.end);
  const open = ctx.open === key;
  const channel = byId.get(p.channel_id);
  const details = [p.genre, p.subgenre].filter(Boolean).join(" · ");
  return html`
    <li class="item ${past ? "past" : ""} ${onAir ? "on-air" : ""}" data-key=${key}
      style="--category: ${categoryColour(p.category, ctx.dark)}">
      <button class="line" aria-expanded=${open ? "true" : "false"} @click=${() => ctx.toggle(key)}>
        <span class="time">${clock(new Date(p.start))}</span>
        ${ctx.category && channel ? logo(channel, ctx.dark) : nothing}
        <span class="what">
          <span class="title">${p.title}</span>
          <span class="category">${categoryLabel(p.category, ctx.language)}</span>
        </span>
      </button>
      ${open
        ? html`<div class="synopsis">
            ${details ? html`<div class="details">${details} · ${clock(new Date(p.start))}–${clock(new Date(p.end))}</div>` : nothing}
            ${p.synopsis ? html`<p>${p.synopsis}</p>` : nothing}
          </div>`
        : nothing}
    </li>`;
}

export function renderDay(ctx: DayContext): TemplateResult {
  const byId = new Map(ctx.channels.map((c) => [c.id, c]));
  const chosen = ctx.category
    ? ctx.programmes.filter((p) => byId.has(p.channel_id))
    : ctx.programmes.filter((p) => p.channel_id === ctx.channelId);
  const sections = bySection(filterProgrammes(chosen, ctx.category));
  return html`
    ${ctx.category
      ? nothing
      : html`<div class="logos" role="tablist" aria-label=${t(ctx.language, "channels")}>
          ${ctx.channels.map((c) => html`
            <button role="tab" class="pick ${c.id === ctx.channelId ? "picked" : ""}"
              aria-selected=${c.id === ctx.channelId ? "true" : "false"} @click=${() => ctx.pickChannel(c.id)}>
              ${logo(c, ctx.dark)}
            </button>`)}
        </div>`}
    ${categoryChips(ctx.category, ctx.dark, ctx.language, ctx.pickCategory)}
    <div class="chips sections" aria-label=${t(ctx.language, "sections")}>
      ${SECTIONS.map((s) => html`
        <button class="chip plain" ?disabled=${!sections[s].length} @click=${() => ctx.jump(s)}>${t(ctx.language, s)}</button>`)}
    </div>
    <div class="list">
      ${SECTIONS.every((s) => !sections[s].length)
        ? html`<div class="empty">${t(ctx.language, "empty")}</div>`
        : SECTIONS.filter((s) => sections[s].length).map((s) => html`
            <h3 class="section" data-section=${s}>${t(ctx.language, s)}</h3>
            <ul>${sections[s].map((p) => item(p, ctx, byId))}</ul>`)}
    </div>`;
}

export const dayStyles = css`
  .logos, .chips {
    display: flex;
    gap: 6px;
    overflow-x: auto;
    padding: 6px 12px;
    scrollbar-width: none;
  }
  .logos::-webkit-scrollbar, .chips::-webkit-scrollbar {
    display: none;
  }
  .chips.sections {
    padding-top: 0;
  }
  button {
    font: inherit;
    color: inherit;
    background: none;
    border: none;
    padding: 0;
    cursor: pointer;
    text-align: left;
  }
  .pick {
    flex: none;
    padding: 2px 4px;
    border-radius: 8px;
    border: 2px solid transparent;
  }
  .pick.picked {
    border-color: var(--primary-color);
  }
  .chip {
    flex: none;
    font-size: 12px;
    padding: 3px 10px;
    border-radius: 14px;
    border: 1px solid var(--divider-color);
    white-space: nowrap;
  }
  .chip:not(.plain)::before {
    content: "";
    display: inline-block;
    width: 8px;
    height: 8px;
    margin-right: 6px;
    border-radius: 50%;
    background: var(--category);
  }
  .chip.on {
    border-color: var(--category);
    background: color-mix(in srgb, var(--category) 18%, transparent);
  }
  .chip:disabled {
    opacity: 0.4;
    cursor: default;
  }
  .list {
    max-height: 480px;
    overflow-y: auto;
    position: relative;
    padding: 0 12px 12px;
  }
  .section {
    margin: 0;
    padding: 6px 0 2px;
    font-size: 12px;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--secondary-text-color);
  }
  ul {
    list-style: none;
    margin: 0;
    padding: 0;
  }
  .item {
    border-left: 4px solid var(--category);
    border-radius: 4px;
    margin: 3px 0;
  }
  .item.past {
    opacity: 0.45;
  }
  .item.on-air {
    background: color-mix(in srgb, var(--category) 12%, transparent);
  }
  .line {
    display: flex;
    gap: 10px;
    align-items: center;
    width: 100%;
    padding: 4px 8px;
    min-height: 40px;
    box-sizing: border-box;
  }
  .time {
    flex: none;
    width: 40px;
    font-size: 13px;
    font-variant-numeric: tabular-nums;
    color: var(--secondary-text-color);
  }
  .line .logo {
    width: 36px;
    height: 24px;
  }
  .what {
    display: flex;
    flex-direction: column;
    min-width: 0;
  }
  .what .title {
    font-size: 14px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .what .category {
    font-size: 11px;
    color: var(--secondary-text-color);
  }
  .synopsis {
    padding: 0 8px 10px 60px;
    font-size: 13px;
    color: var(--secondary-text-color);
  }
  .synopsis p {
    margin: 4px 0 0;
  }
  .empty {
    padding: 16px 0;
    color: var(--secondary-text-color);
  }
`;
