import { expect, type Locator, type Page } from "@playwright/test";
import {
  addDays,
  daysBetween,
  startOfWeek,
} from "../../src/lib/time/calendar-day";
import { formatDayLong, formatWeekRangeLong } from "../../src/lib/time/format";
import { WEEK_STARTS_ON } from "./weeks";

/**
 * Finding things on the Schedule page the way a person does: by the words on
 * them. The page holds the grid, the phone view and the printed week at once
 * and hides two of them, so look inside `grid` or by role, which skips what is
 * hidden.
 */

/** Where a shift is: whose it is (`null` is nobody's yet), and which day. */
export type Place = { who: string | null; day: string };
/** `time` is said in full, as in "10 AM to 6 PM". */
export type Shift = Place & { time: string };

/**
 * Opens a week to look at. `weekStart` must be the first day of a week. This is
 * all that staff can do. For an owner's page, use `openWeek`.
 */
export async function visitWeek(page: Page, weekStart: string) {
  const address = `/schedule?week=${weekStart}`;
  await page.goto(address);
  await expect(page.getByRole("navigation", { name: "Week" })).toContainText(
    formatWeekRangeLong(weekStart),
  );
  // Any other day would have been sent on to its week's first day.
  await expect(page).toHaveURL(address);
}

/** Opens a week as an owner, ready for the mouse and the keyboard. */
export async function openWeek(page: Page, weekStart: string) {
  await visitWeek(page, weekStart);
  await untilLive(page);
}

/** Loads the page again, so that it shows what is in the database. */
export async function reloadWeek(page: Page) {
  await page.reload();
  await untilLive(page);
}

/**
 * Waits until React has started in the browser. The instructions for moving a
 * shift, which only screen readers get, are added at the very end of that.
 *
 * Do not click before this. In development React runs every clean-up once while
 * it starts, and one of those closes the shift dialog. A click in the same
 * instant opened the dialog, and then it closed by itself.
 */
async function untilLive(page: Page) {
  await expect(
    page.getByText(/^Press Enter to edit this shift\./),
  ).toBeAttached();
}

// ---------------------------------------------------------------------------
// The grid
// ---------------------------------------------------------------------------

export const grid = (page: Page) =>
  page.getByRole("region", { name: "Week schedule" });

/** What a row is about: "Priya Shah", "Open shifts", "Forecast", "Day total". */
export const rowHeading = (page: Page, name: string) =>
  grid(page).getByRole("rowheader", { name });

/** The seven cells of a row, in the order of the days. */
export const rowCells = (page: Page, name: string) =>
  grid(page)
    .getByRole("row")
    .filter({ has: page.getByRole("rowheader", { name }) })
    .getByRole("cell");

/** The cell where a person's row meets a day's column. */
export function cellOf(page: Page, { who, day }: Place): Locator {
  // A test in schedule-seeded.spec.ts checks that the columns are in this order.
  const column = daysBetween(startOfWeek(day, WEEK_STARTS_ON), day);
  return rowCells(page, who ?? "Open shifts").nth(column);
}

/** Every shift an owner can press, in the grid or in the phone view. */
export const shiftButtons = (scope: Page | Locator) =>
  scope.getByRole("button", { name: /^Edit shift: / });

/** One shift. Its name says who, which day and what times. */
export const shiftButton = (page: Page, { who, day, time }: Shift) =>
  page.getByRole("button", {
    name: `Edit shift: ${who ?? "Open shift, nobody assigned"}, ${formatDayLong(day)}, ${time},`,
  });

/** The empty part of a cell, which adds a shift there. */
export const addTarget = (page: Page, { who, day }: Place) =>
  page.getByRole("button", {
    name: `${who ? `Add shift for ${who}` : "Add open shift"}, ${formatDayLong(day)}`,
  });

// ---------------------------------------------------------------------------
// The totals
// ---------------------------------------------------------------------------

export const summary = (page: Page) =>
  page.getByRole("region", { name: "Week summary" });

/** One card of the summary strip: "Hours", "Labor cost", "Warnings". */
export const summaryCard = (page: Page, label: string) =>
  summary(page)
    .locator('[data-slot="card"]')
    .filter({ has: page.getByRole("heading", { name: label, exact: true }) });

/** Checks the big number on a card. */
export async function expectSummary(page: Page, label: string, value: string) {
  await expect(
    summaryCard(page, label).getByText(value, { exact: true }),
  ).toBeVisible();
}

/** Checks a person's hours in the week, in their row: "7.5 of 40". */
export async function expectWeeklyHours(
  page: Page,
  who: string,
  hours: string,
) {
  await expect(
    rowHeading(page, who).getByText(`${hours} hours this week`, {
      exact: true,
    }),
  ).toBeAttached();
}

/** The chip in the Forecast row that says whether a day has enough people. */
export const coverageChip = (page: Page, day: string) =>
  cellOf(page, { who: "Forecast", day }).getByRole("button");

/** The hours behind that chip. */
export const coverageHours = (page: Page, day: string) =>
  page.getByRole("dialog", { name: formatDayLong(day) });

/**
 * Opens a day's hours the way the keyboard does: Tab, from the chip of the day
 * before. So not for the first day of a week.
 */
export async function openCoverageHours(page: Page, day: string) {
  await coverageChip(page, addDays(day, -1)).focus();
  await page.keyboard.press("Tab");
  await expect(coverageHours(page, day)).toBeVisible();
}

/** The chip next to the title: "Draft", "Posted" or what changed since. */
export const statusChip = (page: Page) =>
  page
    .getByRole("main")
    .getByText(/^(Draft|Posted|Posted · \d+ unposted changes?)$/)
    .filter({ visible: true });

// ---------------------------------------------------------------------------
// Adding and changing shifts
// ---------------------------------------------------------------------------

export const shiftDialog = (page: Page) =>
  page.getByRole("dialog", { name: /^(Add|Edit) shift$/ });

/** The dialog's fields, by the words in their lists. */
type ShiftFields = Partial<
  Record<"Employee" | "Day" | "Start" | "End" | "Break", string>
>;

export async function fillShift(page: Page, fields: ShiftFields) {
  for (const [label, option] of Object.entries(fields)) {
    await shiftDialog(page)
      .getByLabel(label, { exact: true })
      .selectOption({ label: option });
  }
}

export const saveButton = (page: Page) =>
  shiftDialog(page).getByRole("button", { name: "Save shift" });

/** Saves. The dialog only closes once the server has said yes. */
export async function saveShift(page: Page) {
  await saveButton(page).click();
  await expect(shiftDialog(page)).toBeHidden();
}

/** Opens the dialog for a new shift by clicking an empty cell. */
export async function openNewShift(page: Page, place: Place) {
  await addTarget(page, place).click();
  await expect(shiftDialog(page)).toBeVisible();
}

/**
 * Adds a shift with the mouse. Without `fields` it gets the usual times of a
 * weekday: 10 AM to 6 PM, with half an hour of break.
 */
export async function addShift(
  page: Page,
  { fields = {}, ...shift }: Shift & { fields?: ShiftFields },
) {
  await openNewShift(page, shift);
  await fillShift(page, fields);
  await saveShift(page);
  await expect(shiftButton(page, shift)).toBeVisible();
}

/** Opens a saved shift. */
export async function openShift(page: Page, shift: Shift) {
  await shiftButton(page, shift).click();
  await expect(shiftDialog(page)).toBeVisible();
}

/**
 * Does something the page shows before the server has answered, and waits for
 * the answer. After it, a reload shows what was really saved.
 */
export async function untilSaved(page: Page, act: () => Promise<void>) {
  const answer = page.waitForResponse(
    (response) =>
      response.request().method() === "POST" &&
      new URL(response.url()).pathname === "/schedule",
  );
  await act();
  await (await answer).finished();
}
