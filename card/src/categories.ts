export const CATEGORIES = ["film", "fiction", "entertainment", "news", "sport", "documentary", "kids", "other"] as const;
export type Category = (typeof CATEGORIES)[number];

/**
 * The seven groups take the first seven slots of a validated categorical palette, in this
 * fixed order; "other" is a neutral grey. Light is checked on Home Assistant's white card,
 * dark on its #1c1c1c card: every hard check passes in both. Four light steps sit under 3:1
 * on white, so every row also prints its category name: colour is never the only cue.
 */
export const CATEGORY_COLOURS: Record<Category, { dark: string; light: string }> = {
  film: { light: "#257de0", dark: "#338ced" },
  fiction: { light: "#f47230", dark: "#e76624" },
  entertainment: { light: "#00b894", dark: "#00a888" },
  news: { light: "#f2a600", dark: "#d28e05" },
  sport: { light: "#ee7fac", dark: "#e24d8b" },
  documentary: { light: "#008a17", dark: "#0aac23" },
  kids: { light: "#6a4ce2", dark: "#9887ef" },
  other: { light: "#9c9c9c", dark: "#6b6b6b" },
};

export const CATEGORY_LABELS: Record<"en" | "it", Record<Category, string>> = {
  en: {
    film: "Film", fiction: "Fiction", entertainment: "Entertainment", news: "News", sport: "Sport",
    documentary: "Documentary", kids: "Kids", other: "Other",
  },
  it: {
    film: "Film", fiction: "Fiction", entertainment: "Intrattenimento", news: "Informazione", sport: "Sport",
    documentary: "Documentari", kids: "Ragazzi", other: "Altro",
  },
};

export function isCategory(value: string): value is Category {
  return (CATEGORIES as readonly string[]).includes(value);
}

export function categoryColour(category: string, dark: boolean): string {
  const colours = CATEGORY_COLOURS[isCategory(category) ? category : "other"];
  return dark ? colours.dark : colours.light;
}

export function categoryLabel(category: string, language: string): string {
  const labels = CATEGORY_LABELS[language.startsWith("it") ? "it" : "en"];
  return labels[isCategory(category) ? category : "other"];
}
