import { expect, test, type Locator, type Page } from "@playwright/test";
import { openWith } from "./helpers";

/** The sidebar, top to bottom. */
const navLinks = [
  { name: "Today", href: "/today" },
  { name: "Ask Jambo", href: "/ask" },
  { name: "Stock and sizes", href: "/stock" },
  { name: "Missed demand", href: "/missed-demand" },
  { name: "Purchasing", href: "/purchasing" },
  { name: "Profit and loss", href: "/profit-and-loss" },
  { name: "Suppliers", href: "/suppliers" },
  { name: "Schedule", href: "/schedule" },
];

const comingSoonPages = [
  { heading: "Ask Jambo", href: "/ask" },
  { heading: "Stock and sizes", href: "/stock" },
  { heading: "Missed demand", href: "/missed-demand" },
  { heading: "Purchasing", href: "/purchasing" },
  { heading: "Profit and loss", href: "/profit-and-loss" },
  { heading: "Suppliers", href: "/suppliers" },
];

const mainNav = (scope: Page | Locator) =>
  scope.getByRole("navigation", { name: "Main" });

async function expectAllNavLinks(nav: Locator) {
  const links = nav.getByRole("link");
  await expect(links).toHaveCount(navLinks.length);
  for (const [index, { name, href }] of navLinks.entries()) {
    await expect(links.nth(index)).toHaveAccessibleName(name);
    await expect(links.nth(index)).toHaveAttribute("href", href);
  }
}

test.describe("on a wide screen", () => {
  test.use({ viewport: { width: 1440, height: 900 } });

  test("the sidebar has the eight links", async ({ page }) => {
    await page.goto("/today");
    await expectAllNavLinks(mainNav(page));
  });

  test("only the open page is marked as current", async ({ page }) => {
    await page.goto("/today");
    const current = mainNav(page).locator('[aria-current="page"]');
    await expect(current).toHaveCount(1);
    await expect(current).toHaveAttribute("href", "/today");

    await mainNav(page).getByRole("link", { name: "Schedule" }).click();
    await expect(page).toHaveURL("/schedule");
    await expect(
      page.getByRole("heading", { level: 1, name: "Schedule" }),
    ).toBeVisible();
    await expect(current).toHaveCount(1);
    await expect(current).toHaveAttribute("href", "/schedule");
  });

  test("the top bar shows the store, the demo label and the user, from the database", async ({
    page,
  }) => {
    await page.goto("/today");
    const topBar = page.getByRole("banner");
    await expect(topBar.getByText("Northside Shoes")).toBeVisible();
    await expect(topBar.getByText("Store 1")).toBeVisible();
    await expect(topBar.getByText("Demo data")).toBeVisible();
    await expect(topBar.getByText("Maya Okonkwo")).toBeVisible();
    await expect(topBar.getByText("MO", { exact: true })).toBeVisible();
    // The name and initials are one button.
    await expect(
      topBar.getByRole("button", { name: "Account menu, Maya Okonkwo" }),
    ).toHaveText("Maya OkonkwoMO");
    await expect(
      topBar.getByRole("button", { name: "Open menu" }),
    ).toBeHidden();
  });

  test("the calibration card shows the day", async ({ page }) => {
    await page.goto("/today");
    await expect(page.getByText("Calibration, day 5 of 7")).toBeVisible();
    await expect(
      page.getByRole("progressbar", { name: "Calibration progress" }),
    ).toHaveAttribute("aria-valuenow", "5");
  });

  for (const { heading, href } of comingSoonPages) {
    test(`${href} says it is coming soon`, async ({ page }) => {
      await page.goto(href);
      await expect(page).toHaveTitle(`${heading} · Jambo`);
      const main = page.getByRole("main");
      await expect(
        main.getByRole("heading", { level: 1, name: heading }),
      ).toBeVisible();
      await expect(main.getByText("Coming soon")).toBeVisible();
    });
  }

  test("Tab goes skip link, wordmark, account menu, then the sidebar in order", async ({
    page,
  }) => {
    await page.goto("/today");
    const accountButton = page.getByRole("button", { name: /^Account menu/ });
    // It arrives a moment after the frame. Tabbing before then would skip it.
    await expect(accountButton).toBeVisible();
    const stops = [
      page.getByRole("link", { name: "Skip to content" }),
      page.getByRole("banner").getByRole("link", { name: "jambo" }),
      accountButton,
      ...navLinks.map(({ name }) =>
        mainNav(page).getByRole("link", { name, exact: true }),
      ),
    ];

    for (const stop of stops) {
      await page.keyboard.press("Tab");
      await expect(stop).toBeFocused();
      await expect(stop).toBeInViewport();
      await expect(stop).not.toHaveCSS("outline-style", "none");
      await expect(stop).toHaveCSS("outline-width", "2px");
    }
  });

  test("the skip link moves the keyboard to the content", async ({ page }) => {
    await page.goto("/today");
    await page.keyboard.press("Tab");
    await page.keyboard.press("Enter");
    await expect(page.getByRole("main")).toBeFocused();
  });
});

test.describe("on a phone", () => {
  test.use({ viewport: { width: 390, height: 844 } });

  const menuButton = (page: Page) =>
    page.getByRole("button", { name: "Open menu" });
  const drawer = (page: Page) => page.getByRole("dialog", { name: "Menu" });

  const openDrawer = (page: Page) =>
    openWith(() => menuButton(page).click(), drawer(page));

  test("the sidebar is replaced by a drawer with the same links", async ({
    page,
  }) => {
    await page.goto("/today");
    await expect(mainNav(page)).toBeHidden();

    await openDrawer(page);
    await expectAllNavLinks(mainNav(drawer(page)));
    await expect(drawer(page).getByText("Northside Shoes")).toBeVisible();
    await expect(drawer(page).getByText("Maya Okonkwo")).toBeVisible();
    await expect(
      drawer(page).getByText("Calibration, day 5 of 7"),
    ).toBeVisible();
  });

  test("Escape closes the drawer and returns to the menu button", async ({
    page,
  }) => {
    await page.goto("/today");
    await openDrawer(page);
    await page.keyboard.press("Escape");
    await expect(drawer(page)).toBeHidden();
    await expect(menuButton(page)).toBeFocused();
  });

  test("following a link opens the page and closes the drawer", async ({
    page,
  }) => {
    await page.goto("/today");
    await openDrawer(page);
    await drawer(page).getByRole("link", { name: "Suppliers" }).click();
    await expect(page).toHaveURL("/suppliers");
    await expect(drawer(page)).toBeHidden();
    await expect(
      page.getByRole("heading", { level: 1, name: "Suppliers" }),
    ).toBeVisible();
  });

  test("the link to the open page also closes the drawer", async ({ page }) => {
    await page.goto("/today");
    await openDrawer(page);
    await drawer(page).getByRole("link", { name: "Today" }).click();
    await expect(drawer(page)).toBeHidden();
  });

  test("the browser's Back button closes the drawer", async ({ page }) => {
    await page.goto("/today");
    await openDrawer(page);
    await drawer(page).getByRole("link", { name: "Schedule" }).click();
    await expect(page).toHaveURL("/schedule");
    await expect(drawer(page)).toBeHidden();

    await openDrawer(page);
    await page.goBack();
    await expect(page).toHaveURL("/today");
    await expect(drawer(page)).toBeHidden();
  });

  for (const path of ["/today", "/profit-and-loss"]) {
    test(`${path} does not scroll sideways`, async ({ page }) => {
      await page.goto(path);
      await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
      const overflow = await page.evaluate(
        () =>
          document.documentElement.scrollWidth -
          document.documentElement.clientWidth,
      );
      expect(overflow).toBeLessThanOrEqual(0);
    });
  }
});
