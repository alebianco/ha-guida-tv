import { css, html, LitElement, nothing, type PropertyValues } from "lit";
import type { Category } from "./categories";
import { checkConfig, configForm, VIEWS } from "./config";
import { followedSensor, orderChannels, watchablePlayer } from "./data";
import { dayStyles, renderDay } from "./day-view";
import { programmeKey } from "./details";
import { openingProgramme } from "./filter";
import { nowStyles, renderNow } from "./now-view";
import { t, type StringKey } from "./strings";
import { guideDay } from "./time";
import type { CardConfig, ChannelDict, HomeAssistant, ProgrammeDict, View } from "./types";

const TICK_MS = 60_000;
const RELOAD_MS = 60 * 60_000;
/** The integration fetches the new guide day at 06:05; the card turns its day after that. */
const ROLLOVER_LAG_MS = 10 * 60_000;

function cardDay(at: Date): string {
  return guideDay(new Date(at.getTime() - ROLLOVER_LAG_MS));
}

export class GuidaTvCard extends LitElement {
  static properties = {
    hass: { attribute: false },
    _config: { state: true },
    _channels: { state: true },
    _programmes: { state: true },
    _error: { state: true },
    _now: { state: true },
    _view: { state: true },
    _channelId: { state: true },
    _category: { state: true },
    _open: { state: true },
  };

  hass?: HomeAssistant;
  _config?: CardConfig;
  _channels?: ChannelDict[];
  _programmes: ProgrammeDict[] = [];
  _days: Record<"today" | "tomorrow", ProgrammeDict[]> = { today: [], tomorrow: [] };
  _view: View = "now";
  _channelId: number | null = null;
  _category: Category | null = null;
  _open: string | null = null;
  private _scrolled = "";
  private _shownChannel: number | null = null;
  _error?: string;
  _now = new Date();
  private _timer?: ReturnType<typeof setInterval>;
  private _loadedAt = 0;
  private _loadedDay = "";
  private _loading = false;

  static getStubConfig(): Partial<CardConfig> {
    return {};
  }

  /** Home Assistant draws the card editor from this form. */
  static getConfigForm() {
    return configForm(document.documentElement.lang || navigator.language || "en");
  }

  setConfig(config: CardConfig): void {
    this._config = checkConfig(config);
    this._view = this._config.default_view ?? "now";
    if (this._config.height) this.style.setProperty("--guida-tv-height", this._config.height);
    else this.style.removeProperty("--guida-tv-height");
  }

  getCardSize(): number {
    return 1 + (this._channels?.length ?? 3) * 2;
  }

  getGridOptions(): Record<string, unknown> {
    return { columns: "full", min_columns: 6 };
  }

  connectedCallback(): void {
    super.connectedCallback();
    this._now = new Date();
    this._timer = setInterval(() => {
      this._now = new Date();
      // Reload hourly, and when the guide day has turned (just after 06:05) so Today is today.
      if (Date.now() - this._loadedAt > RELOAD_MS || cardDay(this._now) !== this._loadedDay) void this._load();
    }, TICK_MS);
  }

  disconnectedCallback(): void {
    super.disconnectedCallback();
    clearInterval(this._timer);
  }

  protected willUpdate(changed: PropertyValues): void {
    if (changed.has("hass") && this.hass && !this._loadedAt && !this._loading) void this._load();
  }

  private async _load(): Promise<void> {
    if (!this.hass || this._loading) return;
    this._loading = true;
    try {
      const [channels, today, tomorrow] = await Promise.all([
        this.hass.callWS<ChannelDict[]>({ type: "guida_tv/channels" }),
        this.hass.callWS<ProgrammeDict[]>({ type: "guida_tv/programmes", day: "today" }),
        this.hass.callWS<ProgrammeDict[]>({ type: "guida_tv/programmes", day: "tomorrow" }),
      ]);
      const seen = new Set<string>();
      this._programmes = [...today, ...tomorrow].filter((p) => {
        const key = `${p.channel_id}@${p.start}`;
        return seen.has(key) ? false : (seen.add(key), true);
      });
      this._days = { today, tomorrow };
      this._channels = channels;
      this._error = undefined;
      this._loadedAt = Date.now();
      this._loadedDay = cardDay(new Date());
    } catch (err) {
      this._error = (err as { code?: string }).code === "not_loaded" ? "not_loaded" : String((err as Error).message ?? err);
      this._loadedAt = Date.now() - RELOAD_MS + 5 * 60_000; // try again in five minutes
      this._loadedDay = cardDay(new Date());
    } finally {
      this._loading = false;
    }
  }

  private get _language(): string {
    return this.hass?.locale?.language ?? this.hass?.language ?? "en";
  }

  private _followed(channels: ChannelDict[]): string | null {
    const sensor = followedSensor(this._config?.followed_player);
    const name = sensor ? this.hass?.states[sensor]?.attributes.channel : null;
    return typeof name === "string" && channels.some((c) => c.name === name) ? name : null;
  }

  render() {
    if (!this.hass || !this._config) return nothing;
    const language = this._language;
    if (this._error) {
      return html`<ha-card><div class="message">${this._error === "not_loaded" ? t(language, "not_loaded") : this._error}</div></ha-card>`;
    }
    if (!this._channels) return html`<ha-card><div class="message">${t(language, "loading")}</div></ha-card>`;
    const followedName = this._followed(this._channels);
    const channels = orderChannels(this._channels, followedName);
    const dark = Boolean(this.hass.themes?.darkMode);
    const view = this._view;
    const channelId = this._channelId ?? channels[0]?.id ?? null;
    this._shownChannel = channelId;
    return html`<ha-card class=${this._config.height ? "fixed" : ""}>
      <div class="tabs" role="tablist" aria-label=${t(language, "views")}>
        ${VIEWS.map((v) => html`
          <button role="tab" class="tab ${v === view ? "on" : ""}" aria-selected=${v === view ? "true" : "false"}
            @click=${() => this._pickView(v)}>${t(language, v as StringKey)}</button>`)}
      </div>
      ${view === "now"
        ? renderNow({
            channels, programmes: this._programmes, followed: followedName ? channels[0].id : null,
            now: this._now, dark, language, category: this._category, open: this._open,
            pickCategory: (c) => { this._category = c; this._open = null; },
            toggle: (key) => { this._open = this._open === key ? null : key; },
            watch: this._watcher(),
          })
        : renderDay({
            channels, programmes: this._days[view], channelId, category: this._category, open: this._open,
            now: this._now, dark, language,
            pickChannel: (id) => { this._channelId = id; this._category = null; this._open = null; },
            pickCategory: (c) => { this._category = c; this._open = null; },
            toggle: (key) => { this._open = this._open === key ? null : key; },
            jump: (section) => this._scrollTo(`[data-section="${section}"]`),
          })}
    </ha-card>`;
  }

  /** Switches the followed TV through Guida TV's watch action, and says so when it cannot. */
  private _watcher(): ((channelId: number) => void) | null {
    const hass = this.hass;
    const player = hass ? watchablePlayer(this._config?.followed_player, hass.states) : null;
    if (!hass || !player) return null;
    return (channelId) => {
      hass.callService("guida_tv", "watch", { entity_id: player, channel: channelId }).catch((err: unknown) => {
        const message = err instanceof Error ? err.message : (err as { message?: string })?.message ?? String(err);
        this.dispatchEvent(new CustomEvent("hass-notification", { detail: { message }, bubbles: true, composed: true }));
      });
    };
  }

  private _pickView(view: View): void {
    this._view = view;
    this._open = null;
  }

  /** Scrolls the day list, never the page, so a dashboard does not jump. */
  private _scrollTo(selector: string): void {
    const list = this.renderRoot.querySelector<HTMLElement>(".list");
    const target = list?.querySelector<HTMLElement>(selector);
    if (!list || !target) return;
    list.scrollTop = target.getBoundingClientRect().top - list.getBoundingClientRect().top + list.scrollTop;
  }

  protected updated(): void {
    if (this._view === "now" || !this._channels) return;
    const key = `${this._view}|${this._shownChannel}|${this._category}|${this._loadedAt}`;
    if (key === this._scrolled) return;
    this._scrolled = key;
    const onAir = this._view === "today"
      ? openingProgramme(this._days.today, this._shownChannel, this._category, this._now)
      : undefined;
    if (onAir) this._scrollTo(`[data-key="${programmeKey(onAir)}"]`);
    else this.renderRoot.querySelector<HTMLElement>(".list")?.scrollTo({ top: 0 });
  }

  static styles = [
    css`
      ha-card {
        overflow: hidden;
      }
      /* With a height, the tabs and chips stay put and the list scrolls. */
      ha-card.fixed {
        height: var(--guida-tv-height);
        display: flex;
        flex-direction: column;
      }
      ha-card.fixed > * {
        flex: none;
      }
      ha-card.fixed > .now,
      ha-card.fixed > .list {
        flex: 1 1 auto;
        min-height: 0;
        max-height: none;
        overflow-y: auto;
      }
      .tabs {
        display: flex;
        border-bottom: 1px solid var(--divider-color);
      }
      .tab {
        flex: 1;
        font: inherit;
        color: var(--secondary-text-color);
        background: none;
        border: none;
        border-bottom: 2px solid transparent;
        padding: 10px 8px 8px;
        text-align: center;
        cursor: pointer;
      }
      .tab.on {
        color: var(--primary-text-color);
        border-bottom-color: var(--primary-color);
        font-weight: 500;
      }
      .message {
        padding: 16px;
        color: var(--secondary-text-color);
      }
    `,
    nowStyles,
    dayStyles,
  ];
}

if (!customElements.get("guida-tv-card")) customElements.define("guida-tv-card", GuidaTvCard);

declare global {
  interface Window {
    customCards?: { type: string; name: string; description: string; preview?: boolean }[];
  }
}

window.customCards = window.customCards ?? [];
if (!window.customCards.some((c) => c.type === "guida-tv-card")) {
  window.customCards.push({
    type: "guida-tv-card",
    name: "Guida TV",
    description: "What is on now, today and tomorrow on the picked channels.",
    preview: false,
  });
}
