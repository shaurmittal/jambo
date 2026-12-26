/**
 * Calendar days in a store's own time zone, written as "2026-12-22".
 *
 * A calendar day is not an instant: December 22 in Columbus starts five hours
 * after December 22 in London. These helpers never use the time zone of the
 * server or the browser. Times of day and instants are in `zoned.ts`.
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

/**
 * Throws unless `day` is a real calendar day written as "2026-12-26".
 *
 * JavaScript quietly turns "2027-02-30" into March 2. Writing the date back out
 * and comparing catches that.
 */
export function assertCalendarDay(day: string): void {
  const [year, month, date] = day.split("-").map(Number);
  const ms = Date.UTC(year, month - 1, date);
  if (Number.isNaN(ms) || new Date(ms).toISOString().slice(0, 10) !== day) {
    throw new Error(`Not a calendar day: ${day}`);
  }
}

/**
 * Whether a text is a real calendar day written as "2026-12-26". This is for
 * text that comes from outside, such as the address bar or a form, where a
 * wrong value is normal and must not throw.
 */
export function isCalendarDay(text: string): boolean {
  try {
    assertCalendarDay(text);
    return true;
  } catch {
    return false;
  }
}

/** The weekday of a calendar day: 0 is Sunday, 6 is Saturday. */
export function weekdayOf(day: string): number {
  assertCalendarDay(day);
  // The day is placed on the UTC calendar and read back from it, so the time
  // zone of the machine never comes into it.
  return new Date(dayNumber(day) * DAY_MS).getUTCDay();
}

/** The first day of the week holding `day`, for weeks starting on `weekStartsOn`. */
export function startOfWeek(day: string, weekStartsOn: number): string {
  if (!Number.isInteger(weekStartsOn) || weekStartsOn < 0 || weekStartsOn > 6) {
    throw new Error(`Not a weekday (0 to 6): ${weekStartsOn}`);
  }
  // Adding 7 before taking the remainder keeps the count from going negative.
  const daysIntoWeek = (weekdayOf(day) - weekStartsOn + 7) % 7;
  return addDays(day, -daysIntoWeek);
}

/** The seven calendar days from `weekStart`. */
export function weekDays(weekStart: string): string[] {
  assertCalendarDay(weekStart);
  return Array.from({ length: 7 }, (_, index) => addDays(weekStart, index));
}
