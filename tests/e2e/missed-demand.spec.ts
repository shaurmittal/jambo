import { expect, test, type Page } from "@playwright/test";
import { openWith } from "./helpers";

/** One of the numbers at the top, with its note. */
const card = (page: Page, name: string) =>
  page
    .getByLabel("Missed demand in this period")
    .locator("div", { has: page.getByText(name, { exact: true }) });
const list = (page: Page) =>
  page.getByRole("region", { name: "Requests, newest first" });
const dialog = (page: Page) =>
  page.getByRole("dialog", { name: "Log a request" });

async function expectNoSidewaysScroll(page: Page) {
  const overflow = await page.evaluate(
    () =>
      document.documentElement.scrollWidth -
      document.documentElement.clientWidth,
  );
  expect(overflow).toBeLessThanOrEqual(0);
}

/** "$4,615" and "34 requests" from the card on Today. */
async function onToday(page: Page, period: string) {
  await page.goto(`/today?period=${period}`);
  const numbers = page.getByRole("region", { name: "Key numbers" });
  const requests = numbers.getByText(/^\d+ requests?$/);
  await expect(requests).toBeVisible();
  return {
    requests: (await requests.innerText()).split(" ")[0],
    text: await numbers.innerText(),
  };
}

for (const period of ["week", "month"]) {
  test(`a ${period} here and on Today show the same numbers`, async ({
    page,
  }) => {
    const today = await onToday(page, period);
    await page.goto(`/missed-demand?period=${period}`);
    await expect(card(page, "Requests")).toContainText(
      `Requests${today.requests}`,
    );
    const value = await card(page, "Value asked for").innerText();
    const dollars = /\$[\d,]+/.exec(value)?.[0];
    expect(dollars).toBeTruthy();
    expect(today.text).toContain(dollars);
  });
}

test("the period changes the numbers without asking the server", async ({
  page,
}) => {
  await page.goto("/missed-demand");
  const before = await card(page, "Requests").innerText();
  const month = page.getByRole("radio", { name: "30 days" });
  await expect(async () => {
    await month.click();
    await expect(month).toBeChecked({ timeout: 1000 });
  }).toPass();
  await expect(page).toHaveURL("/missed-demand?period=month");
  await expect(card(page, "Requests")).not.toHaveText(before);
  await page.reload();
  await expect(month).toBeChecked();
});

test("logging a request puts it in the list at once", async ({ page }) => {
  // Requests cannot be deleted, so each run needs a name of its own.
  const asked = `Red clogs ${Date.now()}`;
  await page.goto("/missed-demand");
  const button = page.getByRole("button", { name: "Log a request" });
  const dollars = await card(page, "Value asked for").innerText();

  await openWith(() => button.click(), dialog(page));
  await dialog(page).getByRole("button", { name: "Save request" }).click();
  await expect(
    dialog(page).getByText("Write what they asked for."),
  ).toBeVisible();

  await dialog(page).getByLabel("What did they ask for?").fill(asked);
  await dialog(page).getByLabel("Size (optional)").fill("7");
  await dialog(page).getByLabel("Bought something else").check();
  await dialog(page)
    .getByLabel(/take instead/)
    .fill("Birkenstock Boston");
  await dialog(page).getByRole("button", { name: "Save request" }).click();
  await expect(dialog(page)).toBeHidden();
  await expect(page.getByText("Request saved.")).toBeVisible();

  const row = list(page).getByRole("listitem").filter({ hasText: asked });
  await expect(row).toContainText("size 7");
  await expect(row).toContainText("Took Birkenstock Boston");
  await expect(row).toContainText("Logged by Maya");
  // Nobody typed a price, so it is unknown and not $0.
  await expect(row).toContainText("No price");
  // It is from today, and the totals stop at yesterday.
  await expect(card(page, "Value asked for")).toHaveText(
    dollars.replace(/\n+/g, ""),
  );

  await page.reload();
  await expect(row).toBeVisible();
});

test("a style from the list brings its own price", async ({ page }) => {
  await page.goto("/missed-demand");
  await openWith(
    () => page.getByRole("button", { name: "Log a request" }).click(),
    dialog(page),
  );
  await dialog(page).getByLabel("What did they ask for?").fill("fall boots");
  await expect(
    dialog(page).getByText("In your stock list at $120."),
  ).toBeVisible();
  await expect(dialog(page).getByLabel("Price (optional)")).toBeHidden();
});

test("a style in the ranking opens its sheet on the stock page", async ({
  page,
}) => {
  await page.goto("/missed-demand");
  await page
    .getByRole("region", { name: "Asked for most" })
    .getByRole("link", { name: "Nike Air Max 90" })
    .click();
  await expect(
    page.getByRole("dialog", { name: "Nike Air Max 90" }),
  ).toBeVisible();
  await expect(page).toHaveURL(/\/stock\?style=/);
});

test.describe("on a phone", () => {
  test.use({ viewport: { width: 390, height: 844 } });

  test("the page and the form fit", async ({ page }) => {
    await page.goto("/missed-demand?period=month");
    await expect(list(page)).toBeVisible();
    await expectNoSidewaysScroll(page);
    await openWith(
      () => page.getByRole("button", { name: "Log a request" }).click(),
      dialog(page),
    );
    await expectNoSidewaysScroll(page);
  });
});
