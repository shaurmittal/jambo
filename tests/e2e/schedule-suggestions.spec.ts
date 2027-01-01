import { expect, type Page, test } from "@playwright/test";
import { addDays } from "../../src/lib/time/calendar-day";
import {
  coverageChip,
  openWeek,
  shiftButton,
  statusChip,
} from "./schedule-page";
import { seededWeeks } from "./weeks";

/**
 * Jambo's suggestions on the Schedule page: the strip above the grid and the
 * Check coverage button.
 *
 * Approving writes to the seeded week, as in today.spec.ts. So this file is a
 * project of its own in playwright.config.ts, after that one, and it undoes
 * what it approved.
 */

test.use({ viewport: { width: 1440, height: 1200 } });

const SHIFT = "Add Sam on Saturday, 12 to 4 PM";
const saturday = addDays(seededWeeks.this, 5);
const samsShift = {
  who: "Sam Carter",
  day: saturday,
  time: "12 to 4 PM",
} as const;

const strip = (page: Page) =>
  page.getByRole("region", { name: "Jambo suggests" });

const stripButton = (page: Page, name: string) =>
  strip(page).getByRole("button", { name, exact: true });

test("Check coverage finds the short Saturday and suggests only Sam", async ({
  page,
}) => {
  await openWeek(page, seededWeeks.this);
  await expect(coverageChip(page, saturday)).toContainText("Short 12–4");

  await page
    .getByRole("button", { name: "Check coverage", exact: true })
    .click();
  // The seed ran the same rule already, so this must not add it twice.
  await expect(
    page.getByText(
      "Nothing new. Jambo's suggestion for this week is still waiting for you.",
    ),
  ).toBeVisible();
  await expect(
    strip(page).getByRole("button", { name: /^Approve: / }),
  ).toHaveCount(1);
  await expect(stripButton(page, `Approve: ${SHIFT}`)).toBeVisible();
  // Never without a reason against.
  await expect(strip(page)).toContainText("Watch out:");
});

test("approving in the strip covers Saturday, and Undo opens the gap again", async ({
  page,
}) => {
  await openWeek(page, seededWeeks.this);
  await expect(statusChip(page)).toHaveText("Posted");

  await stripButton(page, `Approve: ${SHIFT}`).click();
  await expect(shiftButton(page, samsShift)).toBeVisible();
  await expect(shiftButton(page, samsShift)).toHaveAccessibleName(
    /, draft, suggested by Jambo$/,
  );
  await expect(statusChip(page)).toHaveText("Posted · 1 unposted change");
  await expect(coverageChip(page, saturday)).toContainText("Covered");

  await stripButton(page, `Undo: ${SHIFT}`).click();
  await expect(stripButton(page, `Approve: ${SHIFT}`)).toBeVisible();
  await expect(shiftButton(page, samsShift)).toHaveCount(0);
  await expect(statusChip(page)).toHaveText("Posted");
  await expect(coverageChip(page, saturday)).toContainText("Short 12–4");
});

test("an hour less is approved with changes, and that is the shift that is added", async ({
  page,
}) => {
  await openWeek(page, seededWeeks.this);
  await stripButton(page, `Edit: ${SHIFT}`).click();
  const dialog = page.getByRole("dialog");
  await dialog
    .getByLabel("End", { exact: true })
    .selectOption({ label: "3 PM" });
  await dialog.getByRole("button", { name: "Approve with changes" }).click();
  await expect(dialog).toBeHidden();

  await expect(
    shiftButton(page, { ...samsShift, time: "12 to 3 PM" }),
  ).toBeVisible();
  await expect(shiftButton(page, samsShift)).toHaveCount(0);

  await stripButton(page, `Undo: ${SHIFT}`).click();
  await expect(stripButton(page, `Approve: ${SHIFT}`)).toBeVisible();
  await expect(statusChip(page)).toHaveText("Posted");
});
