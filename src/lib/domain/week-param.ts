/**
 * Which week the Schedule page shows.
 *
 * The week is in the address, as `?week=2026-12-21`, so it survives a refresh
 * and can be bookmarked or sent to somebody. Anyone can type anything there, so
 * it is checked before it is used. Each week has one address: a day in the
 * middle of a week is sent on to the week's first day.
 */
import { addDays, isCalendarDay, startOfWeek } from "../time/calendar-day.ts";

/**
 * Show this week, or go to another address first. Going to a `null` week means
 * the page without `?week=`, which shows the current week.
 */
export type WeekParamResult =
  | { kind: "show"; weekStart: string }
  | { kind: "redirect"; weekStart: string | null };

const FIRST_DAY = "2000-01-01";
/** The last day anything in the app can be about. */
export const LAST_DAY = "2100-12-31";

/**
 * `param` is the value exactly as Next gives it: a list when the address has
 * `week` more than once. `today` is the calendar day in the store's time zone.
 */
export function resolveWeekParam(
  param: string | string[] | undefined,
  today: string,
  weekStartsOn: number,
): WeekParamResult {
  if (param === undefined) {
    return { kind: "show", weekStart: startOfWeek(today, weekStartsOn) };
  }
  if (typeof param !== "string" || !isAllowedDay(param)) {
    return { kind: "redirect", weekStart: null };
  }

  const weekStart = startOfWeek(param, weekStartsOn);
  if (weekStart === param) return { kind: "show", weekStart };
  // The week of January 1, 2000 can start in 1999, which is not allowed. Going
  // there would only send the visitor on a second time.
  return {
    kind: "redirect",
    weekStart: isAllowedDay(weekStart) ? weekStart : null,
  };
}

/** The start of the week before. */
export function previousWeek(weekStart: string): string {
  return addDays(weekStart, -7);
}

/** The start of the week after. */
export function nextWeek(weekStart: string): string {
  return addDays(weekStart, 7);
}

/**
 * Whether a text is a real day within the years the page can show. Days written
 * as "2026-12-26" sort in date order as plain text.
 */
export function isAllowedDay(text: string): boolean {
  return isCalendarDay(text) && FIRST_DAY <= text && text <= LAST_DAY;
}

/** Whether a text is a day the page can show and the first of a store's week. */
export function isWeekStart(text: string, weekStartsOn: number): boolean {
  return isAllowedDay(text) && startOfWeek(text, weekStartsOn) === text;
}
