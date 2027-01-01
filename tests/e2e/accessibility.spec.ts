import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";
import { navSections } from "../../src/features/shell/nav-items";

/**
 * An automated accessibility scan of every page in the sidebar. It finds
 * missing names, poor contrast and wrong roles. It cannot tell whether a page
 * makes sense with the keyboard: the tests of each page do that.
 *
 * This only looks, so it can run beside the other tests.
 */

const pages = navSections.flatMap(({ items }) => items);

/** What axe calls serious or critical, in words that say where to look. */
async function seriousProblems(page: Page) {
  const { violations } = await new AxeBuilder({ page })
    // The round button that Next.js adds in development is not ours.
    .exclude("nextjs-portal")
    .analyze();
  return violations
    .filter(({ impact }) => impact === "serious" || impact === "critical")
    .map(
      ({ id, nodes }) =>
        `${id}: ${nodes.map(({ target }) => target.join(" ")).join(" | ")}`,
    );
}

for (const { name, size } of [
  { name: "a laptop", size: { width: 1440, height: 1000 } },
  { name: "a phone", size: { width: 390, height: 844 } },
]) {
  test.describe(`on ${name}`, () => {
    test.use({ viewport: size });

    for (const { label, href } of pages) {
      test(`${label} has no serious accessibility problem`, async ({
        page,
      }) => {
        await page.goto(href);
        // The page itself is there, and not the grey bars that hold its place.
        await expect(
          page.getByRole("main").getByRole("heading", { level: 1 }),
        ).toBeVisible();
        await expect(page.locator('[aria-busy="true"]')).toHaveCount(0);
        // A page that failed has a heading too, and nothing worth scanning.
        await expect(page.getByRole("main")).not.toContainText(
          /couldn't load|something went wrong/i,
        );
        await page.waitForLoadState("networkidle");
        expect(await seriousProblems(page)).toEqual([]);
      });
    }
  });
}
