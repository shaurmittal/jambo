/**
 * Has the team been given this week, and has it changed since?
 *
 * A posted shift that is edited goes back to being a draft, so counting drafts
 * finds added and edited shifts. A deleted shift leaves nothing to count, so
 * the database keeps that number with the posting.
 */
import type { PlannedShift, WeekPosting } from "./schedule-types.ts";

/** The only part of a shift that matters here. */
type ShiftStanding = Pick<PlannedShift, "status">;

export type WeekStatus =
  /** Never posted. */
  | { kind: "draft" }
  /** Posted, and the same since. */
  | { kind: "posted" }
  | { kind: "posted_with_changes"; unpostedChanges: number };

/**
 * How many changes the team has not been given. Pass only the shifts that
 * start in the week. An edited shift counts once, however often it was edited.
 */
export function unpostedChangeCount(
  weekShifts: readonly ShiftStanding[],
  posting: WeekPosting | null,
): number {
  const drafts = weekShifts.filter(({ status }) => status === "draft").length;
  return drafts + (posting?.removedSincePublished ?? 0);
}

/** Pass only the shifts that start in the week. */
export function weekStatus(
  weekShifts: readonly ShiftStanding[],
  posting: WeekPosting | null,
): WeekStatus {
  if (posting === null) return { kind: "draft" };
  const unpostedChanges = unpostedChangeCount(weekShifts, posting);
  return unpostedChanges === 0
    ? { kind: "posted" }
    : { kind: "posted_with_changes", unpostedChanges };
}

/** The words on the chip at the top of the Schedule page. */
export function weekStatusLabel(status: WeekStatus): string {
  switch (status.kind) {
    case "draft":
      return "Draft";
    case "posted":
      return "Posted";
    case "posted_with_changes": {
      const { unpostedChanges } = status;
      const noun = unpostedChanges === 1 ? "change" : "changes";
      return `Posted · ${unpostedChanges} unposted ${noun}`;
    }
  }
}
