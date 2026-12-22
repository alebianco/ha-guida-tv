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

interface FormField {
  name: "followed_player" | "default_view" | "height";
  selector: Record<string, unknown>;
}

const FORM_TEXT = {
  en: {
    followed_player: ["Followed player", "Its channel comes first in Now and opens Today."],
    default_view: ["Default view", "The tab the card opens on."],
    height: ["Height", "A CSS length, like 600px or calc(100vh - 150px): the tabs stay put and the lists scroll. Empty: the card grows with its rows."],
    views: { now: "Now", today: "Today", tomorrow: "Tomorrow" },
  },
  it: {
    followed_player: ["Lettore seguito", "Il suo canale viene primo in Ora e apre Oggi."],
    default_view: ["Vista iniziale", "La scheda con cui si apre la card."],
    height: ["Altezza", "Una misura CSS, come 600px o calc(100vh - 150px): le schede restano ferme e gli elenchi scorrono. Vuota: la card cresce con le righe."],
    views: { now: "Ora", today: "Oggi", tomorrow: "Domani" },
  },
} as const;

/** The form Home Assistant's card editor draws for the card's options. */
export function configForm(language: string) {
  const text = FORM_TEXT[language.startsWith("it") ? "it" : "en"];
  const schema: FormField[] = [
    { name: "followed_player", selector: { entity: { filter: [{ domain: "media_player" }, { domain: "sensor", integration: "guida_tv" }] } } },
    { name: "default_view", selector: { select: { mode: "dropdown", options: VIEWS.map((v) => ({ value: v, label: text.views[v] })) } } },
    { name: "height", selector: { text: {} } },
  ];
  return {
    schema,
    computeLabel: (field: FormField) => text[field.name][0],
    computeHelper: (field: FormField) => text[field.name][1],
    assertConfig: (config: CardConfig) => { checkConfig(config); },
  };
}
