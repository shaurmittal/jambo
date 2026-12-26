import { test as setup } from "@playwright/test";
import { demoAccounts } from "../../src/lib/demo/accounts";
import {
  LAKESHORE_OWNER_SESSION,
  OWNER_SESSION,
  signInAsDemoOwner,
  signInByEmail,
} from "./helpers";

setup("sign in as the demo owner", async ({ page }) => {
  await signInAsDemoOwner(page);
  await page.context().storageState({ path: OWNER_SESSION });
});

// A new sign-in email makes the one before it stop working. Doing this here, on
// its own, keeps it apart from the test that signs the same owner in.
setup("sign in as the owner of the second store", async ({ page }) => {
  await signInByEmail(page, demoAccounts.lakeshoreOwner.email);
  await page.context().storageState({ path: LAKESHORE_OWNER_SESSION });
});
