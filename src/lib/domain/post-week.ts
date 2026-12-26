/**
 * May this week be posted to the team now, and if not, why?
 *
 * The page asks this to switch its button off, and the Server Action asks it
 * again on fresh data. Because it is the same code, the two cannot disagree
 * about the rule.
 */
import { weekStatus } from "./schedule-status.ts";
import type { PlannedShift, WeekPosting } from "./schedule-types.ts";
import { checkAllShifts } from "./shift-checks.ts";
import type { ShiftCheckRows } from "./shift-edit.ts";
import { shiftsInWeek } from "./shifts.ts";

/** A week with everything the checks need: the page's data has all of it. */
export type PostableWeek = Omit<ShiftCheckRows, "shifts"> & {
  weekStart: string;
  /** The week's shifts, and those of the day before and the day after. */
  shifts: readonly PlannedShift[];
  /** `null` if the week was never posted. */
  posting: WeekPosting | null;
};

export type PostBlock =
  /** Never posted, and there is nothing to post. */
  | { kind: "empty" }
  /** Posted, and the same since. */
  | { kind: "unchanged" }
  /** Shifts with an error, such as one on a day its person has off. */
  | { kind: "needs_fixing"; shiftCount: number };

/**
 * `null` when the week can be posted. Warnings never stop it.
 *
 * A broken shift comes first, because that is something the owner can act on.
 */
export function whyNotPost(week: PostableWeek): PostBlock | null {
  const weekShifts = shiftsInWeek(week.shifts, week.weekStart, week.settings);
  const checks = checkAllShifts(week);
  const broken = weekShifts.filter(({ id }) => checks[id].errors.length > 0);
  if (broken.length > 0) {
    return { kind: "needs_fixing", shiftCount: broken.length };
  }

  const status = weekStatus(weekShifts, week.posting);
  if (status.kind === "posted") return { kind: "unchanged" };
  if (status.kind === "draft" && weekShifts.length === 0) {
    return { kind: "empty" };
  }
  return null;
}

/** The sentence for the owner. */
export function postBlockMessage(block: PostBlock): string {
  switch (block.kind) {
    case "empty":
      return "This week has no shifts yet. Add or copy some before you post it.";
    case "unchanged":
      return "Nothing has changed since this week was posted.";
    case "needs_fixing":
      return block.shiftCount === 1
        ? "1 shift needs fixing before this week can be posted. Open Warnings to find it."
        : `${block.shiftCount} shifts need fixing before this week can be posted. Open Warnings to find them.`;
  }
}
