/**
 * Between what a person types about a shift and the shift itself.
 *
 * The add and edit dialog works the way people talk: a day, a start time and
 * an end time on the store's clock. The rules and the database work on
 * instants. Everything here goes from one to the other, and nothing here
 * decides whether a shift is allowed: that is `checkShift`.
 */
import { addDays, daysBetween } from "../time/calendar-day.ts";
import {
  minutesOfTime,
  timeOfMinutes,
  utcToZoned,
  zonedTimeToUtc,
} from "../time/zoned.ts";
import { openingTimesOn } from "./coverage.ts";
import type { OpeningHours, ScheduleShift } from "./schedule-types.ts";

/** The dialog's fields. Times are "HH:MM" on the store's clock. */
export type ShiftFormValues = {
  /** `null` for an open shift. */
  employeeId: string | null;
  /** The calendar day the shift starts on. */
  day: string;
  start: string;
  end: string;
  breakMinutes: number;
};

const DAY_MINUTES = 24 * 60;
const QUARTER_MINUTES = 15;
const MAX_BREAK_MINUTES = 4 * 60;
const DEFAULT_SHIFT_MINUTES = 8 * 60;

/**
 * The shift the fields describe. An end that is not later than the start on
 * the clock is on the next day: 20:00 to 02:00 ends after midnight.
 *
 * Equal times therefore make a 24-hour shift, which `checkShift` refuses.
 */
export function shiftFromForm(
  id: string,
  { employeeId, day, start, end, breakMinutes }: ShiftFormValues,
  timeZone: string,
): ScheduleShift {
  const endsNextDay = minutesOfTime(end) <= minutesOfTime(start);
  return {
    id,
    employeeId,
    startsAt: zonedTimeToUtc(day, start, timeZone),
    endsAt: zonedTimeToUtc(endsNextDay ? addDays(day, 1) : day, end, timeZone),
    breakMinutes,
  };
}

/**
 * The fields for a saved shift. `endsNextDay` is there so the dialog can say
 * so next to the end time. Midnight at the end of a day is "00:00" the next
 * day.
 */
export function formFromShift(
  shift: ScheduleShift,
  timeZone: string,
): ShiftFormValues & { endsNextDay: boolean } {
  const start = utcToZoned(shift.startsAt, timeZone);
  const end = utcToZoned(shift.endsAt, timeZone);
  return {
    employeeId: shift.employeeId,
    day: start.day,
    start: start.time,
    end: end.time,
    breakMinutes: shift.breakMinutes,
    endsNextDay: end.day !== start.day,
  };
}

/**
 * The times a new shift starts out with: from opening, for 8 hours or until
 * closing if that is sooner. On a day the store is closed, 9 to 5.
 */
export function defaultShiftTimes(
  day: string,
  openingHours: readonly OpeningHours[],
): { start: string; end: string } {
  const opening = openingTimesOn(day, openingHours);
  if (!opening) return { start: "09:00", end: "17:00" };

  const start = minutesOfTime(opening.opensAt);
  const end = Math.min(
    start + DEFAULT_SHIFT_MINUTES,
    minutesOfTime(opening.closesAt),
  );
  // Closing at "24:00" becomes "00:00", the way the time dropdown writes it.
  return { start: timeOfMinutes(start), end: timeOfMinutes(end % DAY_MINUTES) };
}

/**
 * The same shift on another day, for another person, or both. The clock times
 * stay the same, so 10 AM to 6 PM still reads 10 AM to 6 PM on a day the
 * clocks change. Everything else about the shift is kept.
 */
export function moveShift<Shift extends ScheduleShift>(
  shift: Shift,
  { day, employeeId }: { day: string; employeeId: string | null },
  timeZone: string,
): Shift {
  const start = utcToZoned(shift.startsAt, timeZone);
  // Only the person changes, so leave the times alone. Working them out again
  // could change them: on the night the clocks go back, 1:30 AM happens twice,
  // and the clock time does not say which one was meant.
  if (day === start.day) return { ...shift, employeeId };

  const end = utcToZoned(shift.endsAt, timeZone);
  const endDay = addDays(day, daysBetween(start.day, end.day));
  return {
    ...shift,
    employeeId,
    startsAt: zonedTimeToUtc(day, start.time, timeZone),
    endsAt: zonedTimeToUtc(endDay, end.time, timeZone),
  };
}

/** Every quarter hour of a day, "00:00" to "23:45", for the time dropdowns. */
export function quarterHourTimes(): string[] {
  return Array.from({ length: DAY_MINUTES / QUARTER_MINUTES }, (_, index) =>
    timeOfMinutes(index * QUARTER_MINUTES),
  );
}

/**
 * Whether a text is one of the times in `quarterHourTimes`. "24:00" is not:
 * the form writes midnight as "00:00".
 */
export function isQuarterHour(time: string): boolean {
  return /^([01]\d|2[0-3]):(00|15|30|45)$/.test(time);
}

/**
 * Whether the form accepts a break this long: up to 4 hours, in steps of 15
 * minutes. The database does not check the steps, so the form has to.
 */
export function breakMinutesAllowed(minutes: number): boolean {
  return (
    Number.isInteger(minutes) &&
    minutes >= 0 &&
    minutes <= MAX_BREAK_MINUTES &&
    minutes % QUARTER_MINUTES === 0
  );
}
