/**
 * The basic facts about a shift: how long it is, how much of it is paid, and
 * which day and week it belongs to.
 *
 * A shift belongs to the day it starts on, in the store's time zone, even when
 * it ends after midnight.
 */
import { startOfWeek } from "../time/calendar-day.ts";
import { businessDayOf, dayBounds, weekBounds } from "../time/zoned.ts";
import type {
  ScheduleShift,
  StoreScheduleSettings,
  TimeRange,
} from "./schedule-types.ts";

const MINUTE_MS = 60 * 1000;

/** The only part of a shift that says when it is. */
export type ShiftTimes = Pick<ScheduleShift, "startsAt" | "endsAt">;

/**
 * How long a shift is. This subtracts instants, not clock times, so it counts
 * the time really worked even when the clocks change during the shift.
 */
export function shiftMinutes(shift: ShiftTimes): number {
  return (shift.endsAt.getTime() - shift.startsAt.getTime()) / MINUTE_MS;
}

/** The minutes a person is paid for: the whole shift less the break. */
export function paidMinutes(
  shift: ShiftTimes & Pick<ScheduleShift, "breakMinutes">,
): number {
  return Math.max(0, shiftMinutes(shift) - shift.breakMinutes);
}

/** The break a new shift starts out with: 30 minutes from 6 hours up. */
export function defaultBreakMinutes(shiftMinutes: number): number {
  return shiftMinutes >= 6 * 60 ? 30 : 0;
}

/**
 * Whether two shifts share any time. One that starts exactly when the other
 * ends does not overlap it. The database refuses double bookings by the same
 * rule.
 */
export function shiftsOverlap(a: ShiftTimes, b: ShiftTimes): boolean {
  const sharedStart = Math.max(a.startsAt.getTime(), b.startsAt.getTime());
  const sharedEnd = Math.min(a.endsAt.getTime(), b.endsAt.getTime());
  return sharedStart < sharedEnd;
}

/** The business day a shift belongs to, such as "2026-12-26". */
export function shiftDay(
  shift: Pick<ScheduleShift, "startsAt">,
  timeZone: string,
): string {
  return businessDayOf(shift.startsAt, timeZone);
}

/** The first day of the store's week a shift belongs to. */
export function shiftWeekStart(
  shift: Pick<ScheduleShift, "startsAt">,
  settings: Pick<StoreScheduleSettings, "timeZone" | "weekStartsOn">,
): string {
  return startOfWeek(shiftDay(shift, settings.timeZone), settings.weekStartsOn);
}

/** The shifts that start inside a stretch of time. */
export function shiftsStartingIn<Shift extends ScheduleShift>(
  shifts: readonly Shift[],
  { start, end }: TimeRange,
): Shift[] {
  return shifts.filter(({ startsAt }) => startsAt >= start && startsAt < end);
}

/** The shifts that belong to a day. */
export function shiftsOnDay<Shift extends ScheduleShift>(
  shifts: readonly Shift[],
  day: string,
  timeZone: string,
): Shift[] {
  return shiftsStartingIn(shifts, dayBounds(day, timeZone));
}

/** The shifts that belong to the seven days from `weekStart`. */
export function shiftsInWeek<Shift extends ScheduleShift>(
  shifts: readonly Shift[],
  weekStart: string,
  settings: Pick<StoreScheduleSettings, "timeZone">,
): Shift[] {
  return shiftsStartingIn(shifts, weekBounds(weekStart, settings.timeZone));
}
