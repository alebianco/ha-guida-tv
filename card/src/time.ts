export type Section = "morning" | "afternoon" | "evening" | "night";

/** The guide day's sections in their order: Night (00–06) closes the guide day. */
export const SECTIONS: Section[] = ["morning", "afternoon", "evening", "night"];

export const GUIDE_TZ = "Europe/Rome";

const romeHour = new Intl.DateTimeFormat("en-GB", { timeZone: GUIDE_TZ, hour: "numeric", hourCycle: "h23" });
const romeTime = new Intl.DateTimeFormat("it-IT", { timeZone: GUIDE_TZ, hour: "2-digit", minute: "2-digit" });

/** How much of a programme has gone by, from 0 at its start to 1 at its end. */
export function progress(start: Date, end: Date, now: Date): number {
  const length = end.getTime() - start.getTime();
  if (length <= 0) return now >= start ? 1 : 0;
  return Math.min(1, Math.max(0, (now.getTime() - start.getTime()) / length));
}

/** The guide-day section a moment falls in, by the clock in Rome. */
export function section(at: Date): Section {
  const hour = Number(romeHour.format(at));
  if (hour < 6) return "night";
  if (hour < 12) return "morning";
  if (hour < 18) return "afternoon";
  return "evening";
}

/** "21:31", in Rome time. */
export function clock(at: Date): string {
  return romeTime.format(at);
}

const romeDate = new Intl.DateTimeFormat("en-CA", { timeZone: GUIDE_TZ, year: "numeric", month: "2-digit", day: "2-digit" });

/** The guide day (06:00 to 06:00 in Rome) a moment belongs to, as "YYYY-MM-DD". */
export function guideDay(at: Date): string {
  const hour = Number(romeHour.format(at));
  // Before 06:00 the guide day is the calendar day before; 12 hours back lands safely on it.
  return romeDate.format(hour < 6 ? new Date(at.getTime() - 12 * 3600_000) : at);
}
