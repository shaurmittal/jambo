/**
 * "Copy last week": the shifts to create in an empty week, worked out from the
 * week before it.
 *
 * This only makes the plan. It does not check that the target week is empty,
 * and it does not run the shift checks.
 */
import { addDays, daysBetween } from "../time/calendar-day.ts";
import type {
  ScheduleEmployee,
  ScheduleShift,
  StoreScheduleSettings,
  TimeOffRange,
} from "./schedule-types.ts";
import { moveShift } from "./shift-form.ts";
import { shiftDay, shiftsInWeek } from "./shifts.ts";

/**
 * A shift to create. Notes are left out on purpose: "Covering for Lena" is
 * about the week it was written in.
 */
export type CopiedShift = Omit<ScheduleShift, "id">;

/** A shift that is not copied. `day` is the day it would have landed on. */
export type SkippedShift = {
  employeeId: string;
  day: string;
  reason: "inactive" | "time_off";
};

export type WeekCopyPlan = { shifts: CopiedShift[]; skipped: SkippedShift[] };

/**
 * Plans the copy. Each shift keeps its weekday, clock times and break.
 *
 * `employees` must hold everyone who has a shift in the source week, inactive
 * people too. Somebody missing is a mistake in the code that loaded the data,
 * and leaving their shifts out quietly would hide it, so it throws.
 *
 * `skipped` has one entry per shift, so its length is the number to show.
 */
export function planWeekCopy({
  sourceShifts,
  sourceWeekStart,
  targetWeekStart,
  employees,
  timeOff,
  settings,
}: {
  sourceShifts: readonly ScheduleShift[];
  sourceWeekStart: string;
  targetWeekStart: string;
  employees: readonly ScheduleEmployee[];
  timeOff: readonly TimeOffRange[];
  settings: Pick<StoreScheduleSettings, "timeZone">;
}): WeekCopyPlan {
  const { timeZone } = settings;
  const daysLater = daysBetween(sourceWeekStart, targetWeekStart);
  const copies = shiftsInWeek(sourceShifts, sourceWeekStart, settings)
    .map((shift) => {
      const day = addDays(shiftDay(shift, timeZone), daysLater);
      const { employeeId } = shift;
      return { day, shift: moveShift(shift, { day, employeeId }, timeZone) };
    })
    .sort((a, b) => byStartThenEmployee(a.shift, b.shift));

  const plan: WeekCopyPlan = { shifts: [], skipped: [] };
  for (const { day, shift } of copies) {
    const { id, employeeId, startsAt, endsAt, breakMinutes } = shift;
    if (employeeId !== null) {
      const employee = employees.find((person) => person.id === employeeId);
      if (!employee) throw new Error(`Shift ${id} has an unknown employee`);
      const reason = reasonToSkip(employee, day, timeOff);
      if (reason) {
        plan.skipped.push({ employeeId, day, reason });
        continue;
      }
    }
    plan.shifts.push({ employeeId, startsAt, endsAt, breakMinutes });
  }
  return plan;
}

/** Calendar days written as "2026-12-26" sort in date order as plain text. */
function reasonToSkip(
  employee: ScheduleEmployee,
  day: string,
  timeOff: readonly TimeOffRange[],
): SkippedShift["reason"] | null {
  if (!employee.isActive) return "inactive";
  const isOff = timeOff.some(
    ({ employeeId, startsOn, endsOn }) =>
      employeeId === employee.id && startsOn <= day && day <= endsOn,
  );
  return isOff ? "time_off" : null;
}

/** Open shifts come after the people who start at the same time. */
function byStartThenEmployee(a: ScheduleShift, b: ScheduleShift): number {
  const difference = a.startsAt.getTime() - b.startsAt.getTime();
  if (difference !== 0 || a.employeeId === b.employeeId) return difference;
  if (a.employeeId === null) return 1;
  if (b.employeeId === null) return -1;
  // Plain comparison, not `localeCompare`, whose order depends on the machine.
  return a.employeeId < b.employeeId ? -1 : 1;
}
