/**
 * Moving a shift to another cell of the week: what a drop does, and which cell
 * an arrow key goes to.
 *
 * The page only shows what these functions answer. Nothing here is a new rule
 * about shifts: the times come from `moveShift`, what a change does to a posted
 * shift from `editShift`, and what is allowed from `checkShiftInWeek`.
 */
import type { PlannedShift, ScheduleShift } from "./schedule-types.ts";
import type { WeekView } from "./schedule-view.ts";
import type { ShiftErrorCode, ShiftWarningCode } from "./shift-checks.ts";
import {
  checkShiftInWeek,
  editShift,
  type ShiftCheckRows,
} from "./shift-edit.ts";
import { formFromShift, moveShift } from "./shift-form.ts";
import { shiftDay } from "./shifts.ts";

/** One cell of the grid. `null` is the row of open shifts. */
export type ShiftCell = { day: string; employeeId: string | null };

export type DropAnswer =
  /** Dropped where it came from. */
  | { kind: "unchanged" }
  /** Not allowed there. The shift stays where it is. */
  | { kind: "refused"; errors: ShiftErrorCode[] }
  /** The shift as it will be saved, and what the owner should know about it. */
  | { kind: "moved"; shift: PlannedShift; warnings: ShiftWarningCode[] };

/** What happens when a shift is dropped on a cell of the week shown. */
export function dropShift(
  shift: PlannedShift,
  cell: ShiftCell,
  week: ShiftCheckRows,
): DropAnswer {
  const { timeZone } = week.settings;
  if (isSameCell(shiftCell(shift, timeZone), cell)) {
    return { kind: "unchanged" };
  }

  // The move is saved like any other edit: the browser sends the fields, and
  // the server applies them to the saved shift with `editShift`. Doing the same
  // here means the owner sees exactly what will be saved.
  const moved = editShift(
    shift,
    {
      ...formFromShift(moveShift(shift, cell, timeZone), timeZone),
      note: shift.note ?? "",
    },
    timeZone,
  );
  const { errors, warnings } = checkShiftInWeek(moved, week);
  return errors.length > 0
    ? { kind: "refused", errors }
    : { kind: "moved", shift: moved, warnings };
}

/** The cell a shift is in. */
export function shiftCell(shift: ScheduleShift, timeZone: string): ShiftCell {
  return { day: shiftDay(shift, timeZone), employeeId: shift.employeeId };
}

export function isSameCell(a: ShiftCell, b: ShiftCell): boolean {
  return a.day === b.day && a.employeeId === b.employeeId;
}

export type MoveDirection = "left" | "right" | "up" | "down";

/** The columns and the rows a shift can move over, in the order shown. */
export type MoveRows = {
  days: readonly string[];
  employeeIds: readonly (string | null)[];
};

/** The rows of the grid, with the open shifts at the top. */
export function moveRows({ days, rows }: WeekView): MoveRows {
  return {
    days: days.map(({ day }) => day),
    employeeIds: [null, ...rows.map(({ employee }) => employee.id)],
  };
}

/** The cell next to this one, or `null` at the edge of the grid. */
export function stepCell(
  { day, employeeId }: ShiftCell,
  direction: MoveDirection,
  { days, employeeIds }: MoveRows,
): ShiftCell | null {
  const column = days.indexOf(day);
  const row = employeeIds.indexOf(employeeId);
  if (column === -1 || row === -1) return null;

  const nextDay = days[column + sideways[direction]];
  const nextEmployeeId = employeeIds[row + downward[direction]];
  // `null` is a real row, so only `undefined` means there is nothing there.
  if (nextDay === undefined || nextEmployeeId === undefined) return null;
  return { day: nextDay, employeeId: nextEmployeeId };
}

const sideways = { left: -1, right: 1, up: 0, down: 0 } as const;
const downward = { left: 0, right: 0, up: -1, down: 1 } as const;
