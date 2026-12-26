/**
 * What saving the add or edit dialog does to a shift.
 *
 * The browser runs these to show the result at once, and the Server Action
 * runs them again to decide what is written. Because it is the same code, what
 * the owner sees first is what the database gets.
 */
import { utcToZoned } from "../time/zoned.ts";
import type {
  PlannedShift,
  ScheduleEmployee,
  ScheduleShift,
  StoreScheduleSettings,
} from "./schedule-types.ts";
import type { WeekViewInput } from "./schedule-view.ts";
import {
  checkShift,
  type ShiftCheckResult,
  type ShiftCheckSettings,
} from "./shift-checks.ts";
import { shiftFromForm, type ShiftFormValues } from "./shift-form.ts";
import { shiftWeekStart } from "./shifts.ts";

/** What a check needs, for everybody or for one person. */
export type ShiftCheckRows = Pick<
  WeekViewInput,
  "openingHours" | "shifts" | "availability" | "timeOff"
> & {
  settings: ShiftCheckSettings;
  employees: readonly ScheduleEmployee[];
};

/** Everything the dialog asks for. An empty note is no note. */
export type ShiftDetails = ShiftFormValues & { note: string };

/** A shift somebody just typed in: a draft the team has not been given. */
export function newShift(
  id: string,
  details: ShiftDetails,
  timeZone: string,
): PlannedShift {
  return {
    ...shiftFromForm(id, details, timeZone),
    note: noteOf(details),
    status: "draft",
    source: "manual",
    publishedAt: null,
  };
}

/**
 * The saved shift with the dialog's fields applied.
 *
 * A changed shift is a draft again, because the team was given the old one. It
 * keeps `publishedAt`, which is how a later delete is still counted as a change
 * the team has not been told about. When nothing changed, the answer is the
 * very same object, so a caller can compare the two with `===`.
 */
export function editShift(
  saved: PlannedShift,
  details: ShiftDetails,
  timeZone: string,
): PlannedShift {
  const typed = shiftFromForm(saved.id, details, timeZone);
  const next = {
    employeeId: typed.employeeId,
    startsAt: keepIfSameClock(saved.startsAt, typed.startsAt, timeZone),
    endsAt: keepIfSameClock(saved.endsAt, typed.endsAt, timeZone),
    breakMinutes: typed.breakMinutes,
    note: noteOf(details),
  };
  const isUnchanged =
    next.employeeId === saved.employeeId &&
    next.startsAt === saved.startsAt &&
    next.endsAt === saved.endsAt &&
    next.breakMinutes === saved.breakMinutes &&
    next.note === saved.note;
  return isUnchanged ? saved : { ...saved, ...next, status: "draft" };
}

/** Whether two shifts belong to the same week of the store. */
export function isInSameWeek(
  a: Pick<ScheduleShift, "startsAt">,
  b: Pick<ScheduleShift, "startsAt">,
  settings: Pick<StoreScheduleSettings, "timeZone" | "weekStartsOn">,
): boolean {
  return shiftWeekStart(a, settings) === shiftWeekStart(b, settings);
}

/**
 * Checks one shift, saved or only typed, against a week that holds everybody's
 * rows. `checkShift` wants one person's rows, and this picks them out.
 *
 * Like `checkAllShifts`, it throws when the shift's person is not in the data.
 */
export function checkShiftInWeek(
  candidate: ScheduleShift,
  week: ShiftCheckRows,
): ShiftCheckResult {
  const { employeeId } = candidate;
  const employee = week.employees.find(({ id }) => id === employeeId) ?? null;
  if (employeeId !== null && !employee) {
    throw new Error(`Shift ${candidate.id} has an unknown employee`);
  }
  const isTheirs = (row: { employeeId: string | null }) =>
    row.employeeId === employeeId;
  return checkShift(candidate, {
    settings: week.settings,
    openingHours: week.openingHours,
    employee,
    employeeShifts: week.shifts.filter(isTheirs),
    availability: week.availability.filter(isTheirs),
    timeOff: week.timeOff.filter(isTheirs),
  });
}

function noteOf({ note }: ShiftDetails): string | null {
  return note.trim() || null;
}

/**
 * The saved instant, unless the clock time was changed. On the night the clocks
 * go back, 1:30 AM happens twice and the clock time does not say which one was
 * meant, so an instant nobody touched must not be worked out again.
 */
function keepIfSameClock(saved: Date, typed: Date, timeZone: string): Date {
  const before = utcToZoned(saved, timeZone);
  const after = utcToZoned(typed, timeZone);
  return before.day === after.day && before.minutes === after.minutes
    ? saved
    : typed;
}
