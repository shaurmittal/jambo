import { expect, test, type Page } from "@playwright/test";
import { demoAccounts } from "../../src/lib/demo/accounts";
import { signInAsDemoOwner } from "./helpers";
import { messageIdsFor, signInLinkIn, waitForNewMessage } from "./mailbox";

// Start signed out. Playwright gives every test its own browser context, so
// signing in here never touches the session the other files share.
test.use({ storageState: { cookies: [], origins: [] } });

const emailInput = (page: Page) => page.getByLabel("Email", { exact: true });
const submitButton = (page: Page) =>
  page.getByRole("button", { name: "Email me a sign-in link" });
const demoButton = (page: Page) =>
  page.getByRole("button", { name: "Sign in as demo owner" });

async function askForLink(page: Page, email: string) {
  await page.goto("/login");
  await emailInput(page).fill(email);
  await submitButton(page).click();
}

/**
 * The one answer everybody gets. Known and unknown addresses are both checked
 * against this, so the two can never drift apart.
 */
async function expectLinkSentMessage(page: Page, email: string) {
  const heading = page.getByRole("heading", { name: "Check your email" });
  await expect(heading).toBeFocused();
  await expect(heading).toHaveAccessibleDescription(
    `If ${email} has a Jambo account, a sign-in link is on its way. It works once and expires in an hour. Nothing arrived? Check the spelling and your spam folder.`,
  );
  await expect(emailInput(page)).toHaveCount(0);
  await expect(page.getByRole("alert").filter({ hasText: /\S/ })).toHaveCount(
    0,
  );
}

for (const path of ["/today", "/", "/suppliers"]) {
  test(`a signed-out visitor to ${path} lands on the login page`, async ({
    page,
  }) => {
    await page.goto(path);
    await expect(page).toHaveURL("/login");
    await expect(page).toHaveTitle("Sign in · Jambo");
    await expect(
      page.getByRole("heading", { level: 1, name: "Sign in to Jambo" }),
    ).toBeVisible();
  });
}

test("the demo button signs in and opens Today", async ({ page }) => {
  await signInAsDemoOwner(page);
  await expect(
    page.getByRole("heading", { level: 1, name: /^Good .+, Maya\.$/ }),
  ).toBeVisible();
});

test("a signed-in visitor to the login page lands on Today", async ({
  page,
}) => {
  await signInAsDemoOwner(page);
  await page.goto("/login");
  await expect(page).toHaveURL("/today");
});

test("the emailed link signs in once, and only once", async ({
  page,
  browser,
}) => {
  const { email } = demoAccounts.northsideOwner;
  const before = await messageIdsFor(email);

  await askForLink(page, email);
  await expectLinkSentMessage(page, email);

  const message = await waitForNewMessage(email, before);
  expect(message.Subject).toBe("Your Jambo sign-in link");
  const link = signInLinkIn(message.HTML);

  await page.goto(link);
  await expect(page).toHaveURL("/today");
  // Still signed in after a reload, so the session really was saved.
  await page.reload();
  await expect(page).toHaveURL("/today");

  // The same link in another browser, which has no session of its own.
  const otherBrowser = await browser.newContext({
    storageState: { cookies: [], origins: [] },
  });
  const otherPage = await otherBrowser.newPage();
  await otherPage.goto(link);
  await expect(otherPage).toHaveURL("/login?error=link");
  await expect(
    otherPage.getByText(
      "That sign-in link has expired or was already used. Enter your email to get a new one.",
    ),
  ).toBeVisible();
  await otherBrowser.close();
});

test("an unknown address gets the same answer, but no email", async ({
  page,
}) => {
  const email = `nobody-${Date.now()}@example.com`;
  await askForLink(page, email);
  await expectLinkSentMessage(page, email);

  // Give an email that should not exist time to turn up.
  await page.waitForTimeout(1500);
  expect(await messageIdsFor(email)).toEqual([]);

  await page.goto("/today");
  await expect(page).toHaveURL("/login");
});

test("a mistyped address is explained next to the field", async ({ page }) => {
  await askForLink(page, "maya@");
  const input = emailInput(page);
  await expect(input).toHaveAttribute("aria-invalid", "true");
  await expect(input).toHaveAccessibleDescription(
    "Enter an email address like name@example.com.",
  );
  await expect(input).toBeFocused();
  await expect(input).toHaveValue("maya@");
});

test("'Use a different email' brings back an empty form", async ({ page }) => {
  await askForLink(page, `nobody-${Date.now()}@example.com`);
  await page.getByRole("button", { name: "Use a different email" }).click();
  await expect(emailInput(page)).toBeFocused();
  await expect(emailInput(page)).toHaveValue("");
});

test("the login page works with the keyboard alone", async ({ page }) => {
  await page.goto("/login");
  // Finding each one by its role and name also proves that it has a name.
  for (const stop of [
    page.getByRole("textbox", { name: "Email" }),
    submitButton(page),
    demoButton(page),
  ]) {
    await page.keyboard.press("Tab");
    await expect(stop).toBeFocused();
    await expect(stop).not.toHaveCSS("outline-style", "none");
    await expect(stop).toHaveCSS("outline-width", "2px");
  }

  const email = `nobody-${Date.now()}@example.com`;
  await emailInput(page).focus();
  await page.keyboard.type(email);
  await page.keyboard.press("Enter");
  await expectLinkSentMessage(page, email);
});

for (const width of [390, 1440]) {
  test(`the login page does not scroll sideways at ${width}px`, async ({
    page,
  }) => {
    await page.setViewportSize({ width, height: 844 });
    await page.goto("/login?error=link");
    await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
    const overflow = await page.evaluate(
      () =>
        document.documentElement.scrollWidth -
        document.documentElement.clientWidth,
    );
    expect(overflow).toBeLessThanOrEqual(0);
  });
}
