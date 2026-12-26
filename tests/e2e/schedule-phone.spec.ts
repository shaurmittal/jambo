import { expect, test, type Page } from "@playwright/test";
import { weekDays } from "../../src/lib/time/calendar-day";
import { formatDayLong } from "../../src/lib/time/format";
import {
  fillShift,
  grid,
  openWeek,
  saveShift,
  shiftButton,
  shiftButtons,
  shiftDialog,
} from "./schedule-page";
import { ownWeek, seededWeeks } from "./weeks";

test.use({ viewport: { width: 390, height: 844 } });

const dayPicker = (page: Page) => page.getByRole("group", { name: "Day" });

/** One of the seven days. Its name says the hours: "…, 19 hours". */
const dayButton = (page: Page, day: string, hours: string) =>
  dayPicker(page).getByRole("button", {
    name: `${formatDayLong(day)}, ${hours} hours`,
  });

const dayHeading = (page: Page, day: string) =>
  page.getByRole("heading", { level: 2, name: formatDayLong(day) });

async function chooseDay(page: Page, day: string, hours: string) {
  await dayButton(page, day, hours).click();
  await expect(dayHeading(page, day)).toBeVisible();
}

async function expectNoSidewaysScroll(page: Page) {
  const overflow = await page.evaluate(
    () =>
      document.documentElement.scrollWidth -
      document.documentElement.clientWidth,
  );
  expect(overflow).toBeLessThanOrEqual(0);
}

test("on a phone the schedule shows one day at a time", async ({ page }) => {
  const [monday, , , , , , sunday] = weekDays(seededWeeks.this);
  await openWeek(page, seededWeeks.this);
  await expect(grid(page)).toBeHidden();
  await expect(dayPicker(page).getByRole("button")).toHaveCount(7);

  await chooseDay(page, monday, "19");
  await expect(dayButton(page, monday, "19")).toHaveAttribute(
    "aria-pressed",
    "true",
  );
  await expect(shiftButtons(page)).toHaveCount(3);
  for (const [who, time] of [
    ["Priya Shah", "10 AM to 6 PM"],
    ["Marcus Bell", "12 to 8 PM"],
    ["Sam Carter", "4 to 8 PM"],
  ]) {
    await expect(shiftButton(page, { who, day: monday, time })).toBeVisible();
  }

  await chooseDay(page, sunday, "13");
  await expect(shiftButtons(page)).toHaveCount(2);
  await expect(
    shiftButton(page, {
      who: "Aisha Khan",
      day: sunday,
      time: "11 AM to 6 PM",
    }),
  ).toBeVisible();
  await expectNoSidewaysScroll(page);
});

test("on a phone Add shift adds one to the day that is open", async ({
  page,
}) => {
  const week = ownWeek("phone");
  const [, , wednesday] = weekDays(week);
  await openWeek(page, week);
  await chooseDay(page, wednesday, "0");
  await expect(page.getByText("Nobody is scheduled this day.")).toBeVisible();

  const dialog = shiftDialog(page);
  await page.getByRole("button", { name: "Add shift" }).click();
  await expect(dialog).toBeVisible();
  await expect(dialog.getByLabel("Day").locator("option:checked")).toHaveText(
    formatDayLong(wednesday),
  );
  await expect(dialog).toBeInViewport();
  await expectNoSidewaysScroll(page);
  await fillShift(page, { Employee: "Diego Ramirez" });
  await saveShift(page);

  await expect(
    shiftButton(page, {
      who: "Diego Ramirez",
      day: wednesday,
      time: "10 AM to 6 PM",
    }),
  ).toBeVisible();
  await expect(dayButton(page, wednesday, "7.5")).toBeVisible();
  await expectNoSidewaysScroll(page);
});
