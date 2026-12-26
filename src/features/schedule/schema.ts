/**
 * What the schedule's forms may send. The dialog checks with these schemas
 * while somebody types, and the Server Actions check again with the same ones,
 * because anybody can send a request without using the dialog.
 *
 * Every rule has a sentence of its own. Zod's own messages ("expected string,
 * received undefined") must never reach a person.
 */
import { z } from "zod";
import { breakMinutesAllowed, isQuarterHour } from "@/lib/domain/shift-form";
import { isAllowedDay } from "@/lib/domain/week-param";

/** The database has no limit for a note, so this is the only one. */
export const NOTE_MAX_LENGTH = 200;

const quarterHour = z
  .string("Choose a time.")
  .refine(isQuarterHour, "Choose a time on a quarter hour.");

/** The fields of the add and edit dialog. */
export const shiftFormSchema = z.object(
  {
    // `null` is an open shift. A missing value means nobody chose yet.
    employeeId: z.uuid("Choose who works it, or Open shift.").nullable(),
    day: z.string("Choose a day.").refine(isAllowedDay, "Choose a day."),
    start: quarterHour,
    end: quarterHour,
    breakMinutes: z
      .number("Choose a break.")
      .refine(breakMinutesAllowed, "Choose a break of up to 4 hours."),
    note: z
      .string("Write the note as text.")
      .trim()
      .max(NOTE_MAX_LENGTH, `Keep the note under ${NOTE_MAX_LENGTH} letters.`),
  },
  "Fill in the shift.",
);

const shiftId = z.uuid("Jambo can't tell which shift this is.");

/**
 * The browser makes up the id of a new shift. The block it shows at once and
 * the saved shift are then the same one, so nothing jumps when the real one
 * arrives, and a request that is sent twice cannot make two shifts.
 */
export const createShiftSchema = shiftFormSchema.extend({ shiftId });
export const updateShiftSchema = shiftFormSchema.extend({ shiftId });
export const deleteShiftSchema = z.object({ shiftId }, "Choose a shift.");

export type ShiftFormInput = z.input<typeof shiftFormSchema>;
export type ShiftFormOutput = z.output<typeof shiftFormSchema>;
export type SaveShiftInput = z.input<typeof updateShiftSchema>;
export type DeleteShiftInput = z.input<typeof deleteShiftSchema>;

/** What each of the shift actions answers. It never holds pay or cost. */
export type ShiftActionResult =
  { ok: true; shiftId: string } | { ok: false; error: string };
