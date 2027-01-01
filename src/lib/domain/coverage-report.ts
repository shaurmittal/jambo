/**
 * What the owner reads after pressing Check coverage.
 */

/** What the check found for one week. */
export type CoverageCheck = {
  /** Suggestions that were not there before. */
  added: number;
  /** All suggestions now waiting for the owner, the new ones included. */
  waiting: number;
  /** Whether a gap of two hours or more is still to come this week. */
  hasGaps: boolean;
  /** Without a forecast Jambo only knows the store's minimum. */
  hasForecast: boolean;
  /** "4 PM", when the store is short of people right now. */
  shortUntil: string | null;
};

const shifts = (count: number, isMore: boolean) =>
  `${count} ${isMore ? "more " : ""}${count === 1 ? "shift" : "shifts"}`;

export function coverageReport(check: CoverageCheck): string {
  const { shortUntil } = check;
  if (shortUntil === null) return stillToCome(check);
  // Saying "nothing is short" during a shortage would be untrue.
  return check.added === 0 && check.waiting === 0 && !check.hasGaps
    ? `You're short of staff right now, until ${shortUntil}. Jambo only suggests shifts that haven't started, so add one yourself if you can.`
    : `${stillToCome(check)} You're also short of staff right now, until ${shortUntil}.`;
}

function stillToCome({
  added,
  waiting,
  hasGaps,
  hasForecast,
}: CoverageCheck): string {
  if (added > 0) {
    return `Jambo suggests ${shifts(added, added < waiting)}. Nothing happens until you approve.`;
  }
  if (waiting > 0) {
    const one = "Jambo's suggestion for this week is";
    const many = "Jambo's suggestions for this week are";
    return `Nothing new. ${waiting === 1 ? one : many} still waiting for you.`;
  }
  if (hasGaps) {
    return "Nothing new. The week still has a gap, but you already decided on it or there is an open shift for it.";
  }
  return hasForecast
    ? "No shift to add. Nothing still to come this week is short for 2 hours or more."
    : "No shift to add. There is no forecast for this week yet, so Jambo only checked the fewest people you want on the floor.";
}
