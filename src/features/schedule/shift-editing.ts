/** What the page and the dialog agree on about adding and editing shifts. */
import type { PlannedShift } from "@/lib/domain/schedule-types";
import type { WeekViewInput } from "@/lib/domain/schedule-view";
import {
  editShift,
  newShift,
  type ShiftDetails,
} from "@/lib/domain/shift-edit";
import {
  defaultShiftTimes,
  formFromShift,
  shiftFromForm,
} from "@/lib/domain/shift-form";
import { defaultBreakMinutes, shiftMinutes } from "@/lib/domain/shifts";
import type { ShiftFormInput } from "./schema";

/**
 * What the dialog is about: a new shift in one cell, or a saved shift.
 * `employeeId` is `null` for an open shift, and missing when nobody was chosen
 * yet (the "Add shift" button on phones).
 */
export type ShiftTarget =
  | { kind: "add"; shiftId: string; day: string; employeeId?: string | null }
  | { kind: "edit"; shiftId: string; day: string; shift: PlannedShift };

/**
 * How the grid and the phone view open the dialog. They get `null` in its
 * place for staff, and then draw no buttons at all.
 */
export type ShiftEditing = {
  onAdd: (day: string, employeeId?: string | null) => void;
  onEdit: (shift: PlannedShift, day: string) => void;
};

/** The dialog's fields. The person can still be missing in a new shift. */
export type ShiftFormFields = Omit<ShiftFormInput, "employeeId"> & {
  employeeId?: string | null;
};

/** What the fields hold when the dialog opens. */
export function initialFields(
  target: ShiftTarget,
  { openingHours, settings }: WeekViewInput,
): ShiftFormFields {
  if (target.kind === "edit") {
    const { employeeId, day, start, end, breakMinutes } = formFromShift(
      target.shift,
      settings.timeZone,
    );
    const note = target.shift.note ?? "";
    return { employeeId, day, start, end, breakMinutes, note };
  }
  const { day, employeeId } = target;
  const times = defaultShiftTimes(day, openingHours);
  const fields = { employeeId, day, ...times, breakMinutes: 0, note: "" };
  return {
    ...fields,
    breakMinutes: usualBreak(fields, settings.timeZone),
  };
}

/** The break a new shift with these times starts out with. */
export function usualBreak(fields: ShiftFormFields, timeZone: string): number {
  const typed = shiftFromForm("typed", withPerson(fields), timeZone);
  return defaultBreakMinutes(shiftMinutes(typed));
}

/** The shift as it will be saved. */
export function typedShift(
  target: ShiftTarget,
  fields: ShiftFormFields,
  timeZone: string,
): PlannedShift {
  return target.kind === "edit"
    ? editShift(target.shift, withPerson(fields), timeZone)
    : newShift(target.shiftId, withPerson(fields), timeZone);
}

/** Until somebody is chosen, a new shift is checked as an open one. */
function withPerson(fields: ShiftFormFields): ShiftDetails {
  return { ...fields, employeeId: fields.employeeId ?? null };
}

/** Marks a cell's add button, so the keyboard can be put back on it. */
export function addTargetKey(day: string, employeeId: string | null): string {
  return `${employeeId ?? "open"} ${day}`;
}
