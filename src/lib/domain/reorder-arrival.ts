import { addDays, daysBetween } from "../time/calendar-day.ts";

/**
 * The day a reorder would arrive if the owner approved it today.
 *
 * A suggestion is saved with one date, counted from the day it was made. While
 * it waits for a decision the supplier's clock has not started, so that date
 * moves along: what stays the same is the number of days in between.
 */
export function arrivalIfApproved(
  { arrivesOn, madeOn }: { arrivesOn: string; madeOn: string },
  today: string,
): string {
  const waited = daysBetween(madeOn, today);
  return waited > 0 ? addDays(arrivesOn, waited) : arrivesOn;
}
