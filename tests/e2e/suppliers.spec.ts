import { expect, type Page, test } from "@playwright/test";

/** The Suppliers page on the seeded suppliers and bills. It only reads. */
test.use({ viewport: { width: 1440, height: 900 } });

async function openSuppliers(page: Page) {
  await page.goto("/suppliers");
  await expect(
    page.getByRole("heading", { level: 1, name: "Suppliers" }),
  ).toBeVisible();
}

const card = (page: Page, name: string) =>
  page
    .getByRole("region", { name: /^\d+ suppliers$/ })
    .getByRole("listitem")
    .filter({ has: page.getByRole("heading", { name, exact: true }) });

test("each supplier shows its record, and no percentage on two orders", async ({
  page,
}) => {
  await openSuppliers(page);
  await expect(page).toHaveTitle("Suppliers · Jambo");
  const nike = card(page, "Nike");
  await expect(nike).toContainText("1 of 2 orders, too few to judge");
  await expect(nike).toContainText("226 of 226 pairs");
  await expect(nike).toContainText("14 days, averaged 15 over 2 orders");
  await expect(nike).toContainText("45 days after arrival");
  await expect(nike).not.toContainText("%");
  await expect(card(page, "Brooks")).toContainText(/open order1 late/);
  await expect(card(page, "Vans")).toContainText(
    "No orders in the last 12 months.",
  );
});

test("the bills of the next 30 days come in order, with their total", async ({
  page,
}) => {
  await openSuppliers(page);
  const panel = page.getByRole("region", { name: "Bills due in 30 days" });
  const bills = panel.getByRole("listitem");
  await expect(bills.first()).toContainText("$3,372");
  // Due in 3, 8 and 12 days, and the rest after that.
  const payees = await bills.locator("div > p:first-child").allTextContents();
  expect(payees.slice(0, 3)).toEqual([
    "Nike",
    "Olentangy Properties",
    "Payroll, two weeks",
  ]);
  // The card on top and the panel say the same amount.
  const total = panel.locator("p").last().locator("span").last();
  await expect(total).toHaveText(/^\$[\d,]+$/);
  const amount = (await total.textContent()) ?? "";
  await expect(page.getByText(amount, { exact: true })).toHaveCount(2);
  await expect(panel).toContainText("Jambo can't pay any of them");
  await expect(
    page.getByRole("main").getByRole("button", { name: /pay/i }),
  ).toHaveCount(0);
});

test("a supplier leads to its own orders", async ({ page }) => {
  await openSuppliers(page);
  await page.getByRole("link", { name: "See orders from Birkenstock" }).click();
  await expect(page).toHaveURL(/\/purchasing\?supplier=/);
  await expect(
    page.getByLabel("Supplier", { exact: true }).locator("option:checked"),
  ).toHaveText("Birkenstock");
  await expect(
    page.getByRole("region", { name: "On their way" }).locator("details"),
  ).toHaveCount(1);
});

test("fits a phone without scrolling sideways", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await openSuppliers(page);
  await expect(card(page, "Nike")).toBeVisible();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth - window.innerWidth,
    ),
  ).toBeLessThanOrEqual(0);
});
