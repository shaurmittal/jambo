import { demoWeeks } from "../../src/lib/demo/schedule";
import { addDays, todayInTimeZone } from "../../src/lib/time/calendar-day";

/**
 * Which weeks the Schedule tests use.
 *
 * The seed runs once and the tests run side by side, so they stay out of each
 * other's way by never sharing a week they write to:
 *
 * - `seededWeeks.last` and `.this` are only looked at. Only today.spec.ts adds
 *   a shift to `.this`, and it runs after all the others.
 * - `seededWeeks.empty` belongs to the test of "Copy last week".
 * - Every other test that writes has a week of its own: `ownWeek("…")`.
 *
 * People are not tied to a week: a new one gets a row in every week of their
 * store. So the one test that adds a person does it in Lakeshore, and Northside,
 * where all the other writing happens, always has its six people.
 */

// How `scripts/seed/tenancy.ts` sets up both stores. If this were wrong, the
// page would send the tests on to another address and `openWeek` would fail.
const NORTHSIDE_ZONE = "America/New_York";
export const WEEK_STARTS_ON = 1; // Monday

/**
 * The moment the seed ran, which decides what "this week" is. Global setup
 * writes it down, so a run that goes past midnight does not change its mind.
 */
const seededAt = new Date(process.env.E2E_SEEDED_AT ?? Date.now());

const demo = demoWeeks(
  todayInTimeZone(NORTHSIDE_ZONE, seededAt),
  WEEK_STARTS_ON,
);

/** The first days of Northside's seeded weeks. */
export const seededWeeks = {
  last: demo.lastWeekStart,
  this: demo.thisWeekStart,
  empty: demo.emptyWeekStart,
};

/** The first day of the week Lakeshore has shifts in, in its own time zone. */
export const lakeshoreWeek = demoWeeks(
  todayInTimeZone("America/Chicago", seededAt),
  WEEK_STARTS_ON,
).thisWeekStart;

/** One name for each test that writes. Add yours at the end. */
const writers = [
  "add and edit",
  "add by keyboard",
  "move to fields",
  "drag",
  "keyboard move",
  "delete a draft",
  "delete a posted shift",
  "overlap in the dialog",
  "overlap by dragging",
  "warning",
  "post",
  "phone",
  "team",
] as const;

/**
 * Far past the seeded weeks, and past the weeks that the database tests use,
 * which leave posted weeks behind (`unusedWeek` in schedule-actions.test.ts).
 */
const FIRST_WEEK = 60;

/**
 * The first day of a week that only this test uses. There is always a free week
 * in between, because the page also looks at the day before and the day after.
 */
export function ownWeek(writer: (typeof writers)[number]): string {
  const weeksAhead = FIRST_WEEK + 2 * writers.indexOf(writer);
  return addDays(seededWeeks.this, 7 * weeksAhead);
}
