import { expect, test, type Page } from "@playwright/test";
import { addDays, weekDays } from "../../src/lib/time/calendar-day";
import { formatDayRange } from "../../src/lib/time/format";
import { LAKESHORE_OWNER_SESSION } from "./helpers";
import {
  addShift,
  addTarget,
  cellOf,
  expectSummary,
  expectWeeklyHours,
  openNewShift,
  openWeek,
  reloadWeek,
  rowHeading,
  shiftDialog,
} from "./schedule-page";
import { ownWeek } from "./weeks";

// In the second store, because a new person gets a row in every week of their
// store. In Northside that row would appear in the middle of the other tests,
// just when one of them is dragging a shift.
test.use({
  storageState: LAKESHORE_OWNER_SESSION,
  viewport: { width: 1440, height: 1200 },
});

const ROBIN = "Robin Vale";

/** The side sheet. Its name changes with the page of it that is showing. */
const sheet = (page: Page, name: string) => page.getByRole("dialog", { name });
const teamButton = (page: Page) =>
  page.getByRole("button", { name: "Team", exact: true });
async function openTeam(page: Page) {
  await teamButton(page).click();
  await expect(sheet(page, "Team")).toBeVisible();
}
const toast = (page: Page, text: string) =>
  page
    .getByRole("region", { name: /^Notifications/ })
    .getByText(text, { exact: true });

test("the team sheet adds a person, gives them time off and deactivates them", async ({
  page,
}) => {
  const week = ownWeek("team");
  const [monday, tuesday, wednesday, thursday, friday] = weekDays(week);
  await openWeek(page, week);
  await expect(rowHeading(page, "Jules Tran")).toBeVisible();
  await expect(rowHeading(page, ROBIN)).toHaveCount(0);

  await test.step("add a person with a rate and availability", async () => {
    await openTeam(page);
    await page.getByRole("button", { name: "Add person" }).click();

    const form = sheet(page, "Add a person");
    await form.getByLabel("Full name").fill(ROBIN);
    await form.getByLabel("Role").fill("Sales associate");
    await form.getByLabel("Hourly rate").fill("21.50");
    await expect(form.getByText("$21.50 an hour")).toBeVisible();
    await form.getByLabel("Maximum hours a week").fill("24");
    await form.getByRole("radio", { name: "Green" }).click();
    const availability = form.getByRole("group", {
      name: "Weekly availability",
    });
    const choose = (label: string, option: string) =>
      availability
        .getByLabel(label, { exact: true })
        .selectOption({ label: option });
    await choose("Monday", "Unavailable");
    await choose("Tuesday", "From … to …");
    await choose("Tuesday, from", "12 PM");
    await choose("Tuesday, to", "6 PM");
    await form.getByRole("button", { name: "Add person" }).click();

    await expect(toast(page, "Robin is added.")).toBeVisible();
    const robin = sheet(page, "Team")
      .getByRole("list", { name: "Active" })
      .getByRole("listitem")
      .filter({ hasText: ROBIN });
    await expect(robin).toContainText("$21.50 / h");
    await expect(robin).toContainText("Up to 24 h a week");
  });

  await test.step("give them two days off", async () => {
    await page.getByRole("button", { name: `Time off for ${ROBIN}` }).click();
    const panel = sheet(page, `Time off for ${ROBIN}`);
    await panel.getByLabel("First day off").fill(wednesday);
    await panel.getByLabel("Last day off").fill(thursday);
    await panel.getByLabel("Reason (optional)").fill("Family visit");
    await panel.getByRole("button", { name: "Add time off" }).click();
    await expect(toast(page, "Time off added.")).toBeVisible();
    await expect(
      panel.getByText(formatDayRange(wednesday, thursday)),
    ).toBeVisible();
    await panel.getByRole("button", { name: "Close" }).click();
    await expect(panel).toBeHidden();
  });

  const expectTimeOff = async () => {
    await expectWeeklyHours(page, ROBIN, "0 of 24");
    for (const day of [wednesday, thursday]) {
      const place = { who: ROBIN, day };
      await expect(cellOf(page, place).getByText("Time off")).toBeVisible();
      await expect(addTarget(page, place)).toHaveCount(0);
    }
    for (const day of [tuesday, friday]) {
      const place = { who: ROBIN, day };
      await expect(cellOf(page, place).getByText("Time off")).toHaveCount(0);
      await expect(addTarget(page, place)).toBeVisible();
    }
  };
  await test.step("they have a row, with the days off marked", async () => {
    await expectTimeOff();
    await reloadWeek(page);
    await expectTimeOff();
  });

  await test.step("their availability and their rate count", async () => {
    const warning = shiftDialog(page).getByText(
      "Robin isn't available for all of this shift.",
    );
    // Not on Mondays, and on Tuesdays not from 10.
    await openNewShift(page, { who: ROBIN, day: monday });
    await expect(warning).toBeVisible();
    await page.keyboard.press("Escape");
    await expect(shiftDialog(page)).toBeHidden();
    await openNewShift(page, { who: ROBIN, day: tuesday });
    await expect(warning).toBeVisible();
    await page.keyboard.press("Escape");
    await expect(shiftDialog(page)).toBeHidden();

    await addShift(page, {
      who: ROBIN,
      day: tuesday,
      time: "12 to 6 PM",
      fields: { Start: "12 PM", End: "6 PM" },
    });
    await expectSummary(page, "Warnings", "0");
    // Half an hour of the 6 is a break: 5.5 hours at $21.50.
    await expectWeeklyHours(page, ROBIN, "5.5 of 24");
    await expectSummary(page, "Labor cost", "$118.25");
  });

  await test.step("deactivate them", async () => {
    await openTeam(page);
    await page.getByRole("button", { name: `Deactivate ${ROBIN}` }).click();
    const question = page.getByRole("alertdialog", {
      name: `Deactivate ${ROBIN}?`,
    });
    await question.getByRole("button", { name: "Deactivate" }).click();
    await expect(question).toBeHidden();
    await expect(toast(page, "Robin is deactivated.")).toBeVisible();
    await expect(
      page.getByRole("button", { name: `Reactivate ${ROBIN}` }),
    ).toBeVisible();
    await page.keyboard.press("Escape");
    await expect(sheet(page, "Team")).toBeHidden();
  });

  await test.step("the shift they had asks for somebody else, and other weeks have no row for them", async () => {
    await expect(rowHeading(page, ROBIN)).toContainText("Deactivated");
    await expect(
      cellOf(page, { who: ROBIN, day: tuesday }).getByRole("button", {
        name: "Reassign or delete: Robin is deactivated.",
      }),
    ).toBeVisible();

    await openWeek(page, addDays(week, 7));
    await expect(rowHeading(page, "Jules Tran")).toBeVisible();
    await expect(rowHeading(page, ROBIN)).toHaveCount(0);
  });
});
