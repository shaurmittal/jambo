import { expect, test } from "@playwright/test";
import { demoAccounts } from "../../src/lib/demo/accounts";
import { addDays } from "../../src/lib/time/calendar-day";
import { formatDayLong } from "../../src/lib/time/format";
import { OWNER_SESSION, signInByEmail } from "./helpers";
import {
  cellOf,
  expectSummary,
  grid,
  visitWeek,
  rowCells,
  shiftButtons,
  summary,
} from "./schedule-page";
import { lakeshoreWeek, seededWeeks } from "./weeks";

/**
 * Every place where the data sent to the browser holds pay: a rate or a cost
 * with a number, or a list of rates by person. The names come from
 * `WeekViewInput` and the `employee_pay` table.
 */
function payIn(html: string): string[] {
  // Next.js sends the page's data as text inside a script, so its quotes have
  // a backslash in front of them.
  const data = html.replaceAll("\\", "");
  return (
    data.match(
      /"(hourly_?rate(_?cents)?|rate_?cents|cost_?cents)":"?\d+|"rates":\{[^}]*\}/gi,
    ) ?? []
  );
}

test.describe("signed in as a staff member", () => {
  test.use({
    storageState: { cookies: [], origins: [] },
    viewport: { width: 1440, height: 900 },
  });

  test("a staff member sees the schedule with no pay and no way to change it", async ({
    page,
  }) => {
    const saturday = addDays(lakeshoreWeek, 5);
    await signInByEmail(page, demoAccounts.lakeshoreStaff.email);
    await visitWeek(page, lakeshoreWeek);

    await test.step("the shifts are there", async () => {
      const his = cellOf(page, { who: "Theo Park", day: saturday });
      await expect(
        his.getByText("10 AM – 6 PM", { exact: true }),
      ).toBeVisible();
      await expect(his).toContainText(
        `Theo Park, ${formatDayLong(saturday)}, 10 AM to 6 PM, 7.5 paid hours, posted`,
      );
      await expect(
        cellOf(page, { who: "Jules Tran", day: lakeshoreWeek }),
      ).toContainText("10 AM – 6 PM");
      await expectSummary(page, "Hours", "50");
    });

    await test.step("there is no pay on the screen", async () => {
      await expect(summary(page).getByRole("heading")).toHaveText([
        "Hours",
        "Open shifts",
      ]);
      await expect(summary(page)).not.toContainText("$");
      const totals = rowCells(page, "Day total");
      await expect(totals).toHaveCount(7);
      for (const total of await totals.all()) {
        await expect(total).toHaveText(/^[\d.]+ h$/);
      }
    });

    await test.step("there is nothing to change it with", async () => {
      await expect(page.getByRole("button", { name: "Print" })).toBeVisible();
      for (const name of [/^Team/, /^Copy/, /^Post/, /^Add/, /^Edit/]) {
        await expect(page.getByRole("button", { name })).toHaveCount(0);
      }
      await expect(shiftButtons(page)).toHaveCount(0);
      // Clicking a shift or an empty cell opens nothing.
      await cellOf(page, { who: "Theo Park", day: saturday }).click();
      await cellOf(page, { who: "Theo Park", day: lakeshoreWeek }).click();
      await expect(page.getByRole("dialog")).toHaveCount(0);
      // What the grid does have for staff: the hours behind each day's chip.
      await expect(grid(page).getByRole("button")).toHaveCount(7);
    });

    await test.step("the phone view has no button to add a shift", async () => {
      await page.setViewportSize({ width: 390, height: 844 });
      await expect(page.getByRole("group", { name: "Day" })).toBeVisible();
      await expect(page.getByRole("button", { name: /^Add/ })).toHaveCount(0);
    });

    await test.step("the data that was sent holds no pay either", async () => {
      const response = await page.goto(`/schedule?week=${lakeshoreWeek}`);
      const html = (await response?.text()) ?? "";
      expect(html).toContain("Theo Park");
      expect(payIn(html)).toEqual([]);
      expect(html.replaceAll("\\", "")).toContain('"rates":null');
    });
  });
});

// Without this, the check above would also pass if it looked for the wrong
// words.
test("an owner's page does hold the rates that the staff test looks for", async ({
  browser,
}) => {
  const context = await browser.newContext({ storageState: OWNER_SESSION });
  const response = await context.request.get(
    `/schedule?week=${seededWeeks.this}`,
  );
  expect(payIn(await response.text()).join()).toContain(":2100");
  await context.close();
});
