/**
 * What the team sheet's forms may send. As in `schema.ts`, the forms and the
 * Server Actions check with the same rules, and every rule has a sentence of
 * its own.
 *
 * The forms send what was typed. The hourly rate leaves the browser as text
 * such as "21.50", and only the checked result holds whole cents.
 */
import { z } from "zod";
import {
  availabilityKinds,
  isWindowEnd,
  isWindowStart,
} from "@/lib/domain/availability-form";
import { employeeColors } from "@/lib/domain/schedule-enums";
import { timeOffProblem, type TimeOffProblem } from "@/lib/domain/time-off";
import { isAllowedDay } from "@/lib/domain/week-param";
import {
  MAX_HOURLY_RATE_CENTS,
  parseHourlyRate,
  type ParsedRate,
} from "@/lib/money/parse";

// The database only asks that a name and a role are not empty.
export const NAME_MAX_LENGTH = 80;
export const ROLE_MAX_LENGTH = 60;
export const REASON_MAX_LENGTH = 200;
/** All the hours in a week. The database has the same limit. */
const MAX_WEEKLY_HOURS = 168;
/** Far more than anybody needs. It keeps a made-up request small. */
const MAX_WINDOWS_A_DAY = 10;

const rateMessages: Record<
  Extract<ParsedRate, { ok: false }>["reason"],
  string
> = {
  missing: "Type an hourly rate, such as 21.50.",
  negative: "An hourly rate can't be below zero.",
  unclear: "Type the rate as an amount, such as 21.50.",
  too_high: `Type a rate of ${MAX_HOURLY_RATE_CENTS / 100} an hour or less.`,
};

/** Text such as "21.50" goes in, and 2150 comes out. */
const hourlyRateCents = z
  .string("Type an hourly rate, such as 21.50.")
  .transform((text, context) => {
    const parsed = parseHourlyRate(text);
    if (parsed.ok) return parsed.cents;
    context.addIssue({ code: "custom", message: rateMessages[parsed.reason] });
    return z.NEVER;
  });

const hoursMessage = `Type hours between 1 and ${MAX_WEEKLY_HOURS}, such as 24 or 37.5.`;

/** Text such as "37.5" goes in, and the number comes out. */
const weeklyHours = z
  .string(hoursMessage)
  .trim()
  // The database keeps two decimals and would round a third one away.
  .regex(/^\d{1,3}(\.\d{1,2})?$/, hoursMessage)
  .transform(Number)
  .refine((hours) => hours >= 1 && hours <= MAX_WEEKLY_HOURS, hoursMessage);

const dayAvailability = z
  .object(
    {
      kind: z.enum(availabilityKinds, "Choose when they can work."),
      windows: z
        .array(
          z.object(
            {
              from: z.string("Choose a time."),
              to: z.string("Choose a time."),
            },
            "Choose the hours.",
          ),
          "Choose the hours.",
        )
        .min(1, "Choose the hours.")
        .max(MAX_WINDOWS_A_DAY, "Use fewer stretches of hours in one day."),
    },
    "Choose when they can work.",
  )
  // Hours that are only remembered behind "Unavailable" do not count.
  .superRefine(({ kind, windows }, context) => {
    if (kind !== "hours") return;
    windows.forEach(({ from, to }, index) => {
      const add = (field: "from" | "to", message: string) =>
        context.addIssue({
          code: "custom",
          path: ["windows", index, field],
          message,
        });
      if (!isWindowStart(from)) add("from", "Choose a time on a quarter hour.");
      else if (!isWindowEnd(to)) add("to", "Choose a time on a quarter hour.");
      else if (to <= from) add("to", "Choose an end that is after the start.");
    });
  });

/** The fields for adding and editing a person. */
export const employeeFormSchema = z.object(
  {
    fullName: z
      .string("Type their name.")
      .trim()
      .min(1, "Type their name.")
      .max(NAME_MAX_LENGTH, `Keep the name under ${NAME_MAX_LENGTH} letters.`),
    roleTitle: z
      .string("Type their role.")
      .trim()
      .min(1, "Type their role, such as Sales associate.")
      .max(ROLE_MAX_LENGTH, `Keep the role under ${ROLE_MAX_LENGTH} letters.`),
    hourlyRate: hourlyRateCents,
    maxWeeklyHours: weeklyHours,
    color: z.enum(employeeColors, "Choose a color."),
    availability: z
      .array(dayAvailability, "Choose when they can work.")
      .length(7, "Choose when they can work on each day."),
  },
  "Fill in the person's details.",
);

const employeeId = z.uuid("Jambo can't tell which person this is.");
const timeOffId = z.uuid("Jambo can't tell which time off this is.");
const isActive = z.boolean("Jambo can't tell if they are active.");

export const saveEmployeeSchema = employeeFormSchema.extend({
  /** `null` adds a new person. */
  employeeId: employeeId.nullable(),
});

export const setEmployeeActiveSchema = z.object(
  { employeeId, isActive },
  "Choose a person.",
);

const timeOffMessages: Record<TimeOffProblem, string> = {
  ends_before_start: "Choose a last day that is on or after the first.",
  over: "These days are already over. Choose a last day from today on.",
  too_long: "Time off can be up to 2 years. Check the year.",
};

/** "abort", so that two days are only compared once both are real days. */
const realDay = (message: string) =>
  z.string(message).refine(isAllowedDay, { message, abort: true });

const timeOffFields = {
  startsOn: realDay("Choose the first day off."),
  endsOn: realDay("Choose the last day off."),
  reason: z
    .string("Write the reason as text.")
    .trim()
    .max(
      REASON_MAX_LENGTH,
      `Keep the reason under ${REASON_MAX_LENGTH} letters.`,
    ),
};

function checkDays(today: string) {
  return (
    days: { startsOn: string; endsOn: string },
    context: z.RefinementCtx,
  ) => {
    const problem = timeOffProblem(days, today);
    if (!problem) return;
    context.addIssue({
      code: "custom",
      path: ["endsOn"],
      message: timeOffMessages[problem],
    });
  };
}

/** The time off form. `today` is the calendar day in the store. */
export const timeOffFormSchema = (today: string) =>
  z.object(timeOffFields, "Choose the days off.").superRefine(checkDays(today));

/** The browser makes up the id, for the same reasons as a shift's. */
export const addTimeOffSchema = (today: string) =>
  z
    .object({ ...timeOffFields, timeOffId, employeeId }, "Choose the days off.")
    .superRefine(checkDays(today));

export const removeTimeOffSchema = z.object(
  { timeOffId },
  "Choose the time off.",
);

export type EmployeeFormInput = z.input<typeof employeeFormSchema>;
export type SaveEmployeeInput = z.input<typeof saveEmployeeSchema>;
export type SetEmployeeActiveInput = z.input<typeof setEmployeeActiveSchema>;
export type TimeOffFormInput = z.input<ReturnType<typeof timeOffFormSchema>>;
export type AddTimeOffInput = z.input<ReturnType<typeof addTimeOffSchema>>;
export type RemoveTimeOffInput = z.input<typeof removeTimeOffSchema>;

/**
 * What each of the team actions answers. `id` is the person or the time off
 * it was about. It never holds pay.
 */
export type TeamActionResult =
  { ok: true; id: string } | { ok: false; error: string };
