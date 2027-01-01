import { expect, test } from "@playwright/test";
import { weekDays } from "../../src/lib/time/calendar-day";
import { formatDayLong } from "../../src/lib/time/format";
import {
  cellOf,
  coverageChip,
  coverageHours,
  expectSummary,
  expectWeeklyHours,
  grid,
  openCoverageHours,
  openWeek,
  rowCells,
  shiftButton,
  shiftButtons,
  summary,
  summaryCard,
} from "./schedule-page";
import { seededWeeks } from "./weeks";

// These tests only look. Nothing here may change the seeded week.

const days = weekDays(seededWeeks.this);
const [monday, , , , , saturday, sunday] = days;

test.describe("with the browser set to India", () => {
  test.use({ timezoneId: "Asia/Kolkata" });

  // The demo store in docs/04-phase-1.md, Monday to Sunday, in store time.
  const seededShifts = {
    "Priya Shah": [
      "10 AM – 6 PM",
      "10 AM – 6 PM",
      null,
      "10 AM – 6 PM",
      "10 AM – 6 PM",
      "10 AM – 6 PM",
      null,
    ],
    "Diego Ramirez": [
      null,
      "12 – 8 PM",
      "10 AM – 6 PM",
      null,
      "12 – 8 PM",
      "10 AM – 6 PM",
      null,
    ],
    "Marcus Bell": [
      "12 – 8 PM",
      null,
      "12 – 8 PM",
      "12 – 8 PM",
      null,
      "12 – 8 PM",
      null,
    ],
    "Sam Carter": [
      "4 – 8 PM",
      "4 – 8 PM",
      "4 – 8 PM",
      "4 – 8 PM",
      null,
      null,
      null,
    ],
    "Lena Novak": [
      null,
      null,
      "10 AM – 2 PM",
      "10 AM – 2 PM",
      "10 AM – 2 PM",
      null,
      "11 AM – 6 PM",
    ],
    "Aisha Khan": [
      null,
      null,
      null,
      null,
      "4 – 8 PM",
      "4 – 8 PM",
      "11 AM – 6 PM",
    ],
  };

  test("the seeded week shows the right shifts in the right cells, in the store's time zone", async ({
    page,
  }) => {
    await openWeek(page, seededWeeks.this);
    // India is 5.5 hours ahead of UTC, so this proves the setting works.
    const minutesBehindUtc = await page.evaluate(() =>
      new Date().getTimezoneOffset(),
    );
    expect(minutesBehindUtc).toBe(-330);

    // The server draws the page first, and the browser works everything out
    // again. The hours in this panel only exist once the browser has done so.
    await openCoverageHours(page, saturday);
    const hours = coverageHours(page, saturday);
    await expect(hours.getByRole("rowheader").first()).toHaveText("10am");
    await page.keyboard.press("Escape");
    await expect(hours).toBeHidden();

    const headings = grid(page).getByRole("columnheader");
    await expect(headings).toHaveCount(7);
    for (const [index, day] of days.entries()) {
      // "Today, " comes first on one of them, if today is in this week.
      await expect(headings.nth(index)).toHaveAccessibleName(
        new RegExp(`^(Today, )?${formatDayLong(day)}$`),
      );
    }

    // Read like a person would, and once more in the words a screen reader
    // says, which name the person, the day and the times.
    await expect(
      cellOf(page, { who: "Priya Shah", day: monday }).getByText(
        "10 AM – 6 PM",
        { exact: true },
      ),
    ).toBeVisible();
    await expect(
      shiftButton(page, {
        who: "Priya Shah",
        day: monday,
        time: "10 AM to 6 PM",
      }),
    ).toBeVisible();
    await expect(
      shiftButton(page, {
        who: "Lena Novak",
        day: sunday,
        time: "11 AM to 6 PM",
      }),
    ).toBeVisible();

    // Every cell, the empty ones too.
    for (const [who, times] of Object.entries(seededShifts)) {
      for (const [index, time] of times.entries()) {
        const cell = cellOf(page, { who, day: days[index] });
        await expect(shiftButtons(cell)).toHaveCount(time ? 1 : 0);
        if (time) {
          await expect(cell.getByText(time, { exact: true })).toBeVisible();
        }
      }
    }
    await expect(shiftButtons(rowCells(page, "Open shifts"))).toHaveCount(0);
  });
});

test("the seeded week adds up to 146.5 hours, $2,623.50 and 6.8% of the forecast", async ({
  page,
}) => {
  await openWeek(page, seededWeeks.this);
  await expectSummary(page, "Hours", "146.5");
  await expect(summaryCard(page, "Hours")).toContainText("24 shifts");
  await expectSummary(page, "Labor cost", "$2,623.50");
  await expectSummary(page, "Labor", "6.8%");
  await expect(summaryCard(page, "Labor")).toContainText("Target 14%");
  await expectSummary(page, "Open shifts", "0");
  await expectSummary(page, "Warnings", "0");
  await expect(summary(page)).toContainText("All clear");
  await expectWeeklyHours(page, "Priya Shah", "37.5 of 40");
});

test("Saturday is short from 12 to 4 PM, every other day is covered, and the hours open with the keyboard", async ({
  page,
}) => {
  await openWeek(page, seededWeeks.this);
  for (const day of days) {
    await expect(coverageChip(page, day)).toHaveText(
      day === saturday ? "Short 12–4" : "Covered",
    );
  }

  await openCoverageHours(page, saturday);
  const chip = coverageChip(page, saturday);
  const hours = coverageHours(page, saturday);
  await expect(chip).toBeFocused();
  await expect(chip).toHaveAccessibleName("Short 12–4, 12 to 4 PM");

  // Hour, needed, scheduled.
  for (const row of [
    ["11am", "2", "2"],
    ["12pm", "4", "1 short3"],
    ["3pm", "4", "1 short3"],
    ["4pm", "3", "4"],
  ]) {
    const [hour, ...numbers] = row;
    const cells = hours
      .getByRole("row")
      .filter({ has: page.getByRole("rowheader", { name: hour, exact: true }) })
      .getByRole("cell");
    await expect(cells).toHaveText(numbers);
  }

  await page.keyboard.press("Escape");
  await expect(hours).toBeHidden();
  await expect(chip).toBeFocused();
});
