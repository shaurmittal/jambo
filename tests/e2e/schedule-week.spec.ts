import { expect, test, type Page } from "@playwright/test";
import { weekDays } from "../../src/lib/time/calendar-day";
import { formatWeekRange } from "../../src/lib/time/format";
import {
  addShift,
  cellOf,
  expectSummary,
  fillShift,
  grid,
  openShift,
  openWeek,
  reloadWeek,
  saveShift,
  shiftButton,
  shiftButtons,
  statusChip,
} from "./schedule-page";
import { ownWeek, seededWeeks } from "./weeks";

const copyButton = (page: Page) =>
  page.getByRole("button", { name: "Copy last week" });
const draftShifts = (page: Page) =>
  grid(page).getByRole("button", { name: /^Edit shift: .*, draft$/ });

test("Copy last week fills the empty week with drafts and says what it skipped", async ({
  page,
}) => {
  const [, , , thursday, friday] = weekDays(seededWeeks.empty);
  const report = page.getByText(
    "Copied 22 shifts. Skipped 2: Lena is off Thursday and Friday.",
    { exact: true },
  );

  await openWeek(page, seededWeeks.empty);
  await expect(shiftButtons(grid(page))).toHaveCount(0);
  await copyButton(page).click();
  await expect(report).toBeVisible();

  const expectCopied = async () => {
    await expect(shiftButtons(grid(page))).toHaveCount(22);
    await expect(draftShifts(page)).toHaveCount(22);
    await expect(statusChip(page)).toHaveText("Draft");
    // The seeded 146.5 hours without Lena's two shifts of 4.
    await expectSummary(page, "Hours", "138.5");
    for (const day of [thursday, friday]) {
      const cell = cellOf(page, { who: "Lena Novak", day });
      await expect(cell.getByText("Time off")).toBeVisible();
      await expect(shiftButtons(cell)).toHaveCount(0);
    }
    await expect(
      shiftButton(page, {
        who: "Priya Shah",
        day: thursday,
        time: "10 AM to 6 PM",
      }),
    ).toBeVisible();
  };
  await expectCopied();
  await expect(copyButton(page)).toBeDisabled();
  await reloadWeek(page);
  await expectCopied();
});

test("Copy last week is off in a week that has shifts, and says why", async ({
  page,
}) => {
  const reason = "This week already has shifts. Copy only fills an empty week.";
  await openWeek(page, seededWeeks.this);
  await expect(copyButton(page)).toBeDisabled();
  await expect(copyButton(page)).toHaveAccessibleDescription(reason);

  // It can still be reached with the keyboard, and then it shows the reason.
  const why = page.getByRole("dialog", { name: "Can't copy into this week" });
  await page.getByRole("button", { name: "Check coverage" }).focus();
  await page.keyboard.press("Tab");
  await expect(copyButton(page)).toBeFocused();
  await expect(why).toContainText(reason);
});

test("Post to team marks the week posted, a later edit is an unposted change, and nothing says the team was told", async ({
  page,
}) => {
  const week = ownWeek("post");
  const [monday] = weekDays(week);
  const shift = { who: "Priya Shah", day: monday, time: "10 AM to 6 PM" };
  await openWeek(page, week);
  await addShift(page, shift);
  await expect(statusChip(page)).toHaveText("Draft");

  await page.getByRole("button", { name: "Post to team" }).click();
  const dialog = page.getByRole("alertdialog", {
    name: `Post ${formatWeekRange(week)}?`,
  });
  await expect(
    dialog.getByText(
      "Posting marks this week as final. Sending it to your team by text arrives with the shop floor app.",
      { exact: true },
    ),
  ).toBeVisible();
  await expect(dialog.getByRole("definition").first()).toContainText("7.5");
  await dialog.getByRole("button", { name: "Post week" }).click();
  await expect(dialog).toBeHidden();
  await expect(statusChip(page)).toHaveText("Posted");
  await expect(shiftButton(page, shift)).toHaveAccessibleName(/, posted$/);
  await expectNoClaimOfSending(page);

  await openShift(page, shift);
  await fillShift(page, { End: "5 PM" });
  await saveShift(page);
  await expect(statusChip(page)).toHaveText("Posted · 1 unposted change");
  await expect(
    shiftButton(page, { ...shift, time: "10 AM to 5 PM" }),
  ).toHaveAccessibleName(/, draft$/);
  await expectNoClaimOfSending(page);

  await reloadWeek(page);
  await expect(statusChip(page)).toHaveText("Posted · 1 unposted change");
});

/** Jambo cannot send anything yet, so no words on the screen may say it did. */
async function expectNoClaimOfSending(page: Page) {
  const words = await page.locator("body").innerText();
  expect(words).toContain("Post to team");
  expect(words).not.toMatch(
    /\b(sent|sending|texted|emailed|messaged|notified|delivered)\b/i,
  );
}
