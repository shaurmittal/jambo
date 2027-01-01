/**
 * Turning instants, times and calendar days into the words people read.
 *
 * An instant (a `Date`) is one moment, and what a clock shows at that moment
 * depends on where the clock is. So every function here that takes an instant
 * also takes the store's time zone. Nothing reads the time zone of the server
 * or the browser, or looks at what time it is now.
 *
 * A calendar day such as "2026-12-26" is already the store's own day, so the
 * functions that take one need no time zone.
 *
 * A dash between two times or dates is an en dash (–), not a hyphen.
 */
import { addDays, assertCalendarDay } from "./calendar-day.ts";
import { minutesOfTime, utcToZoned } from "./zoned.ts";

/**
 * Minutes since midnight as the pieces of a 12-hour time: 615 is "10:15" and
 * "AM". Minutes are left out when they are zero, so 600 is just "10".
 *
 * The text is put together here, not by JavaScript's own date formatter,
 * because some versions of that put a special narrow space before "AM". It
 * looks like a space but does not match one in a search or a test.
 */
function clockPieces(minutes: number): { clock: string; half: "AM" | "PM" } {
  // 24:00, the end of the day, is midnight again.
  const hour = Math.floor(minutes / 60) % 24;
  const pastHour = minutes % 60;
  // A 12-hour clock says 12 where a 24-hour clock says 0.
  const hour12 = hour % 12 || 12;
  return {
    clock:
      pastHour === 0
        ? `${hour12}`
        : `${hour12}:${String(pastHour).padStart(2, "0")}`,
    half: hour < 12 ? "AM" : "PM",
  };
}

/** The clock in the zone at this instant, and the calendar day it is there. */
function zonedPieces(instant: Date, timeZone: string) {
  // `utcToZoned` throws on a broken date or an unknown time zone, so
  // "Invalid Date" can never reach the screen. It also keeps one formatter per
  // time zone, so formatting a whole schedule stays fast.
  const { day, minutes } = utcToZoned(instant, timeZone);
  return { day, ...clockPieces(minutes) };
}

/** The time in the zone: "10 AM", "9:30 AM", "12 PM" (noon). */
export function formatTime(instant: Date, timeZone: string): string {
  const { clock, half } = zonedPieces(instant, timeZone);
  return `${clock} ${half}`;
}

/**
 * The same style for a time of day such as "16:15" (or "16:15:00", which is how
 * the database writes it): "4:15 PM". Both "00:00" and "24:00" are "12 AM".
 */
export function formatTimeOfDay(time: string): string {
  const { clock, half } = clockPieces(minutesOfTime(time));
  return `${clock} ${half}`;
}

/**
 * A start and an end: "10 AM – 6 PM". When both are in the same half of the
 * same day, AM or PM is said once: "12 – 4 PM".
 *
 * Noon counts as PM and midnight as AM, so 10 to noon is "10 AM – 12 PM".
 */
export function formatTimeRange(
  start: Date,
  end: Date,
  timeZone: string,
): string {
  const from = zonedPieces(start, timeZone);
  const to = zonedPieces(end, timeZone);
  // The day matters too: from 10 AM to 11 AM tomorrow must not read like the
  // single hour "10 – 11 AM".
  const sayOnce = from.day === to.day && from.half === to.half;
  const first = sayOnce ? from.clock : `${from.clock} ${from.half}`;
  return `${first} – ${to.clock} ${to.half}`;
}

/**
 * The same range as it is said out loud: "12 to 4 PM". For sentences and screen
 * readers, because many of those skip the dash and read "12 4 PM".
 */
export function formatTimeRangeWords(
  start: Date,
  end: Date,
  timeZone: string,
): string {
  return formatTimeRange(start, end, timeZone).replace(" – ", " to ");
}

/**
 * The shortest form, for the coverage chip: "12–4". It does not say AM or PM,
 * so only use it where the hours are plainly a store's opening hours, and give
 * screen readers `formatTimeRange` instead.
 */
export function formatHourSpan(
  start: Date,
  end: Date,
  timeZone: string,
): string {
  const from = zonedPieces(start, timeZone);
  const to = zonedPieces(end, timeZone);
  return `${from.clock}–${to.clock}`;
}

/** A label on a chart's time axis: "10am", "12pm". */
export function formatHourLabel(instant: Date, timeZone: string): string {
  const { clock, half } = zonedPieces(instant, timeZone);
  return `${clock}${half.toLowerCase()}`;
}

// Building a formatter is slow, so each is built once and kept. "UTC" is not a
// store's time zone here. A day is placed on the UTC calendar and read back
// from the same calendar, so it cannot slip to the day before or after.
const shortNames = new Intl.DateTimeFormat("en-US", {
  timeZone: "UTC",
  weekday: "short",
  year: "numeric",
  month: "short",
  day: "numeric",
});
const longNames = new Intl.DateTimeFormat("en-US", {
  timeZone: "UTC",
  weekday: "long",
  year: "numeric",
  month: "long",
  day: "numeric",
});

/** The words for a calendar day. Throws when it is not a real day. */
function dayPieces(day: string, names: Intl.DateTimeFormat) {
  assertCalendarDay(day);
  const parts = names.formatToParts(new Date(`${day}T00:00Z`));
  const read = (type: Intl.DateTimeFormatPartTypes) =>
    parts.find((part) => part.type === type)?.value ?? "";
  return {
    weekday: read("weekday"),
    month: read("month"),
    date: read("day"),
    year: read("year"),
  };
}

/** The top of a column in the schedule: "Mon 21". */
export function formatDayShort(day: string): string {
  const { weekday, date } = dayPieces(day, shortNames);
  return `${weekday} ${date}`;
}

/** The usual way to write a day: "Sat, Dec 26". */
export function formatDayMedium(day: string): string {
  const { weekday, month, date } = dayPieces(day, shortNames);
  return `${weekday}, ${month} ${date}`;
}

/** Without the weekday, for a day that is weeks away: "Jan 6". */
export function formatMonthDay(day: string): string {
  const { month, date } = dayPieces(day, shortNames);
  return `${month} ${date}`;
}

/** In full, for screen readers: "Saturday, December 26". */
export function formatDayLong(day: string): string {
  const { weekday, month, date } = dayPieces(day, longNames);
  return `${weekday}, ${month} ${date}`;
}

/** "Saturday" */
export function formatWeekday(day: string): string {
  return dayPieces(day, longNames).weekday;
}

/** "Sat" */
export function formatWeekdayShort(day: string): string {
  return dayPieces(day, shortNames).weekday;
}

/** The first and last of the seven days from `weekStart`. */
function weekPieces(weekStart: string) {
  return {
    first: dayPieces(weekStart, shortNames),
    last: dayPieces(addDays(weekStart, 6), shortNames),
  };
}

/**
 * The seven days from `weekStart`: "Dec 21 – 27". The month is said again only
 * when it changes: "Dec 28 – Jan 3".
 */
export function formatWeekRange(weekStart: string): string {
  const { first, last } = weekPieces(weekStart);
  const end =
    first.month === last.month ? last.date : `${last.month} ${last.date}`;
  return `${first.month} ${first.date} – ${end}`;
}

/**
 * The same with the year, for screen readers and print: "Dec 21 – 27, 2026".
 * A week across a new year says both: "Dec 28, 2026 – Jan 3, 2027".
 */
export function formatWeekRangeLong(weekStart: string): string {
  const { first, last } = weekPieces(weekStart);
  if (first.year === last.year) {
    return `${formatWeekRange(weekStart)}, ${last.year}`;
  }
  return `${first.month} ${first.date}, ${first.year} – ${last.month} ${last.date}, ${last.year}`;
}

/**
 * From one day to another, for days that can be far away, such as time off:
 * "Dec 28 – 31, 2026" or "Dec 31, 2026 – Jan 1, 2027". One day alone says its
 * weekday: "Thu, Dec 31, 2026".
 */
export function formatDayRange(firstDay: string, lastDay: string): string {
  const first = dayPieces(firstDay, shortNames);
  const last = dayPieces(lastDay, shortNames);
  if (firstDay === lastDay)
    return `${formatDayMedium(firstDay)}, ${first.year}`;

  const start = `${first.month} ${first.date}`;
  const end = `${last.month} ${last.date}, ${last.year}`;
  if (first.year !== last.year) return `${start}, ${first.year} – ${end}`;
  return first.month === last.month
    ? `${start} – ${last.date}, ${last.year}`
    : `${start} – ${end}`;
}

const hoursNumber = new Intl.NumberFormat("en-US", {
  maximumFractionDigits: 2,
  signDisplay: "negative", // Never write "-0".
});

/**
 * Minutes as a number of hours, without a unit: 465 is "7.75".
 *
 * At most two decimals, so 7 hours 20 minutes is "7.33". That is for reading
 * only. Add up and multiply the minutes, never these rounded hours.
 */
export function formatHours(minutes: number): string {
  if (!Number.isInteger(minutes)) {
    throw new Error(`Not a whole number of minutes: ${minutes}`);
  }
  return hoursNumber.format(minutes / 60);
}

/**
 * A short length of time the way people say it, for breaks: "45 min", "1 h",
 * "1 h 15 min". Paid time uses `formatHours`, because payroll counts in
 * decimal hours.
 */
export function formatDuration(minutes: number): string {
  if (!Number.isInteger(minutes) || minutes < 0) {
    throw new Error(`Not a length of time in minutes: ${minutes}`);
  }
  const hours = Math.floor(minutes / 60);
  const rest = minutes % 60;
  if (hours === 0) return `${rest} min`;
  return rest === 0 ? `${hours} h` : `${hours} h ${rest} min`;
}
