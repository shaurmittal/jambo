import { expect, type Page, test } from "@playwright/test";
import { openWith } from "./helpers";

/** The Ask Jambo page on the seeded store. It only reads. */
test.use({ viewport: { width: 1440, height: 900 } });

const box = (page: Page) =>
  page.getByRole("textbox", { name: "Ask Jambo about your store" });
/** The last question with its answer. */
const newest = (page: Page) =>
  page.getByRole("log").locator("> ol > li").last();

const askInTheAddress = (page: Page, question: string) =>
  page.goto(`/ask?q=${encodeURIComponent(question)}`);

test("a suggestion asks at once, and the next question stacks under it", async ({
  page,
}) => {
  await page.goto("/ask");
  await expect(page).toHaveTitle("Ask Jambo · Jambo");
  await expect(
    page.getByRole("heading", { level: 1, name: /What can I help with/ }),
  ).toBeVisible();
  await openWith(
    () =>
      page
        .getByRole("list", { name: "Questions to start with" })
        .getByRole("button", { name: "Is my gross margin on target?" })
        .click(),
    page.getByRole("log"),
  );
  await expect(newest(page)).toContainText("Your gross margin was");

  await box(page).fill("how many air max 90 do I have");
  await box(page).press("Enter");
  await expect(newest(page)).toContainText("of Nike Air Max 90");
  await expect(newest(page)).toContainText("Waiting for your decision");
  await expect(page.getByRole("log").locator("> ol > li")).toHaveCount(2);
  await expect(box(page)).toHaveValue("");
  await expect(box(page)).toBeFocused();
  await expect(box(page)).toBeInViewport();
  // What was typed is not put in the address, where a server would log it.
  await expect(page).toHaveURL(/\/ask$/);
});

test("says so when it can't answer, and offers questions it can", async ({
  page,
}) => {
  await askInTheAddress(page, "what is the weather in Paris");
  await expect(newest(page)).toContainText("Jambo can't answer that yet");
  const instead = newest(page).getByRole("button");
  await expect(instead).toHaveCount(3);
  const question = await instead.first().innerText();
  await openWith(
    () => instead.first().click(),
    page.getByRole("log").locator("> ol > li").nth(1),
  );
  await expect(newest(page)).toContainText(question);
  await expect(newest(page)).toContainText("$");
});

test("its numbers are the ones on the page it points to", async ({ page }) => {
  await askInTheAddress(
    page,
    "How much profit did I make in the last 30 days?",
  );
  const said = async (label: string) =>
    newest(page)
      .locator("dl > div")
      .filter({ has: page.getByText(label, { exact: true }) })
      .locator("dd")
      .innerText();
  const sales = await said("Sales");
  const left = await said("Left");
  await newest(page)
    .getByRole("link", { name: "Open Profit and loss" })
    .click();
  await expect(page).toHaveURL("/profit-and-loss");
  const row = (name: string) =>
    page
      .getByRole("row")
      .filter({ has: page.getByRole("rowheader", { name, exact: true }) });
  await expect(row("Sales").getByRole("cell").first()).toHaveText(sales);
  await expect(
    row("Left after the owner's pay").getByRole("cell").first(),
  ).toHaveText(left);
});

test("fits a phone, with the box in reach under a long answer", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  const overflow = () =>
    page.evaluate(
      () => document.documentElement.scrollWidth - window.innerWidth,
    );
  await page.goto("/ask");
  await expect(box(page)).toBeVisible();
  expect(await overflow()).toBeLessThanOrEqual(0);
  await askInTheAddress(page, "how many air max 90 do I have");
  await expect(newest(page)).toContainText("Size 13");
  expect(await overflow()).toBeLessThanOrEqual(0);
  await expect(box(page)).toBeInViewport();
});

test("the bar on Today opens Ask Jambo with the answer", async ({ page }) => {
  await page.goto("/today");
  await openWith(async () => {
    await box(page).fill("is my gross margin on target");
    await box(page).press("Enter");
  }, page.getByRole("log"));
  await expect(newest(page)).toContainText("Your gross margin was");
  await expect(page).toHaveURL(/\/ask$/);
});

test("an order is not taken, and it says where to go", async ({ page }) => {
  await askInTheAddress(page, "order 10 samba");
  await expect(newest(page)).toContainText("Jambo doesn't place");
  await expect(newest(page)).not.toContainText("You have");
  await newest(page).getByRole("link", { name: "Open Purchasing" }).click();
  await expect(page).toHaveURL("/purchasing");
});

test("coming back starts a new conversation, and Today's question still gets through", async ({
  page,
}) => {
  const turns = page.getByRole("log").locator("> ol > li");
  await page.goto("/ask");
  await openWith(
    () => page.getByRole("button", { name: /gross margin on target/ }).click(),
    page.getByRole("log"),
  );
  await expect(newest(page)).toContainText("Your gross margin was");

  const nav = page.getByRole("navigation", { name: "Main" });
  await nav.getByRole("link", { name: "Stock and sizes" }).click();
  await expect(page).toHaveURL("/stock");
  await nav.getByRole("link", { name: "Ask Jambo" }).click();
  await expect(page.getByText("Everything you can ask")).toBeVisible();
  await expect(page.getByRole("log")).toHaveCount(0);

  await nav.getByRole("link", { name: "Today" }).click();
  await expect(page).toHaveURL("/today");
  await box(page).fill("which sizes are out");
  await box(page).press("Enter");
  await expect(page).toHaveURL("/ask");
  await expect(newest(page)).toContainText("at least one size out");
  await expect(turns).toHaveCount(1);
});
