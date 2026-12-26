/**
 * "Copy last week": the shifts to create in an empty week, worked out from the
 * week before it.
 *
 * `planWeekCopy` makes the plan and `withoutBlockedShifts` runs the shift
 * checks on it. Neither checks that the target week is empty.
 */
import { addDays, daysBetween } from "../time/calendar-day.ts";
import type {
  ScheduleEmployee,
  ScheduleShift,
  StoreScheduleSettings,
  TimeOffRange,
} from "./schedule-types.ts";
import { checkAllShifts, type ShiftErrorCode } from "./shift-checks.ts";
import type { ShiftCheckRows } from "./shift-edit.ts";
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

/** Why "Copy last week" is off, and why the server refuses it too. */
export const COPY_NEEDS_EMPTY_WEEK =
  "This week already has shifts. Copy only fills an empty week.";

/**
 * A shift that is not copied, now also because of a conflict: it would overlap
 * another one, or its times do not work on a night the clocks change. An open
 * shift (`null`) can only have the second problem.
 */
export type WeekCopySkip = {
  employeeId: string | null;
  day: string;
  reason: ShiftErrorCode;
};

export type CheckedWeekCopy = {
  shifts: CopiedShift[];
  skipped: WeekCopySkip[];
};

/**
 * Runs the shift checks on the plan and moves every shift with a blocking error
 * to `skipped`. Warnings do not stop a copy.
 *
 * A copy keeps clock times, so this matters when the clocks change: a time that
 * does not exist that night moves an hour. It also matters at the week's edges,
 * where an overnight shift can reach into the next week. For that, `shifts`
 * must hold the saved shifts of the day before the week and the day after it.
 *
 * When two copied shifts run into each other, both are skipped. Which one is
 * right is for the owner to decide.
 */
export function withoutBlockedShifts(
  plan: WeekCopyPlan,
  {
    shifts: savedShifts,
    ...rows
  }: Omit<ShiftCheckRows, "shifts"> & { shifts: readonly ScheduleShift[] },
): CheckedWeekCopy {
  // The planned shifts are not saved yet, so they get ids for the checks only.
  const planned = plan.shifts.map((shift, index) => ({
    ...shift,
    id: `planned ${index}`,
  }));
  const checks = checkAllShifts({
    ...rows,
    shifts: [...savedShifts, ...planned],
  });

  const checked: CheckedWeekCopy = { shifts: [], skipped: [...plan.skipped] };
  planned.forEach(({ id, employeeId, startsAt }, index) => {
    const [reason] = checks[id].errors;
    if (reason) {
      const day = shiftDay({ startsAt }, rows.settings.timeZone);
      checked.skipped.push({ employeeId, day, reason });
    } else {
      checked.shifts.push(plan.shifts[index]);
    }
  });
  return checked;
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
