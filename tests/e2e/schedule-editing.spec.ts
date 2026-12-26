import { expect, test, type Locator, type Page } from "@playwright/test";
import { weekDays } from "../../src/lib/time/calendar-day";
import { formatDayLong } from "../../src/lib/time/format";
import {
  addShift,
  addTarget,
  cellOf,
  expectSummary,
  expectWeeklyHours,
  fillShift,
  grid,
  openNewShift,
  openShift,
  openWeek,
  reloadWeek,
  saveButton,
  saveShift,
  shiftButton,
  shiftButtons,
  shiftDialog,
  statusChip,
  summaryCard,
  untilSaved,
  type Place,
} from "./schedule-page";
import { ownWeek } from "./weeks";

// Tall enough for the whole grid, so that dragging never has to scroll.
test.use({ viewport: { width: 1440, height: 1200 } });

const PRIYA = "Priya Shah"; // $21 an hour, 40 hours a week at most
const DIEGO = "Diego Ramirez"; // $17 an hour, 36 hours a week at most
const SAM = "Sam Carter"; // Weekdays from 4 PM only
const ALL_DAY = "10 AM to 6 PM";

/** The hours of a day at the bottom of its column. */
const expectDayTotal = (page: Page, day: string, hours: string) =>
  expect(
    cellOf(page, { who: "Day total", day }).getByText(`${hours} h`, {
      exact: true,
    }),
  ).toBeVisible();

// ---------------------------------------------------------------------------
// Add, edit and delete
// ---------------------------------------------------------------------------

test("an owner adds a shift and edits it, and the totals follow", async ({
  page,
}) => {
  const week = ownWeek("add and edit");
  const [monday] = weekDays(week);
  const shift = { who: PRIYA, day: monday, time: ALL_DAY };

  await openWeek(page, week);
  await expectSummary(page, "Hours", "0");
  await expectWeeklyHours(page, PRIYA, "0 of 40");

  // The cell that was clicked decides the person and the day.
  await openNewShift(page, shift);
  const dialog = shiftDialog(page);
  await expect(
    dialog.getByLabel("Employee").locator("option:checked"),
  ).toHaveText(PRIYA);
  await expect(dialog.getByLabel("Day").locator("option:checked")).toHaveText(
    formatDayLong(monday),
  );
  await saveShift(page);
  await expect(shiftButtons(cellOf(page, shift))).toHaveCount(1);
  await expect(shiftButton(page, shift)).toHaveAccessibleName(/, draft$/);
  await expectSummary(page, "Hours", "7.5");
  await expectSummary(page, "Labor cost", "$157.50");
  await expectWeeklyHours(page, PRIYA, "7.5 of 40");
  await expectDayTotal(page, monday, "7.5");

  await openShift(page, shift);
  await expect(dialog).toHaveAccessibleName("Edit shift");
  await fillShift(page, { End: "8 PM" });
  await saveShift(page);

  const longer = { ...shift, time: "10 AM to 8 PM" };
  const expectEdited = async () => {
    await expect(shiftButton(page, longer)).toBeVisible();
    await expect(shiftButtons(grid(page))).toHaveCount(1);
    await expectSummary(page, "Hours", "9.5");
    await expectSummary(page, "Labor cost", "$199.50");
    await expectWeeklyHours(page, PRIYA, "9.5 of 40");
    await expectDayTotal(page, monday, "9.5");
  };
  await expectEdited();
  // It was saved, and not only shown.
  await reloadWeek(page);
  await expectEdited();
});

test("an owner adds a shift with the keyboard alone", async ({ page }) => {
  const week = ownWeek("add by keyboard");
  const [monday, , wednesday] = weekDays(week);
  await openWeek(page, week);

  await tabTo(page, addTarget(page, { who: PRIYA, day: monday }));
  await page.keyboard.press("Enter");
  // The dialog takes the keyboard when it opens.
  await expect(shiftDialog(page).getByLabel("Employee")).toBeFocused();

  // In a list, typing a letter goes to the next entry that starts with it.
  const dialog = shiftDialog(page);
  await tabTo(page, dialog.getByLabel("Day"));
  await page.keyboard.press("w");
  await expect(dialog.getByLabel("Day").locator("option:checked")).toHaveText(
    formatDayLong(wednesday),
  );
  await tabTo(page, dialog.getByLabel("Note (optional)"));
  await page.keyboard.type("Opens the store");
  await tabTo(page, saveButton(page));
  await page.keyboard.press("Enter");
  await expect(dialog).toBeHidden();

  const shift = shiftButton(page, {
    who: PRIYA,
    day: wednesday,
    time: ALL_DAY,
  });
  await expect(shift).toBeFocused();
  await expectSummary(page, "Hours", "7.5");
  await expectWeeklyHours(page, PRIYA, "7.5 of 40");

  await page.keyboard.press("Enter");
  await expect(dialog).toBeVisible();
  await expect(dialog.getByLabel("Note (optional)")).toHaveValue(
    "Opens the store",
  );
});

test("the dialog's Employee and Day fields move a shift without dragging", async ({
  page,
}) => {
  const week = ownWeek("move to fields");
  const [, tuesday, , thursday] = weekDays(week);
  const shift = { who: PRIYA, day: tuesday, time: ALL_DAY };
  await openWeek(page, week);
  await addShift(page, shift);

  await openShift(page, shift);
  await fillShift(page, { Employee: DIEGO, Day: formatDayLong(thursday) });
  await saveShift(page);

  await expectOnlyShiftAt(page, { who: DIEGO, day: thursday });
  await expectWeeklyHours(page, PRIYA, "0 of 40");
  await expectWeeklyHours(page, DIEGO, "7.5 of 36");
  await expectSummary(page, "Labor cost", "$127.50");
});

test("deleting a draft asks nothing, and the totals go down", async ({
  page,
}) => {
  const week = ownWeek("delete a draft");
  const [monday, tuesday] = weekDays(week);
  const shift = { who: PRIYA, day: monday, time: ALL_DAY };
  await openWeek(page, week);
  await addShift(page, shift);
  await addShift(page, { ...shift, day: tuesday });
  await expectSummary(page, "Hours", "15");

  await openShift(page, shift);
  await shiftDialog(page).getByRole("button", { name: "Delete" }).click();
  await expect(shiftDialog(page)).toBeHidden();
  await expect(page.getByRole("alertdialog")).toHaveCount(0);

  await expectOnlyShiftAt(page, { who: PRIYA, day: tuesday });
  await expectSummary(page, "Hours", "7.5");
  await expectWeeklyHours(page, PRIYA, "7.5 of 40");
});

test("deleting a posted shift asks first, and counts as an unposted change", async ({
  page,
}) => {
  const week = ownWeek("delete a posted shift");
  const [monday, tuesday] = weekDays(week);
  const shift = { who: PRIYA, day: monday, time: ALL_DAY };
  await openWeek(page, week);
  await addShift(page, shift);
  await addShift(page, { ...shift, day: tuesday });
  await page.getByRole("button", { name: "Post to team" }).click();
  await page.getByRole("button", { name: "Post week" }).click();
  await expect(statusChip(page)).toHaveText("Posted");
  await expect(shiftButton(page, shift)).toHaveAccessibleName(/, posted$/);

  const question = page.getByRole("alertdialog", {
    name: "Delete this posted shift?",
  });
  const askToDelete = async () => {
    await openShift(page, shift);
    await shiftDialog(page).getByRole("button", { name: "Delete" }).click();
    await expect(question).toBeVisible();
  };

  await askToDelete();
  await question.getByRole("button", { name: "Keep shift" }).click();
  await expect(question).toBeHidden();
  await shiftDialog(page).getByRole("button", { name: "Cancel" }).click();
  await expect(shiftDialog(page)).toBeHidden();
  await expect(shiftButton(page, shift)).toBeVisible();
  await expect(statusChip(page)).toHaveText("Posted");

  await askToDelete();
  await question.getByRole("button", { name: "Delete shift" }).click();
  await expect(shiftDialog(page)).toBeHidden();
  await expectOnlyShiftAt(page, { who: PRIYA, day: tuesday });
  await expectSummary(page, "Hours", "7.5");
  await expect(statusChip(page)).toHaveText("Posted · 1 unposted change");
});

// ---------------------------------------------------------------------------
// Moving
// ---------------------------------------------------------------------------

test("an owner drags a shift to another person and day, and the totals follow", async ({
  page,
}) => {
  const week = ownWeek("drag");
  const [monday, , wednesday] = weekDays(week);
  const shift = { who: PRIYA, day: monday, time: ALL_DAY };
  await openWeek(page, week);
  await addShift(page, shift);

  const goal = { who: DIEGO, day: wednesday };
  await untilSaved(page, () => dragTo(page, shiftButton(page, shift), goal));

  const expectMoved = async () => {
    await expectOnlyShiftAt(page, goal);
    await expectWeeklyHours(page, PRIYA, "0 of 40");
    await expectWeeklyHours(page, DIEGO, "7.5 of 36");
    await expectSummary(page, "Hours", "7.5");
    await expectSummary(page, "Labor cost", "$127.50");
    await expectDayTotal(page, monday, "0");
    await expectDayTotal(page, wednesday, "7.5");
  };
  await expectMoved();
  await reloadWeek(page);
  await expectMoved();
});

test("an owner moves a shift with the keyboard, and the totals follow", async ({
  page,
}) => {
  const week = ownWeek("keyboard move");
  const [monday, tuesday] = weekDays(week);
  const shift = { who: PRIYA, day: monday, time: ALL_DAY };
  await openWeek(page, week);
  await addShift(page, shift);

  // The line at the bottom of the window says what is moving, and where to.
  const movingTo = (who: string, day: string) =>
    page.getByText(
      `Moving ${PRIYA}, 10 AM – 6 PM → ${who}, ${formatDayLong(day)}`,
      { exact: true },
    );
  await shiftButton(page, shift).focus();
  await page.keyboard.press("Space");
  await expect(movingTo(PRIYA, monday)).toBeVisible();
  // dnd-kit starts to listen for the arrows with a timer it set at the pick-up.
  // A test is quick enough to press one before that, and it would be lost. This
  // timer is set later, so when it is done, so is that one.
  await page.evaluate(() => new Promise((done) => setTimeout(done)));
  await page.keyboard.press("ArrowRight");
  await expect(movingTo(PRIYA, tuesday)).toBeVisible();
  // The open shifts are the row above the first person.
  await page.keyboard.press("ArrowUp");
  await expect(movingTo("Open shifts", tuesday)).toBeVisible();
  await untilSaved(page, () => page.keyboard.press("Space"));
  await expect(movingTo("Open shifts", tuesday)).toBeHidden();

  const expectMoved = async () => {
    await expectOnlyShiftAt(page, { who: null, day: tuesday });
    await expectWeeklyHours(page, PRIYA, "0 of 40");
    await expectSummary(page, "Hours", "7.5");
    await expectSummary(page, "Open shifts", "1");
    await expectDayTotal(page, monday, "0");
    await expectDayTotal(page, tuesday, "7.5");
  };
  await expectMoved();
  await expect(
    shiftButton(page, { who: null, day: tuesday, time: ALL_DAY }),
  ).toBeFocused();
  await reloadWeek(page);
  await expectMoved();
});

// ---------------------------------------------------------------------------
// The checks
// ---------------------------------------------------------------------------

test("an overlapping shift cannot be saved: the dialog says why and Save is off", async ({
  page,
}) => {
  const week = ownWeek("overlap in the dialog");
  const [monday, tuesday] = weekDays(week);
  const shift = { who: PRIYA, day: monday, time: ALL_DAY };
  await openWeek(page, week);
  await addShift(page, shift);

  await openNewShift(page, { who: PRIYA, day: tuesday });
  const dialog = shiftDialog(page);
  await expect(saveButton(page)).toBeEnabled();
  await fillShift(page, {
    Day: formatDayLong(monday),
    Start: "4 PM",
    End: "8 PM",
  });
  await expect(dialog.getByText("This can't be saved")).toBeVisible();
  await expect(
    dialog.getByText("Priya already has a shift then."),
  ).toBeVisible();
  await expect(saveButton(page)).toBeDisabled();
  await expect(saveButton(page)).toHaveAccessibleDescription(
    /Priya already has a shift then\./,
  );

  // Pressing it anyway does nothing, and neither does Enter in the form.
  await saveButton(page).click({ force: true });
  await saveButton(page).press("Enter");
  await expect(dialog).toBeVisible();
  await expect(
    dialog.getByText("Priya already has a shift then."),
  ).toBeVisible();

  // Right after the other one is not on top of it.
  await fillShift(page, { Start: "6 PM" });
  await expect(dialog.getByText("This can't be saved")).toBeHidden();
  await expect(saveButton(page)).toBeEnabled();

  await dialog.getByRole("button", { name: "Cancel" }).click();
  await expect(dialog).toBeHidden();
  await reloadWeek(page);
  await expectOnlyShiftAt(page, shift);
});

test("dragging a shift onto an overlapping one is refused with the reason, and it stays", async ({
  page,
}) => {
  const week = ownWeek("overlap by dragging");
  const [monday, tuesday] = weekDays(week);
  const shift = { who: PRIYA, day: monday, time: ALL_DAY };
  const other = { ...shift, day: tuesday };
  await openWeek(page, week);
  await addShift(page, shift);
  await addShift(page, other);

  await dragTo(page, shiftButton(page, other), shift);
  await expect(
    page
      .getByRole("region", { name: /^Notifications/ })
      .getByText("Priya already has a shift then.", { exact: true }),
  ).toBeVisible();

  const expectUnmoved = async () => {
    await expect(shiftButtons(cellOf(page, shift))).toHaveCount(1);
    await expect(shiftButtons(cellOf(page, other))).toHaveCount(1);
    await expect(shiftButton(page, other)).toBeVisible();
    await expectSummary(page, "Hours", "15");
  };
  await expectUnmoved();
  await reloadWeek(page);
  await expectUnmoved();
});

test("a shift outside somebody's availability gets a warning, and the warnings list leads to it", async ({
  page,
}) => {
  const week = ownWeek("warning");
  const [, , , thursday] = weekDays(week);
  const shift = { who: SAM, day: thursday, time: ALL_DAY };
  const sentence = "Sam isn't available for all of this shift.";
  await openWeek(page, week);
  await expectSummary(page, "Warnings", "0");

  // A warning does not stop the shift from being saved.
  await openNewShift(page, shift);
  await expect(shiftDialog(page).getByText(sentence)).toBeVisible();
  await expect(saveButton(page)).toBeEnabled();
  await saveShift(page);

  const mark = cellOf(page, shift).getByRole("button", {
    name: `Warning: ${sentence}`,
  });
  await expect(mark).toBeVisible();
  await expectSummary(page, "Warnings", "1");

  // A low window, so that the shift is below the fold and has to be found.
  await page.setViewportSize({ width: 1440, height: 500 });
  await page.evaluate(() => window.scrollTo(0, 0));
  await expect(shiftButton(page, shift)).not.toBeInViewport();

  const list = page.getByRole("dialog", { name: "Warnings this week" });
  await summaryCard(page, "Warnings")
    .getByRole("button", { name: "Warnings: 1. See the list" })
    .click();
  const entry = list.getByRole("button", { name: SAM });
  await expect(entry).toContainText("10 AM – 6 PM");
  await expect(entry).toContainText(sentence);

  await entry.click();
  await expect(list).toBeHidden();
  await expect(shiftButton(page, shift)).toBeFocused();
  await expect(shiftButton(page, shift)).toBeInViewport({ ratio: 1 });
});

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

/** The week has one 10 to 6 shift, and it is here. */
async function expectOnlyShiftAt(page: Page, place: Place) {
  await expect(shiftButton(page, { ...place, time: ALL_DAY })).toBeVisible();
  await expect(shiftButtons(cellOf(page, place))).toHaveCount(1);
  await expect(shiftButtons(grid(page))).toHaveCount(1);
}

/** Presses Tab until the keyboard is on `goal`. */
async function tabTo(page: Page, goal: Locator) {
  // More than all the stops from the top of the page to the first person.
  const MOST_STOPS = 60;
  await expect(goal).toBeVisible();
  for (let press = 0; press < MOST_STOPS; press++) {
    if (await goal.evaluate((el) => el === document.activeElement)) return;
    await page.keyboard.press("Tab");
  }
  await expect(goal).toBeFocused();
}

/** Drags with the mouse, and lets go once the page says it is over the cell. */
async function dragTo(page: Page, shift: Locator, goal: Place) {
  const cell = cellOf(page, goal);
  const from = await middleOf(shift);
  const to = await middleOf(cell);
  await page.mouse.move(from.x, from.y);
  await page.mouse.down();
  await page.mouse.move(to.x, to.y, { steps: 12 });
  // What a screen reader says at that moment.
  await expect(
    page.getByText(
      `Over ${goal.who ?? "Open shifts"}, ${formatDayLong(goal.day)}.`,
    ),
  ).toBeAttached();
  await page.mouse.up();
}

async function middleOf(element: Locator) {
  const box = await element.boundingBox();
  if (!box) throw new Error("There is nothing on screen to drag from or to.");
  return { x: box.x + box.width / 2, y: box.y + box.height / 2 };
}
