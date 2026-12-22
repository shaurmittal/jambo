/**
 * Calendar days in a store's own time zone, written as "2026-12-22".
 *
 * A calendar day is not an instant: December 22 in Columbus starts five hours
 * after December 22 in London. These helpers never use the time zone of the
 * server or the browser. The fuller time helpers arrive with the schedule (M3).
 */

/** The calendar day it is right now (or at `now`) in the given time zone. */
export function todayInTimeZone(timeZone: string, now: Date = new Date()) {
  // The "en-CA" format is year-month-day, which is the form the database uses.
  return new Intl.DateTimeFormat("en-CA", {
    timeZone,
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).format(now);
}

const DAY_MS = 24 * 60 * 60 * 1000;

/** A calendar day as a number of whole days, so two days can be compared. */
function dayNumber(day: string): number {
  const [year, month, date] = day.split("-").map(Number);
  if (!year || !month || !date) throw new Error(`Not a calendar day: ${day}`);
  // Date.UTC has no daylight saving, so every day is exactly 24 hours long.
  return Math.round(Date.UTC(year, month - 1, date) / DAY_MS);
}

/** Whole days from `from` to `to`. Negative when `to` is earlier. */
export function daysBetween(from: string, to: string): number {
  return dayNumber(to) - dayNumber(from);
}

/** The calendar day `count` days after `day` (or before, when negative). */
export function addDays(day: string, count: number): string {
  return new Date((dayNumber(day) + count) * DAY_MS).toISOString().slice(0, 10);
}
