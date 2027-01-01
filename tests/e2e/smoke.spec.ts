import { expect, test } from "@playwright/test";

test("the home address opens Today", async ({ page }) => {
  await page.goto("/");
  await expect(page).toHaveURL("/today");
  await expect(page).toHaveTitle("Today · Jambo");
  await expect(
    page.getByRole("heading", { level: 1, name: /^Good .+, Maya\.$/ }),
  ).toBeVisible();
});
