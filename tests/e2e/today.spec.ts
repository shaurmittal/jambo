import { existsSync } from "node:fs";
import { expect, type Page, test } from "@playwright/test";
import { demoStores } from "../../src/lib/demo/accounts";
import { addDays } from "../../src/lib/time/calendar-day";
import { signIn } from "../db/clients";
import { LAKESHORE_STAFF_SESSION } from "./helpers";
import { shiftButton, visitWeek } from "./schedule-page";
import { seededWeeks } from "./weeks";

/**
 * The Today page, with the three suggestions the seed makes.
 *
 * Approving the shift writes to the seeded week, which the Schedule tests only
 * look at. So this file is a project of its own in playwright.config.ts, and it
 * runs when they are done. Each test that decides something undoes it at the
 * end, so the next one finds all three cards again.
 */

// Only for reading the decision log as the demo owner, with the key a browser
// has. What the app itself needs, `next dev` reads by itself.
if (existsSync(".env.local")) process.loadEnvFile(".env.local");

test.use({ viewport: { width: 1440, height: 1200 } });

const REORDER = "Reorder Nike Air Max 90";
const MARKDOWN = "Mark down Fall Boots 25%";
const SHIFT = "Add Sam on Saturday, 12 to 4 PM";
const NOTHING_SENT =
  "Approved. Nothing was sent, because no supplier is connected. Copy the order on Purchasing and send it yourself.";
const PRICE_NOT_CHANGED =
  "Approved. No price was changed, because no POS is connected. Change it at your register.";

// ---------------------------------------------------------------------------
// Finding things
// ---------------------------------------------------------------------------

const button = (page: Page, name: string) =>
  page.getByRole("button", { name, exact: true });

/** One of the four cards, by the small heading at its top. */
const kpi = (page: Page, label: string) =>
  page
    .getByRole("region", { name: "Key numbers" })
    .locator('[data-slot="card"]')
    .filter({ has: page.getByRole("heading", { name: label, exact: true }) });

const pendingLine = (page: Page, count: number) =>
  page.getByText(
    count === 1
      ? /· 1 decision needs your approval\.$/
      : new RegExp(`· ${count} decisions need your approval\\.$`),
  );

/** Opens Today and waits until its buttons work. */
async function openToday(page: Page) {
  await page.goto("/today");
  const reasons = button(page, `See all reasons: ${REORDER}`);
  const fewer = button(page, `Show fewer reasons: ${REORDER}`);
  // A button does nothing until React has started in the browser. This one
  // only opens a list, so it is safe to press again.
  await expect(async () => {
    if (await reasons.isVisible()) await reasons.click();
    await expect(fewer).toBeVisible({ timeout: 1000 });
  }).toPass();
  await fewer.click();
}

async function undo(page: Page, title: string) {
  await button(page, `Undo: ${title}`).click();
  await expect(button(page, `Approve: ${title}`)).toBeVisible();
}

// ---------------------------------------------------------------------------
// What was written down
// ---------------------------------------------------------------------------

/** The newest lines about a suggestion, read as the store's owner. */
async function lastWritten(title: string) {
  const { db } = await signIn("northsideOwner");
  const found = await db
    .from("recommendations")
    .select("id, status")
    .eq("store_id", demoStores.northside.storeId)
    .eq("title", title)
    .order("created_at", { ascending: false })
    .limit(1)
    .single();
  if (found.error) throw found.error;
  const [decision, action] = await Promise.all([
    db
      .from("recommendation_decisions")
      .select("decision, original_payload, final_payload, skip_reason")
      .eq("recommendation_id", found.data.id)
      .order("decided_at", { ascending: false })
      .limit(1)
      .single(),
    db
      .from("actions")
      .select("kind, status, executed_at")
      .eq("recommendation_id", found.data.id)
      .order("created_at", { ascending: false })
      .limit(1)
      .maybeSingle(),
  ]);
  if (decision.error) throw decision.error;
  if (action.error) throw action.error;
  return {
    status: found.data.status,
    decision: decision.data,
    action: action.data,
  };
}

// ---------------------------------------------------------------------------
// Looking
// ---------------------------------------------------------------------------

test("the four numbers are the seeded ones, and the period changes the first three", async ({
  page,
}) => {
  await openToday(page);
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(
    /^Good (morning|afternoon|evening), Maya\.$/,
  );
  await expect(pendingLine(page, 3)).toBeVisible();

  const number = (label: string, value: string) =>
    kpi(page, label).getByText(value, { exact: true });
  await expect(number("Sales yesterday", "$4,820")).toBeVisible();
  await expect(number("Gross margin", "46%")).toBeVisible();
  await expect(number("Missed demand", "$1,240")).toBeVisible();
  await expect(number("Cash after bills due", "$18.4k")).toBeVisible();

  for (const [period, label] of [
    ["Week", "Sales, last 7 days"],
    ["Month", "Sales, last 30 days"],
  ]) {
    await page.getByRole("radio", { name: period, exact: true }).click();
    await expect(page).toHaveURL(`/today?period=${period.toLowerCase()}`);
    await expect(kpi(page, label)).toContainText(/\$\d/);
    await expect(number(label, "$4,820")).toHaveCount(0);
    await expect(kpi(page, "Gross margin")).toContainText(/\d%/);
    await expect(number("Gross margin", "46%")).toHaveCount(0);
    await expect(kpi(page, "Missed demand")).toContainText(/\$\d/);
    await expect(number("Missed demand", "$1,240")).toHaveCount(0);
    // Cash is about the next 14 days, whatever the period.
    await expect(number("Cash after bills due", "$18.4k")).toBeVisible();
  }

  await page.getByRole("radio", { name: "Today", exact: true }).click();
  await expect(number("Sales yesterday", "$4,820")).toBeVisible();
});

test.describe("on a phone", () => {
  test.use({ viewport: { width: 390, height: 844 } });

  test("nothing is wider than the screen", async ({ page }) => {
    await openToday(page);
    await button(page, `See all reasons: ${SHIFT}`).click();
    const overflow = await page.evaluate(
      () =>
        document.documentElement.scrollWidth -
        document.documentElement.clientWidth,
    );
    expect(overflow).toBeLessThanOrEqual(0);

    // One column: every card starts at the same place on the left.
    const lefts = await Promise.all(
      [REORDER, MARKDOWN, SHIFT].map(async (title) => {
        const box = await button(page, `Approve: ${title}`).boundingBox();
        return box?.x;
      }),
    );
    expect(new Set(lefts).size).toBe(1);
  });
});

test.describe("signed in as a staff member", () => {
  test.use({ storageState: LAKESHORE_STAFF_SESSION });

  test("there are no numbers and no suggestions, and the page says why", async ({
    page,
  }) => {
    await page.goto("/today");
    await expect(page.getByRole("heading", { level: 1 })).toHaveText(
      /^Good (morning|afternoon|evening), Theo\.$/,
    );
    await expect(page.getByRole("main")).toContainText(/owner/i);
    await expect(page.getByRole("main")).not.toContainText("$");
    await expect(page.getByRole("button", { name: /^Approve/ })).toHaveCount(0);
  });
});

// ---------------------------------------------------------------------------
// Deciding
// ---------------------------------------------------------------------------

test("approving the shift puts a draft on the schedule, and Undo takes it off", async ({
  page,
  context,
}) => {
  await openToday(page);
  await button(page, `Approve: ${SHIFT}`).click();
  await expect(button(page, `Undo: ${SHIFT}`)).toBeVisible();
  await expect(
    page.getByRole("link", { name: "View schedule" }),
  ).toHaveAttribute("href", `/schedule?week=${seededWeeks.this}`);
  await expect(pendingLine(page, 2)).toBeVisible();

  // In a second tab, because the row with Undo is gone once the page is left.
  const schedule = await context.newPage();
  await schedule.setViewportSize({ width: 1440, height: 1200 });
  const shift = shiftButton(schedule, {
    who: "Sam Carter",
    day: addDays(seededWeeks.this, 5),
    time: "12 to 4 PM",
  });
  await visitWeek(schedule, seededWeeks.this);
  await expect(shift).toBeVisible();
  await expect(shift).toHaveAccessibleName(/, draft, suggested by Jambo$/);

  await undo(page, SHIFT);
  await expect(pendingLine(page, 3)).toBeVisible();
  await visitWeek(schedule, seededWeeks.this);
  // Something of the week is there, so a missing shift is not just a late one.
  await expect(
    shiftButton(schedule, {
      who: "Priya Shah",
      day: addDays(seededWeeks.this, 5),
      time: "10 AM to 6 PM",
    }),
  ).toBeVisible();
  await expect(shift).toHaveCount(0);
});

test("approving the order says nothing was sent, and that is what is written down", async ({
  page,
}) => {
  await openToday(page);
  // With the keyboard, which then stays at the same place on the page.
  await button(page, `Approve: ${REORDER}`).focus();
  await page.keyboard.press("Enter");
  await expect(page.getByText(NOTHING_SENT, { exact: true })).toBeVisible();
  await expect(
    page.getByRole("listitem").filter({ hasText: NOTHING_SENT }),
  ).toBeFocused();

  const { status, decision, action } = await lastWritten(REORDER);
  expect(status).toBe("approved");
  expect(decision.decision).toBe("approved");
  expect(decision.final_payload).toEqual(decision.original_payload);
  expect(action).toEqual({
    kind: "reorder",
    status: "needs_connection",
    executed_at: null,
  });
  await undo(page, REORDER);
});

test("editing the markdown to 15% keeps both versions in the log", async ({
  page,
}) => {
  await openToday(page);
  await button(page, `Edit: ${MARKDOWN}`).click();
  const dialog = page.getByRole("dialog");
  await dialog.getByLabel("Percent off").selectOption("15");
  await expect(dialog.getByText("$102", { exact: true })).toBeVisible();
  await dialog.getByRole("button", { name: "Approve with changes" }).click();
  await expect(
    page.getByText(`${PRICE_NOT_CHANGED} You changed it to 15% off.`),
  ).toBeVisible();

  const { decision, action } = await lastWritten(MARKDOWN);
  expect(decision.decision).toBe("edited");
  expect(decision.original_payload).toMatchObject({ percentOff: 25 });
  expect(decision.final_payload).toMatchObject({ percentOff: 15 });
  expect(action?.status).toBe("needs_connection");
  await undo(page, MARKDOWN);
});

test("skipping with a reason writes it down, and one fewer is waiting", async ({
  page,
}) => {
  await openToday(page);
  await expect(pendingLine(page, 3)).toBeVisible();
  await button(page, `Skip: ${MARKDOWN}`).click();
  const popover = page.getByRole("dialog");
  await popover
    .getByRole("button", { name: "I disagree with the numbers" })
    .click();
  await popover.getByRole("button", { name: "Skip", exact: true }).click();
  await expect(page.getByText("Skipped.", { exact: true })).toBeVisible();
  await expect(pendingLine(page, 2)).toBeVisible();

  const { status, decision } = await lastWritten(MARKDOWN);
  expect(status).toBe("skipped");
  expect(decision).toMatchObject({
    decision: "skipped",
    final_payload: null,
    skip_reason: "disagree_with_numbers",
  });
  await undo(page, MARKDOWN);
});
