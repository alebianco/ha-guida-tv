import { html, type TemplateResult } from "lit";
import { CATEGORIES, categoryColour, categoryLabel, type Category } from "./categories";
import { t } from "./strings";

/** The category chips: tapping one filters the view to it, tapping it again clears it. */
export function categoryChips(
  category: Category | null, dark: boolean, language: string, pick: (category: Category | null) => void,
): TemplateResult {
  return html`<div class="chips" aria-label=${t(language, "categories")}>
    ${CATEGORIES.filter((c) => c !== "other").map((c) => html`
      <button class="chip ${category === c ? "on" : ""}" aria-pressed=${category === c ? "true" : "false"}
        style="--category: ${categoryColour(c, dark)}"
        @click=${() => pick(category === c ? null : c)}>
        ${categoryLabel(c, language)}
      </button>`)}
  </div>`;
}
