import { expect, test, type Page } from "@playwright/test";
import { demoAccounts, demoStores } from "../../src/lib/demo/accounts";
import { openWith, signInAsDemoOwner, signInByEmail } from "./helpers";

// These tests sign out, which ends the session for good. So each one starts
// signed out and makes a session of its own, never the one the others share.
test.use({ storageState: { cookies: [], origins: [] } });

const { northsideOwner, lakeshoreOwner } = demoAccounts;

const accountButton = (page: Page, name: string = northsideOwner.fullName) =>
  page.getByRole("banner").getByRole("button", {
    name: `Account menu, ${name}`,
  });
const menu = (page: Page) => page.getByRole("menu");
const signOutItem = (page: Page) =>
  menu(page).getByRole("menuitem", { name: "Sign out", exact: true });

const openMenu = (page: Page) =>
  openWith(() => accountButton(page).click(), menu(page));

async function expectLoginPage(page: Page) {
  await expect(page).toHaveURL("/login");
  await expect(
    page.getByRole("heading", { level: 1, name: "Sign in to Jambo" }),
  ).toBeVisible();
  // Nothing of the signed-in frame is left on screen.
  await expect(page.getByRole("banner")).toBeHidden();
  await expect(menu(page)).toHaveCount(0);
}

test("signing out goes to the login page, and Back does not undo it", async ({
  page,
}) => {
  await signInAsDemoOwner(page);
  // A second page, so there is a signed-in page to go back to.
  await page
    .getByRole("navigation", { name: "Main" })
    .getByRole("link", { name: "Schedule" })
    .click();
  await expect(page).toHaveURL("/schedule");

  await openMenu(page);
  await signOutItem(page).click();
  await expectLoginPage(page);

  await page.goBack();
  await expectLoginPage(page);

  await page.goto("/today");
  await expectLoginPage(page);
});

test("the account menu works with the keyboard alone", async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await signInAsDemoOwner(page);
  const button = accountButton(page);
  await expect(button).toBeVisible();

  // Skip link, wordmark, then the account button.
  await page.goto("/today");
  await expect(button).toBeVisible();
  for (let press = 0; press < 3; press++) await page.keyboard.press("Tab");
  await expect(button).toBeFocused();
  await expect(button).not.toHaveCSS("outline-style", "none");
  await expect(button).toHaveCSS("outline-width", "2px");
  await expect(button).toHaveAttribute("aria-haspopup", "menu");
  await expect(button).toHaveAttribute("aria-expanded", "false");

  for (const key of ["Enter", "Space", "ArrowDown"]) {
    await openWith(() => page.keyboard.press(key), menu(page));
    await expect(button).toHaveAttribute("aria-expanded", "true");
    await expect(menu(page).getByText(northsideOwner.email)).toBeVisible();

    await expect(signOutItem(page)).toBeFocused();
    await expect(signOutItem(page)).not.toHaveCSS("outline-style", "none");
    await expect(signOutItem(page)).toHaveCSS("outline-width", "2px");
    // It is the only item, so the arrow keys come back round to it.
    await page.keyboard.press("ArrowDown");
    await expect(signOutItem(page)).toBeFocused();

    await page.keyboard.press("Escape");
    await expect(menu(page)).toBeHidden();
    await expect(button).toBeFocused();
  }

  await openWith(() => page.keyboard.press("Enter"), menu(page));
  await expect(signOutItem(page)).toBeFocused();
  await page.keyboard.press("Enter");
  await expectLoginPage(page);
});

test("on a phone the initials open the menu, and Sign out works", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await signInAsDemoOwner(page);
  const button = accountButton(page);
  await expect(button.getByText("MO", { exact: true })).toBeVisible();
  // There is no room for the name. Only a screen reader gets it here.
  await expect(
    button.locator("span:not(.sr-only)", { hasText: northsideOwner.fullName }),
  ).toBeHidden();

  await openMenu(page);
  await expect(menu(page).getByText(northsideOwner.fullName)).toBeVisible();
  await expect(menu(page).getByText(northsideOwner.email)).toBeVisible();
  await expect(menu(page)).toBeInViewport({ ratio: 1 });
  await signOutItem(page).click();
  await expectLoginPage(page);
});

test("the owner of another store sees her own store and nothing of Northside", async ({
  page,
}) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await signInByEmail(page, lakeshoreOwner.email);

  const topBar = page.getByRole("banner");
  await expect(topBar.getByText(demoStores.lakeshore.name)).toBeVisible();
  await expect(accountButton(page, lakeshoreOwner.fullName)).toBeVisible();
  await expect(
    page.getByRole("heading", { level: 1, name: /^Good .+, Noor\.$/ }),
  ).toBeVisible();

  // Her store is past day 7. Everything has loaded by now, so a missing card
  // is really missing and not just late.
  await expect(page.getByText(/Calibration/)).toHaveCount(0);

  // The whole document, so also what was sent but is not showing.
  const html = await page.content();
  expect(html).toContain(demoStores.lakeshore.name);
  expect(html).not.toMatch(/northside|maya|okonkwo/i);
});

test("a forged store cookie does not open somebody else's store", async ({
  page,
  context,
}) => {
  await signInAsDemoOwner(page);
  await context.addCookies([
    {
      name: "jambo_store",
      value: demoStores.lakeshore.storeId,
      url: "http://localhost:3000",
    },
  ]);
  await page.goto("/today");
  await expect(accountButton(page)).toBeVisible();
  const html = await page.content();
  expect(html).toContain(demoStores.northside.name);
  expect(html).not.toContain(demoStores.lakeshore.name);
});

test("Sign out still lands on the login page when the session is already gone", async ({
  page,
  context,
}) => {
  await signInAsDemoOwner(page);
  await openMenu(page);
  // As if the person signed out in another tab.
  await context.clearCookies();
  await signOutItem(page).click();
  await expectLoginPage(page);

  // With no cookies left to remove, only `refresh()` in the signOut action
  // makes the browser forget the pages it kept for the Back button.
  await page.goBack();
  await expectLoginPage(page);
});
