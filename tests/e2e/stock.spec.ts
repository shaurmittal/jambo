import { expect, test, type Page } from "@playwright/test";
import { openWith, LAKESHORE_STAFF_SESSION } from "./helpers";

const styles = (page: Page) => page.getByRole("list", { name: "Styles" });
const searchBox = (page: Page) =>
  page.getByLabel("Search by style or supplier");
const sheet = (page: Page) => page.getByRole("dialog");

async function expectNoSidewaysScroll(page: Page) {
  const overflow = await page.evaluate(
    () =>
      document.documentElement.scrollWidth -
      document.documentElement.clientWidth,
  );
  expect(overflow).toBeLessThanOrEqual(0);
}

test("finding a style, looking at it, and coming back to the list", async ({
  page,
}) => {
  await page.goto("/stock");
  const row = styles(page).getByRole("button", { name: "Nike Air Max 90" });
  await expect(row).toBeVisible();

  await test.step("typing filters without asking the server", async () => {
    await searchBox(page).click();
    const asked: string[] = [];
    page.on("request", (request) => {
      if (request.url().includes("/stock")) asked.push(request.url());
    });
    await page.keyboard.type("air max");
    await expect(styles(page).getByRole("button")).toHaveCount(1);
    await expect(page).toHaveURL("/stock?q=air+max");
    await expect(searchBox(page)).toHaveValue("air max");
    expect(asked).toEqual([]);
  });

  await test.step("the sheet says what is out, and what Jambo suggests", async () => {
    await openWith(() => row.click(), sheet(page));
    await expect(page).toHaveURL(/\/stock\?q=air\+max&style=[0-9a-f-]{36}$/);
    await expect(
      sheet(page).getByRole("row", { name: /^9\.5 0, out \d+$/ }),
    ).toBeVisible();
    await expect(
      sheet(page).getByText("Reorder Nike Air Max 90"),
    ).toBeVisible();
    await expect(
      sheet(page).getByText("7 requests", { exact: true }),
    ).toBeVisible();
  });

  await test.step("a reload shows the same", async () => {
    await page.reload();
    await expect(sheet(page)).toBeVisible();
    await expect(searchBox(page)).toHaveValue("air max");
  });

  await test.step("Escape closes it and goes back to the row", async () => {
    await page.keyboard.press("Escape");
    await expect(sheet(page)).toBeHidden();
    await expect(row).toBeFocused();
    await expect(page).toHaveURL("/stock?q=air+max");
  });
});

test("the slow filter shows the stock behind the card's number", async ({
  page,
}) => {
  await page.goto("/stock?show=slow");
  await expect(
    page.getByText("5 styles with no sale in 28 days"),
  ).toBeVisible();
  await expect(styles(page).getByRole("button")).toHaveCount(5);
  await expect(
    styles(page).getByRole("button", { name: "Fall Boots" }),
  ).toBeVisible();
});

test("an unknown style in the address is explained", async ({ page }) => {
  await page.goto("/stock?style=00000000-0000-4000-8000-000000000000");
  await expect(
    page.getByText("The style in this link isn't in your stock list."),
  ).toBeVisible();
  await expect(sheet(page)).toBeHidden();
  await expect(styles(page)).toBeVisible();
});

test.describe("on a phone", () => {
  test.use({ viewport: { width: 390, height: 844 } });

  test("the list and the sheet fit", async ({ page }) => {
    await page.goto("/stock");
    const row = styles(page).getByRole("button", { name: "Brooks Ghost 16" });
    await expect(row).toBeVisible();
    await expectNoSidewaysScroll(page);

    await openWith(() => row.click(), sheet(page));
    // It opens at the top, not at the first link further down.
    await expect(
      sheet(page).getByRole("heading", { name: "Brooks Ghost 16" }),
    ).toBeInViewport();
    await expectNoSidewaysScroll(page);
  });
});

test.describe("signed in as a staff member", () => {
  test.use({ storageState: LAKESHORE_STAFF_SESSION });

  test("no page for owners shows or sends its numbers", async ({ page }) => {
    for (const path of [
      "/stock",
      "/missed-demand",
      "/profit-and-loss",
      "/ask",
      "/ask?q=sales+yesterday",
    ]) {
      const response = await page.goto(path);
      await expect(
        page.getByText("only an owner or a manager can open it"),
      ).toBeVisible();
      const html = (await response?.text()) ?? "";
      expect(html).not.toMatch(
        /unitCostCents|priceCents|valueCents|grossProfit|endCents|You sold/,
      );
    }
  });
});
