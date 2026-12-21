import { css, html, LitElement, nothing, type PropertyValues } from "lit";
import { orderChannels, followedSensor } from "./data";
import { nowStyles, renderNow } from "./now-view";
import { t } from "./strings";
import type { CardConfig, ChannelDict, HomeAssistant, ProgrammeDict, View } from "./types";

const VIEWS: View[] = ["now", "today", "tomorrow"];
const TICK_MS = 60_000;
const RELOAD_MS = 60 * 60_000;

export class GuidaTvCard extends LitElement {
  static properties = {
    hass: { attribute: false },
    _config: { state: true },
    _channels: { state: true },
    _programmes: { state: true },
    _error: { state: true },
    _now: { state: true },
  };

  hass?: HomeAssistant;
  _config?: CardConfig;
  _channels?: ChannelDict[];
  _programmes: ProgrammeDict[] = [];
  _error?: string;
  _now = new Date();
  private _timer?: ReturnType<typeof setInterval>;
  private _loadedAt = 0;
  private _loading = false;

  static getStubConfig(): Partial<CardConfig> {
    return {};
  }

  setConfig(config: CardConfig): void {
    if (config.default_view && !VIEWS.includes(config.default_view)) {
      throw new Error(`default_view must be one of ${VIEWS.join(", ")}`);
    }
    this._config = config;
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
      if (Date.now() - this._loadedAt > RELOAD_MS) void this._load();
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
      this._channels = channels;
      this._error = undefined;
      this._loadedAt = Date.now();
    } catch (err) {
      this._error = (err as { code?: string }).code === "not_loaded" ? "not_loaded" : String((err as Error).message ?? err);
      this._loadedAt = Date.now() - RELOAD_MS + 5 * 60_000; // try again in five minutes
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
    return html`<ha-card>
      ${renderNow({
        channels,
        programmes: this._programmes,
        followed: followedName ? channels[0].id : null,
        now: this._now,
        dark: Boolean(this.hass.themes?.darkMode),
        language,
      })}
    </ha-card>`;
  }

  static styles = [
    css`
      ha-card {
        overflow: hidden;
      }
      .message {
        padding: 16px;
        color: var(--secondary-text-color);
      }
    `,
    nowStyles,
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
