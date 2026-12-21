const STRINGS = {
  en: {
    next: "Next", followed: "On TV", nothing: "No programme", loading: "Loading the guide…",
    not_loaded: "Guida TV is not set up, or has no guide yet.", now: "Now", today: "Today", tomorrow: "Tomorrow",
  },
  it: {
    next: "Poi", followed: "Sulla TV", nothing: "Nessun programma", loading: "Carico la guida…",
    not_loaded: "Guida TV non è configurata o non ha ancora una guida.", now: "Ora", today: "Oggi", tomorrow: "Domani",
  },
};

export type StringKey = keyof (typeof STRINGS)["en"];

export function t(language: string, key: StringKey): string {
  return STRINGS[language.startsWith("it") ? "it" : "en"][key];
}
