import { expect, type Page, test } from "@playwright/test";
import {
  LAKESHORE_OWNER_SESSION,
  openWith,
  LAKESHORE_STAFF_SESSION,
} from "./helpers";

/**
 * The Purchasing page on the seeded orders. The test that approves the Nike
 * reorder undoes it at the end, so the next one finds the card again.
 */
test.use({ viewport: { width: 1440, height: 900 } });

const REORDER = "Reorder Nike Air Max 90";

const region = (page: Page, name: string | RegExp) =>
  page.getByRole("region", { name });
const button = (page: Page, name: string) =>
  page.getByRole("button", { name, exact: true });
/** One of the four numbers at the top, with what is under it. */
const stat = (page: Page, label: string) =>
  page
    .getByText(label, { exact: true })
    .locator("xpath=ancestor::*[@data-slot='card'][1]");

/** The number itself. The label can hold a number too. */
const valueOf = (page: Page, label: string) =>
  stat(page, label).locator("dd > span").first();

async function openPurchasing(page: Page, query = "") {
  await page.goto(`/purchasing${query}`);
  await expect(
    page.getByRole("heading", { level: 1, name: "Purchasing" }),
  ).toBeVisible();
}

test("the cards and the lists tell the same story", async ({ page }) => {
  await openPurchasing(page);
  await expect(page).toHaveTitle("Purchasing · Jambo");
  await expect(valueOf(page, "Open orders")).toHaveText("3");
  await expect(stat(page, "Open orders")).toContainText("240 pairs to come");
  await expect(valueOf(page, "Money on order")).toHaveText("$15,984");
  await expect(valueOf(page, "Arriving in 14 days")).toHaveText("1");
  await expect(stat(page, "Arriving in 14 days")).toContainText(
    "48 pairs to come",
  );
  await expect(valueOf(page, "Late")).toHaveText("1");
  await expect(stat(page, "Late")).toContainText(/Brooks, \d+ days late/);

  const open = region(page, "On their way").locator("details");
  await expect(open).toHaveCount(3);
  // The late one was promised first. The other has arrived in part.
  await expect(open.nth(0)).toContainText("Brooks");
  await expect(open.nth(0)).toContainText("0 of 72 pairs arrived");
  await expect(open.nth(1)).toContainText("New Balance");
  await expect(open.nth(1)).toContainText("36 of 84 pairs arrived");

  const received = region(page, "Received").locator("details");
  await expect(received).toHaveCount(8);
  await expect(received.filter({ hasText: "Birkenstock" })).toContainText(
    "4 days late",
  );
});

test("an order opens with the keyboard and shows its sizes", async ({
  page,
}) => {
  await openPurchasing(page);
  const brooks = region(page, "On their way").locator("details").first();
  const sizes = brooks.getByRole("list", { name: "Sizes of Brooks Ghost 16" });
  await expect(sizes).toBeHidden();
  await brooks.locator("summary").focus();
  await page.keyboard.press("Enter");
  await expect(sizes).toBeVisible();
  await expect(sizes.getByRole("listitem")).toHaveCount(11);
});

test("approving the reorder moves it to approved, and Undo brings it back", async ({
  page,
  context,
}) => {
  await context.grantPermissions(["clipboard-read", "clipboard-write"]);
  await openPurchasing(page);
  const waiting = region(page, "1 reorder to decide on");
  await expect(waiting).toContainText("12 pairs · $1,080");
  await expect(waiting).toContainText("Watch out:");
  const approved = region(page, "Approved, not sent");
  await expect(approved).toHaveCount(0);

  await openWith(() => button(page, `Approve: ${REORDER}`).click(), approved);
  await expect(approved).toContainText("Nike · 12 pairs · $1,080");
  await expect(approved).toContainText(
    "Not sent. No supplier is connected yet.",
  );
  await expect(region(page, "No reorders to decide on")).toBeVisible();
  // The keyboard goes where the card went.
  await expect(approved.getByRole("listitem").first()).toBeFocused();

  await button(page, "Copy order: Nike Air Max 90").click();
  await expect(approved.getByText("Copied", { exact: true })).toBeVisible();
  const text = await page.evaluate(() => navigator.clipboard.readText());
  expect(text).toContain("Order from Northside Shoes\nSupplier: Nike");
  expect(text).toContain("Size 9: 4 pairs");
  expect(text).toContain("Order total: $1,080.00 USD");

  // It is the saved approval, not something this visit remembers.
  await page.reload();
  await openWith(
    () => button(page, "Undo: Nike Air Max 90").click(),
    button(page, `Approve: ${REORDER}`),
  );
  await expect(approved).toHaveCount(0);
});

test("the supplier filter is in the address and can be cleared", async ({
  page,
}) => {
  await openPurchasing(page);
  const select = page.getByLabel("Supplier", { exact: true });
  await expect(async () => {
    await select.selectOption({ label: "All suppliers" });
    await select.selectOption({ label: "Brooks" });
    await expect(page).toHaveURL(/\/purchasing\?supplier=[\w-]+$/, {
      timeout: 2000,
    });
  }).toPass();
  await expect(region(page, "On their way").locator("details")).toHaveCount(1);
  await expect(
    region(page, "No reorders from Brooks to decide on"),
  ).toBeVisible();
  await expect(valueOf(page, "Money on order")).toHaveText("$5,328");

  await page.reload();
  await expect(select.locator("option:checked")).toHaveText("Brooks");
  await page.getByRole("link", { name: "Show all suppliers" }).click();
  await expect(page).toHaveURL("/purchasing");
  // The link is gone, and the keyboard is still at the filter.
  await expect(
    page.getByRole("link", { name: "Show all suppliers" }),
  ).toHaveCount(0);
  await expect(select).toBeFocused();
  await expect(region(page, "On their way").locator("details")).toHaveCount(3);
});

test("fits a phone without scrolling sideways", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await openPurchasing(page);
  await region(page, "On their way").locator("summary").first().click();
  await expect(button(page, `Approve: ${REORDER}`)).toBeVisible();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth - window.innerWidth,
    ),
  ).toBeLessThanOrEqual(0);
});

test.describe("signed in as a staff member", () => {
  test.use({ storageState: LAKESHORE_STAFF_SESSION });

  test("both pages say who they are for, and send no costs", async ({
    page,
  }) => {
    for (const path of ["/purchasing", "/suppliers"]) {
      const response = await page.goto(path);
      await expect(
        page.getByText("only an owner or a manager can open it"),
      ).toBeVisible();
      const html = (await response?.text()) ?? "";
      expect(html).not.toContain("PO-10");
      expect(html).not.toContain("Great Lakes Outerwear");
    }
  });
});

// Without this, the check above would also pass if it looked for the wrong
// words.
test("the owner's pages do hold what the staff test looks for", async ({
  browser,
}) => {
  const context = await browser.newContext({
    storageState: LAKESHORE_OWNER_SESSION,
  });
  for (const path of ["/purchasing", "/suppliers"]) {
    const html = await (await context.request.get(path)).text();
    expect(html).toContain("PO-10");
    expect(html).toContain("Great Lakes Outerwear");
  }
  await context.close();
});
