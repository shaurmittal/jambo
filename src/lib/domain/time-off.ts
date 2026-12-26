/**
 * What a stretch of days off may be. Days are the store's calendar days, and
 * the first and the last one are both included.
 */
import { daysBetween } from "../time/calendar-day.ts";
import type { TimeOffRange } from "./schedule-types.ts";

/** Time off as the team sheet lists it. Only owners and managers get this. */
export type SavedTimeOff = TimeOffRange & { id: string; reason: string | null };

type Days = Pick<TimeOffRange, "startsOn" | "endsOn">;

/**
 * Two years. The database has no limit. A long parental leave in Canada is
 * about 18 months, and anything beyond this is more likely a wrong year.
 */
export const MAX_TIME_OFF_DAYS = 730;

export type TimeOffProblem = "ends_before_start" | "over" | "too_long";

/** How many days off it is. */
export function timeOffDays({ startsOn, endsOn }: Days): number {
  return daysBetween(startsOn, endsOn) + 1;
}

/**
 * Why these days cannot be added, or `null` when they can. `today` is the
 * store's calendar day. Days written as "2026-12-26" sort in date order as
 * plain text.
 */
export function timeOffProblem(
  days: Days,
  today: string,
): TimeOffProblem | null {
  if (days.endsOn < days.startsOn) return "ends_before_start";
  // The sheet lists current and upcoming days off. Days that are over would
  // disappear from it the moment they were saved.
  if (days.endsOn < today) return "over";
  return timeOffDays(days) > MAX_TIME_OFF_DAYS ? "too_long" : null;
}
