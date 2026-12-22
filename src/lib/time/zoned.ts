/**
 * Converting between a store's clock and instants.
 *
 * An instant (a `Date`) is one moment, the same everywhere in the world. A
 * store's clock shows that moment as a calendar day and a time of day, which
 * depend on the store's time zone. The database holds instants, people read
 * clocks, and every conversion between the two goes through this file.
 *
 * Twice a year the clock and the instants disagree about how long a day is. In
 * New York in 2027:
 * - On March 14 the clock jumps from 2 AM to 3 AM. The day is 23 hours long,
 *   and 2:30 AM never happens.
 * - On November 7 the clock goes from 2 AM back to 1 AM. The day is 25 hours
 *   long, and 1:30 AM happens twice.
 *
 * So never add 24 hours to get to "tomorrow". Move the calendar day with
 * `addDays` and convert it again.
 *
 * The time zone is always passed in. Nothing here reads the time zone of the
 * server or the browser.
 */
import { addDays, assertCalendarDay } from "./calendar-day.ts";

const MINUTE_MS = 60 * 1000;
const DAY_MS = 24 * 60 * MINUTE_MS;

/**
 * Minutes since midnight for a time such as "10:30" (or "10:30:00", which is
 * how the database writes it). "24:00" is midnight at the end of the day.
 */
export function minutesOfTime(time: string): number {
  if (!/^(([01]\d|2[0-3]):[0-5]\d|24:00)(:00)?$/.test(time)) {
    throw new Error(`Not a time of day: ${time}`);
  }
  const [hours, minutes] = time.split(":").map(Number);
  return hours * 60 + minutes;
}

/** The reverse of `minutesOfTime`, always written as "HH:MM". */
export function timeOfMinutes(minutes: number): string {
  if (!Number.isInteger(minutes) || minutes < 0 || minutes > 24 * 60) {
    throw new Error(`Not minutes of a day (0 to 1440): ${minutes}`);
  }
  const twoDigits = (value: number) => String(value).padStart(2, "0");
  return `${twoDigits(Math.floor(minutes / 60))}:${twoDigits(minutes % 60)}`;
}

// Building a formatter is slow and a schedule converts hundreds of times, so
// each time zone's formatter is built once and kept.
const formatters = new Map<string, Intl.DateTimeFormat>();

function formatterFor(timeZone: string): Intl.DateTimeFormat {
  let formatter = formatters.get(timeZone);
  if (!formatter) {
    // An unknown time zone throws "Invalid time zone specified" here.
    formatter = new Intl.DateTimeFormat("en-US", {
      timeZone,
      hourCycle: "h23", // Midnight is hour 0, not hour 24.
      year: "numeric",
      month: "numeric",
      day: "numeric",
      hour: "numeric",
      minute: "numeric",
      second: "numeric",
    });
    formatters.set(timeZone, formatter);
  }
  return formatter;
}

/**
 * What the clock in the zone shows at this instant, as if that clock were set
 * to UTC. 15:00 UTC on December 26 is 10:00 in New York, so the answer is
 * 10:00 UTC on December 26. It is not a real instant. It only exists so clock
 * times can be added and subtracted without daylight saving in the way.
 */
function clockAsUtc(instant: Date, timeZone: string): number {
  const parts = formatterFor(timeZone).formatToParts(instant);
  const read = (type: Intl.DateTimeFormatPartTypes) =>
    Number(parts.find((part) => part.type === type)?.value);
  return Date.UTC(
    read("year"),
    read("month") - 1,
    read("day"),
    read("hour"),
    read("minute"),
    read("second"),
  );
}

/** How far the zone's clock is ahead of UTC at this instant, in milliseconds. */
function offsetAt(ms: number, timeZone: string): number {
  return clockAsUtc(new Date(ms), timeZone) - ms;
}

/**
 * The instant when the clock in the zone shows this day and time.
 *
 * - "24:00" is midnight at the start of the next day.
 * - A time that never happens (the clocks jump over it) moves forward by the
 *   size of the jump: 2:30 AM becomes 3:30 AM.
 * - A time that happens twice (the clocks go back) means the first one.
 */
export function zonedTimeToUtc(
  day: string,
  time: string,
  timeZone: string,
): Date {
  assertCalendarDay(day);
  const clock = Date.parse(`${day}T00:00Z`) + minutesOfTime(time) * MINUTE_MS;

  // Finding the instant needs the offset, but the offset depends on the
  // instant. So take the offset a day earlier and a day later. On most days
  // they are the same. Around a clock change they are the old and the new one.
  const before = offsetAt(clock - DAY_MS, timeZone);
  const after = offsetAt(clock + DAY_MS, timeZone);

  // Try both, and keep the ones where the clock really shows the time we want.
  const matches = [clock - before, clock - after].filter(
    (ms) => ms + offsetAt(ms, timeZone) === clock,
  );
  // Two matches: the time happens twice, so take the earlier instant.
  if (matches.length > 0) return new Date(Math.min(...matches));
  // No match: the time is skipped. Counting with the offset from before the
  // jump lands the same distance after it.
  return new Date(clock - before);
}

/**
 * The calendar day and time the clock in the zone shows at this instant, and
 * the minutes that time is after 00:00 (always equal to `minutesOfTime(time)`).
 * Seconds are dropped.
 */
export function utcToZoned(
  instant: Date,
  timeZone: string,
): { day: string; time: string; minutes: number } {
  const clock = new Date(clockAsUtc(instant, timeZone));
  const minutes = clock.getUTCHours() * 60 + clock.getUTCMinutes();
  return {
    day: clock.toISOString().slice(0, 10),
    time: timeOfMinutes(minutes),
    minutes,
  };
}

/**
 * The store's calendar day at this instant. A shift belongs to the day it
 * starts on, so pass the shift's start, even if it ends after midnight.
 */
export function businessDayOf(instant: Date, timeZone: string): string {
  return utcToZoned(instant, timeZone).day;
}

/**
 * The instants a day starts and ends (the end is the start of the next day).
 * They are 23 or 25 hours apart on the days the clocks change.
 */
export function dayBounds(
  day: string,
  timeZone: string,
): { start: Date; end: Date } {
  return {
    start: zonedTimeToUtc(day, "00:00", timeZone),
    end: zonedTimeToUtc(day, "24:00", timeZone),
  };
}

/** The instants the seven days from `weekStart` start and end. */
export function weekBounds(
  weekStart: string,
  timeZone: string,
): { start: Date; end: Date } {
  return {
    start: zonedTimeToUtc(weekStart, "00:00", timeZone),
    end: zonedTimeToUtc(addDays(weekStart, 7), "00:00", timeZone),
  };
}

/**
 * The clock hours of a day that overlap the stretch from `fromTime` to
 * `toTime`, for example the store's opening hours. An hour that is only partly
 * inside still counts: 09:30 to 17:30 gives 09:00 up to 17:00.
 *
 * Tell the hours apart by `start`, not by `time`. On the day the clocks go
 * back, a stretch over that hour holds "01:00" twice, and on the day they go
 * forward "02:00" is not there at all.
 */
export function hoursOfDay(
  day: string,
  fromTime: string,
  toTime: string,
  timeZone: string,
): { start: Date; end: Date; time: string }[] {
  const from = zonedTimeToUtc(day, fromTime, timeZone);
  const to = zonedTimeToUtc(day, toTime, timeZone);
  if (from >= to) return [];

  // Step back to the start of the clock hour, then walk forward through real
  // time. Walking instants, not clock times, is what keeps the list in order
  // with no duplicates when the clocks change.
  const minutesIntoHour = utcToZoned(from, timeZone).minutes % 60;
  let start = new Date(from.getTime() - minutesIntoHour * MINUTE_MS);
  const hours: { start: Date; end: Date; time: string }[] = [];
  while (start < to) {
    const { time, minutes } = utcToZoned(start, timeZone);
    const end = new Date(start.getTime() + (60 - (minutes % 60)) * MINUTE_MS);
    hours.push({ start, end, time });
    start = end;
  }
  return hours;
}

/**
 * The nearest quarter hour. Exactly halfway rounds up.
 *
 * This needs no time zone: every time zone in use today is a multiple of 15
 * minutes from UTC, so a quarter hour in UTC is a quarter hour everywhere.
 */
export function snapToQuarterHour(instant: Date): Date {
  const ms = instant.getTime();
  if (Number.isNaN(ms)) throw new Error("Not a real date and time");
  const quarter = 15 * MINUTE_MS;
  return new Date(Math.round(ms / quarter) * quarter);
}
