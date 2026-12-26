/**
 * What the owner reads when a shift has a problem.
 *
 * The checks in `shift-checks.ts` answer with codes such as "short_rest". The
 * page never shows a code, only the sentence for it from this file.
 */
import type { ShiftErrorCode, ShiftWarningCode } from "./shift-checks.ts";

/**
 * What the sentences need to know. Leave a number out when it is not known:
 * the sentence then does without it.
 */
export type ShiftMessageContext = {
  /** The person's first name, or `null` for an open shift. */
  name: string | null;
  /** The person's own weekly maximum. */
  maxWeeklyHours?: number;
  /** The store's overtime threshold. */
  overtimeWeeklyHours?: number;
  /** The store's shortest allowed rest between two shifts. */
  minRestHours?: number;
};

type Message = (context: ShiftMessageContext) => string;

// `Record` makes TypeScript refuse a code that has no sentence here.
const errorMessages: Record<ShiftErrorCode, Message> = {
  // The 16 hours is a fixed limit in shift-checks.ts, not a store setting. A
  // test fails if the two stop matching.
  invalid_range: () =>
    "A shift must end after it starts, last 16 hours at most and be longer than its break.",
  overlap: ({ name }) => `${name ?? "This person"} already has a shift then.`,
  time_off: ({ name }) => `${name ?? "This person"} has time off that day.`,
  inactive: ({ name }) => `${name ?? "This person"} is deactivated.`,
};

const warningMessages: Record<ShiftWarningCode, Message> = {
  outside_availability: ({ name }) =>
    `${name ?? "This person"} isn't available for all of this shift.`,
  over_max_hours: ({ name, maxWeeklyHours }) =>
    maxWeeklyHours === undefined
      ? `This puts ${name ?? "this person"} over their weekly maximum.`
      : `This puts ${name ?? "this person"} over their ${maxWeeklyHours}-hour week.`,
  overtime: ({ name, overtimeWeeklyHours }) =>
    overtimeWeeklyHours === undefined
      ? `This puts ${name ?? "this person"} into overtime that week.`
      : `This puts ${name ?? "this person"} over ${hours(overtimeWeeklyHours)} that week.`,
  short_rest: ({ name, minRestHours }) =>
    minRestHours === undefined
      ? `${name ?? "This person"} gets too little rest next to another shift.`
      : `${name ?? "This person"} gets less than ${hours(minRestHours)} of rest next to another shift.`,
  outside_store_hours: () =>
    "This shift is more than an hour outside opening hours, or the store is closed that day.",
};

/** The sentence for a problem that stops the shift from being saved. */
export function shiftErrorMessage(
  code: ShiftErrorCode,
  context: ShiftMessageContext,
): string {
  return errorMessages[code](context);
}

/** The sentence for a problem that does not stop the shift from being saved. */
export function shiftWarningMessage(
  code: ShiftWarningCode,
  context: ShiftMessageContext,
): string {
  return warningMessages[code](context);
}

/** The first word of a name: "Sam Carter" gives "Sam". */
export function firstName(fullName: string): string {
  return fullName.trim().split(/\s+/)[0] ?? "";
}

function hours(count: number): string {
  return count === 1 ? "1 hour" : `${count} hours`;
}
