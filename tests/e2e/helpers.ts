import { expect, type Page } from "@playwright/test";

/** Where the demo owner's saved session goes. Gitignored: it is a real key. */
export const OWNER_SESSION = "tests/e2e/.auth/owner.json";

/** Presses the development-only button and waits until Today is open. */
export async function signInAsDemoOwner(page: Page) {
  await page.goto("/login");
  await page.getByRole("button", { name: "Sign in as demo owner" }).click();
  await expect(page).toHaveURL("/today");
}
