/**
 * Between what the team sheet shows about when a person can work and the
 * windows the database holds.
 *
 * The form has one choice for each weekday: unavailable, all day, or hours.
 * The database has rows: none for a day the person cannot work, one from 00:00
 * to 24:00 for all day, and it allows several for one day (a morning and an
 * evening). The form keeps every one of those, so saving a person never drops
 * a window the owner did not take away.
 */
import type { AvailabilityWindow, OpeningHours } from "./schedule-types.ts";
import { isQuarterHour } from "./shift-form.ts";

/** Times are "HH:MM" on the store's clock. The end can be "24:00". */
export type TimeWindow = { from: string; to: string };

export const availabilityKinds = ["off", "all_day", "hours"] as const;
export type AvailabilityKind = (typeof availabilityKinds)[number];

export type DayAvailability = {
  kind: AvailabilityKind;
  /**
   * Only counts for "hours". It is always filled, so that switching a day to
   * "hours" has something to start from, and switching it off and on again
   * brings back what was there.
   */
  windows: TimeWindow[];
};

/** Seven, by weekday number: 0 is Sunday, 6 is Saturday. */
export type AvailabilityForm = DayAvailability[];

/** One entry of `new_availability`, as `save_employee` reads it. */
export type AvailabilityRow = TimeWindow & { weekday: number };

const WEEKDAYS = [0, 1, 2, 3, 4, 5, 6];
const WHOLE_DAY: TimeWindow = { from: "00:00", to: "24:00" };

/** What the form shows for one person's saved windows. */
export function availabilityForm(
  windows: readonly AvailabilityWindow[],
  openingHours: readonly OpeningHours[],
): AvailabilityForm {
  return WEEKDAYS.map((weekday) => {
    const saved = windows
      .filter((window) => window.weekday === weekday)
      .map(({ from, to }) => ({ from: hhmm(from), to: hhmm(to) }))
      .toSorted((a, b) => (a.from < b.from ? -1 : 1));
    if (saved.length > 0 && !isWholeDay(saved)) {
      return { kind: "hours", windows: saved };
    }
    return {
      kind: saved.length === 0 ? "off" : "all_day",
      windows: [usualWindow(weekday, openingHours)],
    };
  });
}

/** What the form starts with for a new person: they can always work. */
export function openAvailability(
  openingHours: readonly OpeningHours[],
): AvailabilityForm {
  return WEEKDAYS.map((weekday) => ({
    kind: "all_day",
    windows: [usualWindow(weekday, openingHours)],
  }));
}

/** The rows to save for what the form shows. */
export function availabilityRows(
  form: readonly DayAvailability[],
): AvailabilityRow[] {
  return form.flatMap(({ kind, windows }, weekday) => {
    if (kind === "off") return [];
    const chosen = kind === "all_day" ? [WHOLE_DAY] : windows;
    return chosen.map(({ from, to }) => ({ weekday, from, to }));
  });
}

/** The hours a day starts from: the store's own, or 9 to 5. */
export function usualWindow(
  weekday: number,
  openingHours: readonly OpeningHours[],
): TimeWindow {
  const hours = openingHours.find((day) => day.weekday === weekday);
  if (hours && !hours.isClosed && hours.opensAt && hours.closesAt) {
    const from = hhmm(hours.opensAt);
    const to = hhmm(hours.closesAt);
    if (isWindowStart(from) && isWindowEnd(to)) return { from, to };
  }
  return { from: "09:00", to: "17:00" };
}

/** A quarter hour from "00:00" to "23:45". */
export function isWindowStart(time: string): boolean {
  return isQuarterHour(time);
}

/**
 * A quarter hour from "00:15" to "24:00", which is midnight at the end of the
 * day. A window cannot end at "00:00": that is before it starts.
 */
export function isWindowEnd(time: string): boolean {
  return time === WHOLE_DAY.to || (isQuarterHour(time) && time !== "00:00");
}

function isWholeDay(windows: readonly TimeWindow[]): boolean {
  const [{ from, to }] = windows;
  return windows.length === 1 && from === WHOLE_DAY.from && to === WHOLE_DAY.to;
}

/** The database writes "16:00:00" and the form uses "16:00". */
function hhmm(time: string): string {
  return time.slice(0, 5);
}
