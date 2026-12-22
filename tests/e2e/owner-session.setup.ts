import { test as setup } from "@playwright/test";
import { OWNER_SESSION, signInAsDemoOwner } from "./helpers";

setup("sign in as the demo owner", async ({ page }) => {
  await signInAsDemoOwner(page);
  await page.context().storageState({ path: OWNER_SESSION });
});
