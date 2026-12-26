/**
 * The sentences about one shift. A block on the page is tiny ("12 – 4 PM",
 * "4 h", a dashed edge), so somebody who cannot see it gets the same facts in
 * words from here.
 */
import type {
  StoreScheduleSettings,
  TeamMember,
} from "@/lib/domain/schedule-types";
import type { ScheduleIssue, ShiftView } from "@/lib/domain/schedule-view";
import type { ShiftCheckResult } from "@/lib/domain/shift-checks";
import {
  firstName,
  shiftErrorMessage,
  shiftWarningMessage,
} from "@/lib/domain/shift-messages";
import {
  formatDayLong,
  formatHours,
  formatTimeRangeWords,
} from "@/lib/time/format";

/** Who, when, how long, and where the shift stands with the team. */
export function describeShift(
  { shift, paidMinutes }: ShiftView,
  person: TeamMember | null,
  day: string,
  timeZone: string,
): string {
  return [
    person ? person.fullName : "Open shift, nobody assigned",
    formatDayLong(day),
    formatTimeRangeWords(shift.startsAt, shift.endsAt, timeZone),
    `${formatHours(paidMinutes)} paid hours`,
    shift.status === "draft" ? "draft" : "posted",
    ...(shift.source === "jambo" ? ["suggested by Jambo"] : []),
  ].join(", ");
}

export type ShiftProblems = { errors: string[]; warnings: string[] };

/** What is wrong with the shift, as sentences and never as codes. */
export function shiftProblems(
  { errors, warnings }: ShiftCheckResult,
  person: TeamMember | null,
  settings: Pick<StoreScheduleSettings, "overtimeWeeklyHours" | "minRestHours">,
): ShiftProblems {
  const context = {
    name: person && firstName(person.fullName),
    maxWeeklyHours: person?.maxWeeklyHours,
    overtimeWeeklyHours: settings.overtimeWeeklyHours,
    minRestHours: settings.minRestHours,
  };
  return {
    errors: errors.map((code) => shiftErrorMessage(code, context)),
    warnings: warnings.map((code) => shiftWarningMessage(code, context)),
  };
}

/** One line of the warnings list, in the same words as on the shift itself. */
export function issueSentence(
  issue: ScheduleIssue,
  person: TeamMember | null,
  settings: Pick<StoreScheduleSettings, "overtimeWeeklyHours" | "minRestHours">,
): string {
  const { errors, warnings } = shiftProblems(
    issue.severity === "error"
      ? { errors: [issue.code], warnings: [] }
      : { errors: [], warnings: [issue.code] },
    person,
    settings,
  );
  return [...errors, ...warnings].join(" ");
}
