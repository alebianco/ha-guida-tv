import type { CardConfig, View } from "./types";

export const VIEWS: View[] = ["now", "today", "tomorrow"];

/**
 * The card's options, checked. ``height`` fixes the card's height: the tabs and
 * chips stay put and the lists scroll inside. A bare number is pixels.
 */
export function checkConfig(config: CardConfig): CardConfig {
  if (config.default_view && !VIEWS.includes(config.default_view)) {
    throw new Error(`default_view must be one of ${VIEWS.join(", ")}`);
  }
  const raw: unknown = config.height;
  if (raw === undefined) return config;
  let height: string;
  if (typeof raw === "number" && raw > 0) height = `${raw}px`;
  else if (typeof raw === "string" && raw.trim() && !/[;{}]/.test(raw)) height = raw.trim();
  else throw new Error("height must be a CSS length, like 600px or calc(100vh - 160px)");
  return { ...config, height };
}
