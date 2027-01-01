import { expect, type Locator, type Page } from "@playwright/test";
import { messageIdsFor, signInLinkIn, waitForNewMessage } from "./mailbox";

/** Where the demo owner's saved session goes. Gitignored: it is a real key. */
export const OWNER_SESSION = "tests/e2e/.auth/owner.json";

/** The same for the owner of the second store. */
export const LAKESHORE_OWNER_SESSION = "tests/e2e/.auth/lakeshore-owner.json";

/** The same for its staff member. */
export const LAKESHORE_STAFF_SESSION = "tests/e2e/.auth/lakeshore-staff.json";

/** Presses the development-only button and waits until Today is open. */
export async function signInAsDemoOwner(page: Page) {
  await page.goto("/login");
  await page.getByRole("button", { name: "Sign in as demo owner" }).click();
  await expect(page).toHaveURL("/today");
}

/** Signs in the way real people do: ask for the email, then follow its link. */
export async function signInByEmail(page: Page, email: string) {
  const before = await messageIdsFor(email);
  await page.goto("/login");
  await page.getByLabel("Email", { exact: true }).fill(email);
  await page.getByRole("button", { name: "Email me a sign-in link" }).click();
  const message = await waitForNewMessage(email, before);
  await page.goto(signInLinkIn(message.HTML));
  await expect(page).toHaveURL("/today");
}

/**
 * Does something that should make `target` appear, such as pressing a button.
 * A button does nothing until React has started in the browser, so this tries
 * again if the first press came too early.
 */
export async function openWith(press: () => Promise<void>, target: Locator) {
  await expect(async () => {
    if (!(await target.isVisible())) await press();
    await expect(target).toBeVisible({ timeout: 1000 });
  }).toPass();
}
