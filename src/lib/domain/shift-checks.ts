/**
 * What is wrong with a shift.
 *
 * Errors block saving. Warnings do not: the shift saves, and the owner sees
 * the warning. Jambo does not check labor law.
 */
import { z } from "zod";
import { weekdayOf } from "../time/calendar-day.ts";
import { businessDayOf, zonedTimeToUtc } from "../time/zoned.ts";
import { openingTimesOn } from "./coverage.ts";
import type {
  AvailabilityWindow,
  OpeningHours,
  ScheduleEmployee,
  ScheduleShift,
  StoreScheduleSettings,
  TimeOffRange,
} from "./schedule-types.ts";
import {
  paidMinutes,
  shiftDay,
  shiftMinutes,
  shiftsInWeek,
  shiftsOverlap,
  shiftWeekStart,
} from "./shifts.ts";

export const shiftErrorCodes = [
  "invalid_range",
  "overlap",
  "time_off",
  "inactive",
] as const;
export const shiftErrorCodeSchema = z.enum(shiftErrorCodes);
export type ShiftErrorCode = z.infer<typeof shiftErrorCodeSchema>;

export const shiftWarningCodes = [
  "outside_availability",
  "over_max_hours",
  "overtime",
  "short_rest",
  "outside_store_hours",
] as const;
export const shiftWarningCodeSchema = z.enum(shiftWarningCodes);
export type ShiftWarningCode = z.infer<typeof shiftWarningCodeSchema>;

export type ShiftCheckResult = {
  errors: ShiftErrorCode[];
  warnings: ShiftWarningCode[];
};

/** The store settings the checks need. */
export type ShiftCheckSettings = Pick<
  StoreScheduleSettings,
  "timeZone" | "weekStartsOn" | "overtimeWeeklyHours" | "minRestHours"
>;

export type ShiftCheckContext = {
  settings: ShiftCheckSettings;
  openingHours: readonly OpeningHours[];
  /** `null` for an open shift. */
  employee: ScheduleEmployee | null;
  /**
   * This employee's shifts, and nobody else's. Include the days just before
   * and after the week, or a short rest across the week's edge is missed.
   */
  employeeShifts: readonly ScheduleShift[];
  /** This employee's windows, and nobody else's. */
  availability: readonly AvailabilityWindow[];
  /** This employee's time off, and nobody else's. */
  timeOff: readonly TimeOffRange[];
};

const HOUR_MS = 60 * 60 * 1000;
const MAX_SHIFT_MINUTES = 16 * 60;

/**
 * Checks one shift, saved or not. A shift in `employeeShifts` with the same id
 * is the saved version of the one being edited, so it is ignored. A shift that
 * is not saved yet can have any id that no other shift has.
 */
export function checkShift(
  candidate: ScheduleShift,
  context: ShiftCheckContext,
): ShiftCheckResult {
  // The other checks mean nothing for a shift that cannot exist.
  if (!hasValidRange(candidate)) {
    return { errors: ["invalid_range"], warnings: [] };
  }

  const { settings, openingHours, employee, availability, timeOff } = context;
  const errors: ShiftErrorCode[] = [];
  const warnings: ShiftWarningCode[] = [];

  if (employee) {
    const others = context.employeeShifts.filter(
      ({ id }) => id !== candidate.id,
    );
    const paidHours = weeklyPaidHours(candidate, others, settings);

    if (others.some((other) => shiftsOverlap(candidate, other))) {
      errors.push("overlap");
    }
    if (isDuringTimeOff(candidate, timeOff, settings.timeZone)) {
      errors.push("time_off");
    }
    if (!employee.isActive) errors.push("inactive");

    if (!isAvailable(candidate, availability, settings.timeZone)) {
      warnings.push("outside_availability");
    }
    if (paidHours > employee.maxWeeklyHours) warnings.push("over_max_hours");
    if (paidHours > settings.overtimeWeeklyHours) warnings.push("overtime");
    if (hasShortRest(candidate, others, settings.minRestHours)) {
      warnings.push("short_rest");
    }
  }
  if (!isNearOpeningHours(candidate, openingHours, settings.timeZone)) {
    warnings.push("outside_store_hours");
  }
  return { errors, warnings };
}

/**
 * Checks every shift against the others and gives the results by shift id.
 *
 * `employees` must hold everyone who has a shift in the list, inactive people
 * too. Somebody missing is a mistake in the code that loaded the data, and
 * skipping their checks would hide real problems, so it throws.
 */
export function checkAllShifts({
  shifts,
  employees,
  availability,
  timeOff,
  settings,
  openingHours,
}: {
  shifts: readonly ScheduleShift[];
  employees: readonly ScheduleEmployee[];
  availability: readonly AvailabilityWindow[];
  timeOff: readonly TimeOffRange[];
  settings: ShiftCheckSettings;
  openingHours: readonly OpeningHours[];
}): Record<string, ShiftCheckResult> {
  const results: Record<string, ShiftCheckResult> = {};
  for (const shift of shifts) {
    const { employeeId } = shift;
    const employee = employees.find(({ id }) => id === employeeId) ?? null;
    if (employeeId !== null && !employee) {
      throw new Error(`Shift ${shift.id} has an unknown employee`);
    }
    const isTheirs = (row: { employeeId: string | null }) =>
      row.employeeId === employeeId;
    results[shift.id] = checkShift(shift, {
      settings,
      openingHours,
      employee,
      employeeShifts: shifts.filter(isTheirs),
      availability: availability.filter(isTheirs),
      timeOff: timeOff.filter(isTheirs),
    });
  }
  return results;
}

/** The same limits as the database's own rules for the `shifts` table. */
function hasValidRange(shift: ScheduleShift): boolean {
  const minutes = shiftMinutes(shift);
  return (
    minutes > 0 &&
    minutes <= MAX_SHIFT_MINUTES &&
    shift.breakMinutes >= 0 &&
    shift.breakMinutes < minutes
  );
}

/** Calendar days written as "2026-12-26" sort in date order as plain text. */
function isDuringTimeOff(
  shift: ScheduleShift,
  timeOff: readonly TimeOffRange[],
  timeZone: string,
): boolean {
  const day = shiftDay(shift, timeZone);
  return timeOff.some(
    ({ startsOn, endsOn }) => startsOn <= day && day <= endsOn,
  );
}

/**
 * Whether the person's windows cover the whole shift.
 *
 * Each window is turned into instants on the days the shift touches. Then we
 * walk through them from the start of the shift: every window that begins
 * before the point we have reached moves that point forward. A hole stops the
 * walk before the end of the shift. This way windows that touch or overlap
 * count as one, even across midnight.
 */
function isAvailable(
  shift: ScheduleShift,
  availability: readonly AvailabilityWindow[],
  timeZone: string,
): boolean {
  // A shift is at most 16 hours, so it touches one day or two.
  const firstDay = shiftDay(shift, timeZone);
  const lastDay = businessDayOf(shift.endsAt, timeZone);
  const windows = [...new Set([firstDay, lastDay])]
    .flatMap((day) =>
      availability
        .filter((window) => window.weekday === weekdayOf(day))
        .map(({ from, to }) => ({
          start: zonedTimeToUtc(day, from, timeZone),
          end: zonedTimeToUtc(day, to, timeZone),
        })),
    )
    .sort((a, b) => a.start.getTime() - b.start.getTime());

  let coveredUntil = shift.startsAt;
  for (const { start, end } of windows) {
    if (start <= coveredUntil && end > coveredUntil) coveredUntil = end;
  }
  return coveredUntil >= shift.endsAt;
}

/** Paid hours of the week the shift starts in, with the shift included. */
function weeklyPaidHours(
  shift: ScheduleShift,
  others: readonly ScheduleShift[],
  settings: ShiftCheckSettings,
): number {
  const weekStart = shiftWeekStart(shift, settings);
  const minutes = shiftsInWeek([shift, ...others], weekStart, settings)
    .map(paidMinutes)
    .reduce((sum, paid) => sum + paid, 0);
  // Compare in hours, not minutes: a limit of 4.1 hours times 60 comes out a
  // hair under 246, and exactly 246 minutes would look like too many.
  return minutes / 60;
}

/** Whether the nearest shift before or after is closer than the minimum rest. */
function hasShortRest(
  shift: ScheduleShift,
  others: readonly ScheduleShift[],
  minRestHours: number,
): boolean {
  return others
    .filter((other) => !shiftsOverlap(shift, other))
    .some((other) => {
      const [first, second] =
        other.startsAt < shift.startsAt ? [other, shift] : [shift, other];
      const rest = second.startsAt.getTime() - first.endsAt.getTime();
      return rest / HOUR_MS < minRestHours;
    });
}

/**
 * Whether the shift stays within an hour of the opening hours of the day it
 * starts on. People come in early to set up and stay late to close.
 */
function isNearOpeningHours(
  shift: ScheduleShift,
  openingHours: readonly OpeningHours[],
  timeZone: string,
): boolean {
  const day = shiftDay(shift, timeZone);
  const opening = openingTimesOn(day, openingHours);
  if (!opening) return false;
  const opens = zonedTimeToUtc(day, opening.opensAt, timeZone).getTime();
  const closes = zonedTimeToUtc(day, opening.closesAt, timeZone).getTime();
  return (
    shift.startsAt.getTime() >= opens - HOUR_MS &&
    shift.endsAt.getTime() <= closes + HOUR_MS
  );
}
