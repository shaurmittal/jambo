/**
 * The week as it will be once a change is saved.
 *
 * The page shows a change at once, before the server has answered. This makes
 * the same change to the week's data that the server is about to make, so every
 * total, chip and warning follows from it.
 */
import type { PlannedShift } from "./schedule-types.ts";
import type { WeekViewInput } from "./schedule-view.ts";

export type ShiftChange =
  /** An added shift, or the new version of one that is already there. */
  { kind: "save"; shift: PlannedShift } | { kind: "delete"; shiftId: string };

/**
 * Making the same change twice gives the same week as making it once. That
 * matters because the server's answer can arrive while the change is still
 * being shown on top of the old data.
 */
export function withShiftChange(
  week: WeekViewInput,
  change: ShiftChange,
): WeekViewInput {
  const { shifts } = week;
  if (change.kind === "save") {
    const { shift } = change;
    const isNew = !shifts.some(({ id }) => id === shift.id);
    return {
      ...week,
      shifts: isNew
        ? [...shifts, shift]
        : shifts.map((other) => (other.id === shift.id ? shift : other)),
    };
  }

  const removed = shifts.find(({ id }) => id === change.shiftId);
  if (!removed) return week;
  return {
    ...week,
    shifts: shifts.filter((shift) => shift !== removed),
    posting: withRemoval(week.posting, removed),
  };
}

/**
 * Counts a deleted shift the way the database's trigger does: only when the
 * team was given it, and only in a week that was posted.
 */
function withRemoval(
  posting: WeekViewInput["posting"],
  removed: PlannedShift,
): WeekViewInput["posting"] {
  if (posting === null || removed.publishedAt === null) return posting;
  return {
    ...posting,
    removedSincePublished: posting.removedSincePublished + 1,
  };
}
