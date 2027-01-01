import { expect, type Page, test } from "@playwright/test";

/** The Profit and loss page on the seeded sales and expenses. It only reads. */
test.use({ viewport: { width: 1440, height: 900 } });

async function openProfit(page: Page) {
  await page.goto("/profit-and-loss");
  await expect(
    page.getByRole("heading", { level: 1, name: "Profit and loss" }),
  ).toBeVisible();
}

const statement = (page: Page) =>
  page.getByRole("region", { name: "From sales to what is left" });

/** What a line of the statement says, in whole dollars. */
async function dollars(page: Page, line: string): Promise<number> {
  const cell = statement(page)
    .getByRole("row")
    .filter({ has: page.getByRole("rowheader", { name: line, exact: true }) })
    .getByRole("cell")
    .first();
  return Number((await cell.innerText()).replace(/[$,]/g, ""));
}

test("goes from sales to what is left, before and after the owner's pay", async ({
  page,
}) => {
  await openProfit(page);
  await expect(page).toHaveTitle("Profit and loss · Jambo");
  const sales = await dollars(page, "Sales");
  const goods = await dollars(page, "Cost of the goods sold");
  const gross = await dollars(page, "Gross profit");
  const before = await dollars(page, "Left before the owner's pay");
  const pay = await dollars(page, "Owner's pay");
  const left = await dollars(page, "Left after the owner's pay");
  expect(sales).toBeGreaterThan(0);
  expect(goods).toBeLessThan(0);
  expect(pay).toBeLessThan(0);
  // Each amount is rounded to a dollar by itself, so a sum can be one off.
  expect(Math.abs(sales + goods - gross)).toBeLessThanOrEqual(1);
  expect(Math.abs(before + pay - left)).toBeLessThanOrEqual(1);
  await expect(page.getByText(/leaves out income tax/)).toBeVisible();
});

test("a cost made of several things opens to show them", async ({ page }) => {
  await openProfit(page);
  const utilities = statement(page)
    .locator("details")
    .filter({ hasText: "Utilities" });
  await expect(utilities.getByRole("listitem").first()).toBeHidden();
  await utilities.locator("summary").click();
  await expect(utilities.getByRole("listitem").first()).toContainText("$");
});

test("shows the weeks, the bills ahead and the styles", async ({ page }) => {
  await openProfit(page);
  await expect(
    page.getByRole("region", { name: "Gross profit by week" }),
  ).toContainText("in the last seven days");
  await expect(
    page.getByRole("list", { name: "Bills by day" }).getByRole("listitem"),
  ).not.toHaveCount(0);
  await expect(
    page.getByRole("region", { name: "What made the most and the least" }),
  ).toContainText("sold for");
});

test("fits a phone without scrolling sideways", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await openProfit(page);
  await expect(statement(page).getByRole("table")).toBeVisible();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth - window.innerWidth,
    ),
  ).toBeLessThanOrEqual(0);
});
