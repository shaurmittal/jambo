import { expect, test } from "@playwright/test";
import { formatWeekRangeLong } from "../../src/lib/time/format";
import { grid, openWeek } from "./schedule-page";
import { seededWeeks } from "./weeks";

test("the seeded week prints on one landscape page, with names and times and no pay", async ({
  page,
  headless,
}) => {
  test.skip(!headless, "Only a browser without a window can make a PDF.");
  await openWeek(page, seededWeeks.this);
  await page.emulateMedia({ media: "print" });

  const paper = page.getByRole("table", {
    name: `Printed schedule for ${formatWeekRangeLong(seededWeeks.this)}`,
  });
  await expect(paper).toBeVisible();
  await expect(grid(page)).toBeHidden();
  await expect(page.getByRole("button")).toHaveCount(0);

  // Everything that comes out on paper, with plain spaces.
  const words = (await page.locator("body").innerText()).replace(/\s+/g, " ");
  expect(words).toContain("Northside Shoes");
  expect(words).toContain("Demo data");
  expect(words).toContain("Posted to the team");
  for (const name of [
    "Priya Shah",
    "Diego Ramirez",
    "Marcus Bell",
    "Sam Carter",
    "Lena Novak",
    "Aisha Khan",
  ]) {
    expect(words).toContain(name);
  }
  expect(words).toContain("10 AM – 6 PM");
  expect(words).toContain("4 – 8 PM");
  expect(words).not.toContain("$");

  const pages = pagesOf(await page.pdf({ preferCSSPageSize: true }));
  expect(pages).toHaveLength(1);
  expect(pages[0].width).toBeGreaterThan(pages[0].height);
});

/**
 * The size of every page of a PDF, in points. A PDF is text with packed parts
 * in between, and Chromium writes the list of pages as text.
 */
function pagesOf(pdf: Buffer) {
  const text = pdf.toString("latin1");
  const pages = text.match(/\/Type\s*\/Page\b(?!s)/g) ?? [];
  const boxes = [
    ...text.matchAll(/\/MediaBox\s*\[\s*0\s+0\s+([\d.]+)\s+([\d.]+)\s*\]/g),
  ];
  // One size for each page, or this is not reading the file correctly.
  expect(boxes).toHaveLength(pages.length);
  return boxes.map(([, width, height]) => ({
    width: Number(width),
    height: Number(height),
  }));
}
