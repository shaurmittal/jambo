/** Words that the summary strip and the posting dialog share. */

/** What the labor cost does not count, or `null` when it counts everything. */
export function unpricedNote(shiftCount: number | null): string | null {
  if (!shiftCount) return null;
  return shiftCount === 1
    ? "Leaves out 1 shift with no pay rate"
    : `Leaves out ${shiftCount} shifts with no pay rate`;
}

export function shiftCountText(shiftCount: number): string {
  return shiftCount === 1 ? "1 shift" : `${shiftCount} shifts`;
}
