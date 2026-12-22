import { css, html, nothing, type TemplateResult } from "lit";
import { type Category, categoryColour, categoryLabel } from "./categories";
import { nowAndNext } from "./data";
import { categoryChips } from "./chips";
import { channelsShowing } from "./filter";
import { t } from "./strings";
import { clock, progress } from "./time";
import type { ChannelDict, ProgrammeDict } from "./types";

export interface NowContext {
  channels: ChannelDict[];
  programmes: ProgrammeDict[];
  followed: number | null;
  now: Date;
  dark: boolean;
  language: string;
  category: Category | null;
  pickCategory(category: Category | null): void;
  /** Switches the followed TV to a channel; null when the TV is off or there is none. */
  watch: ((channelId: number) => void) | null;
}

export function logo(channel: ChannelDict, dark: boolean): TemplateResult {
  const src = (dark ? channel.logo_dark : channel.logo) ?? channel.logo ?? channel.logo_dark;
  return src
    ? html`<img class="logo" src=${src} alt=${channel.name} title=${channel.name} loading="lazy" />`
    : html`<span class="logo text" title=${channel.name}>${channel.name}</span>`;
}

function row(channel: ChannelDict, ctx: NowContext): TemplateResult {
  const { now: on, next } = nowAndNext(ctx.programmes, channel.id, ctx.now);
  const colour = categoryColour(on?.category ?? "other", ctx.dark);
  const followed = channel.id === ctx.followed;
  return html`
    <div class="row ${followed ? "followed" : ""}" style="--category: ${colour}"
      title=${on ? categoryLabel(on.category, ctx.language) : nothing}>
      ${logo(channel, ctx.dark)}
      <div class="body">
        ${on
          ? html`
              <div class="title">${on.title}</div>
              <div class="meta">
                <span>${clock(new Date(on.start))}–${clock(new Date(on.end))}</span>
                ${followed ? html`<span class="badge">${t(ctx.language, "followed")}</span>` : nothing}
                ${ctx.watch && !followed
                  ? html`<button class="watch" title=${t(ctx.language, "watch_on")}
                      @click=${() => ctx.watch?.(channel.id)}>▶ ${t(ctx.language, "watch")}</button>`
                  : nothing}
              </div>
              <div class="progress" role="progressbar" aria-valuemin="0" aria-valuemax="100"
                aria-valuenow=${Math.round(progress(new Date(on.start), new Date(on.end), ctx.now) * 100)}>
                <div style="width: ${progress(new Date(on.start), new Date(on.end), ctx.now) * 100}%"></div>
              </div>`
          : html`<div class="title dim">${t(ctx.language, "nothing")}</div>`}
        ${next
          ? html`<div class="next">${t(ctx.language, "next")} ${clock(new Date(next.start))} · ${next.title}</div>`
          : nothing}
      </div>
    </div>`;
}

export function renderNow(ctx: NowContext): TemplateResult {
  const shown = channelsShowing(ctx.channels, ctx.programmes, ctx.category, ctx.now);
  return html`
    ${categoryChips(ctx.category, ctx.dark, ctx.language, ctx.pickCategory)}
    <div class="now">
      ${shown.length ? shown.map((c) => row(c, ctx)) : html`<div class="empty">${t(ctx.language, "empty")}</div>`}
    </div>`;
}

export const nowStyles = css`
  .row {
    display: flex;
    gap: 10px;
    align-items: flex-start;
    padding: 6px 12px 6px 8px;
    border-left: 4px solid var(--category);
    border-radius: 4px;
  }
  .row + .row {
    border-top: 1px solid var(--divider-color);
  }
  .row.followed {
    background: color-mix(in srgb, var(--primary-color) 10%, transparent);
  }
  .logo {
    flex: none;
    width: 40px;
    height: 28px;
    object-fit: contain;
  }
  .logo.text {
    display: flex;
    align-items: center;
    font-size: 10px;
    line-height: 1.1;
    overflow: hidden;
    color: var(--secondary-text-color);
  }
  .body {
    flex: 1;
    min-width: 0;
  }
  .title {
    font-size: 14px;
    font-weight: 500;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .dim {
    color: var(--secondary-text-color);
    font-weight: normal;
  }
  .meta {
    display: flex;
    flex-wrap: wrap;
    gap: 2px 8px;
    font-size: 11px;
    color: var(--secondary-text-color);
  }
  .badge {
    color: var(--primary-color);
    font-weight: 500;
  }
  .watch {
    margin-left: auto;
    padding: 1px 9px;
    border: none;
    border-radius: 10px;
    font: inherit;
    font-weight: 500;
    color: var(--primary-color);
    background: color-mix(in srgb, var(--primary-color) 14%, transparent);
    cursor: pointer;
  }
  .watch:hover {
    background: color-mix(in srgb, var(--primary-color) 24%, transparent);
  }
  .progress {
    height: 3px;
    margin: 4px 0 3px;
    border-radius: 2px;
    background: var(--divider-color);
    overflow: hidden;
  }
  .now .empty {
    padding: 12px;
    color: var(--secondary-text-color);
  }
  .progress > div {
    height: 100%;
    border-radius: 2px;
    background: var(--category);
  }
  .next {
    font-size: 11px;
    color: var(--secondary-text-color);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
`;
