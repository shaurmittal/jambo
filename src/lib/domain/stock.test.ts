import { describe, expect, test } from "vitest";
import { addDays } from "@/lib/time/calendar-day";
import {
  chooseStock,
  isCountedInPairs,
  OVERSTOCKED_WEEKS,
  readStockAddress,
  SLOW_AFTER_DAYS,
  stockFacts,
  stockHref,
  stockTotals,
  unitMarginPct,
  type StockStyle,
} from "./stock";

const TODAY = "2027-01-02";
const daysAgo = (days: number) => addDays(TODAY, -days);

/** `sizes` is the size, what is on hand, and what sold in 28 days. */
function style(
  name: string,
  sizes: [string, number, number][],
  more: Partial<StockStyle> = {},
): StockStyle {
  return {
    id: name,
    name,
    supplier: "Nike",
    category: "sneakers",
    priceCents: 150_00,
    unitCostCents: 90_00,
    firstStockedOn: daysAgo(200),
    lastSoldOn: daysAgo(1),
    sizes: sizes.map(([size, onHand, soldLast28Days]) => ({
      size,
      onHand,
      soldLast28Days,
    })),
    ...more,
  };
}

const facts = (...args: Parameters<typeof style>) =>
  stockFacts(style(...args), TODAY);

describe("stockFacts", () => {
  test("adds up the sizes, and values them at cost", () => {
    expect(
      facts("Air Max", [
        ["8", 1, 1],
        ["9", 0, 5],
        ["9.5", 0, 5],
        ["11", 2, 5],
      ]),
    ).toEqual({
      onHand: 3,
      soldLast28Days: 16,
      costCents: 270_00,
      // 4 a week, and 3 left.
      weeksOfStock: 0.8,
      sizesOut: ["9", "9.5"],
      isSoldOut: false,
      isSlow: false,
      isOverstocked: false,
      isNew: false,
      status: "sizes_out",
    });
  });

  test("a style with every size is in stock", () => {
    expect(facts("Full", [["9", 4, 4]])).toMatchObject({
      weeksOfStock: 4,
      sizesOut: [],
      status: "in_stock",
    });
  });

  test("slow is stock on hand and no sale in more than 28 days", () => {
    const lastSold = (days: number) =>
      facts("Boots", [["9", 5, 0]], { lastSoldOn: daysAgo(days) });
    expect(lastSold(SLOW_AFTER_DAYS + 1)).toMatchObject({
      isSlow: true,
      status: "slow",
      weeksOfStock: null,
    });
    // The 28 days end yesterday, so the 28th day back is the first of them.
    expect(lastSold(SLOW_AFTER_DAYS).isSlow).toBe(false);
    // Sold for the first time in months, this morning.
    expect(lastSold(0).isSlow).toBe(false);
  });

  test("a style that is sold out is never slow", () => {
    expect(
      facts("Gone", [["9", 0, 0]], { lastSoldOn: daysAgo(90) }),
    ).toMatchObject({ isSlow: false, isSoldOut: true, status: "sold_out" });
  });

  test("a style that never sold counts from the day it came in", () => {
    const came = (days: number) =>
      facts("New", [["9", 5, 0]], {
        firstStockedOn: daysAgo(days),
        lastSoldOn: null,
      });
    expect(came(5)).toMatchObject({ isSlow: false, isNew: true });
    expect(came(60)).toMatchObject({ isSlow: true, isNew: false });
  });

  test("overstocked is more than 26 weeks, not 26", () => {
    const weeks = (onHand: number) => facts("Vans", [["9", onHand, 4]]);
    expect(weeks(OVERSTOCKED_WEEKS)).toMatchObject({
      weeksOfStock: 26,
      isOverstocked: false,
    });
    expect(weeks(OVERSTOCKED_WEEKS + 1)).toMatchObject({
      weeksOfStock: 27,
      isOverstocked: true,
      status: "overstocked",
    });
  });

  test("the pace of a style that came last week is not known yet", () => {
    expect(
      facts("New", [["9", 100, 2]], { firstStockedOn: daysAgo(7) }),
    ).toMatchObject({ weeksOfStock: null, isOverstocked: false, isNew: true });
  });

  test("the status is the first that is true", () => {
    expect(
      facts(
        "Slow with holes",
        [
          ["8", 0, 0],
          ["9", 5, 0],
        ],
        { lastSoldOn: daysAgo(40) },
      ),
    ).toMatchObject({ status: "slow", sizesOut: ["8"] });
  });

  test("a style without sizes is sold out and breaks nothing", () => {
    expect(facts("Empty", [])).toMatchObject({ onHand: 0, status: "sold_out" });
  });
});

describe("stockTotals", () => {
  test("keeps pairs apart from other items, and money is all of it", () => {
    const styles = [
      style("Air Max", [
        ["8", 3, 4],
        ["9", 0, 4],
      ]),
      style("Gone", [["9", 0, 2]]),
      style("Boots", [["9", 10, 0]], {
        unitCostCents: 62_00,
        lastSoldOn: daysAgo(41),
      }),
      style("Socks", [["M", 20, 30]], {
        category: "accessories",
        unitCostCents: 7_00,
      }),
    ];
    expect(stockTotals(styles, TODAY)).toEqual({
      styles: 4,
      pairs: 13,
      otherItems: 20,
      costCents: 270_00 + 620_00 + 140_00,
      stylesWithSizeOut: 2,
      stylesSoldOut: 1,
      slowStyles: 1,
      slowCostCents: 620_00,
    });
  });

  test("an empty store is all zeros", () => {
    expect(stockTotals([], TODAY)).toMatchObject({ styles: 0, costCents: 0 });
  });
});

describe("chooseStock", () => {
  const styles = [
    style("Plenty", [["9", 40, 4]]),
    style("Slow boots", [["9", 2, 0]], {
      category: "boots",
      supplier: "Heartland",
      lastSoldOn: daysAgo(40),
    }),
    style("Slow sandals", [["9", 9, 0]], { lastSoldOn: daysAgo(60) }),
    style("Running out", [["9", 1, 8]]),
    style("Gone", [["9", 0, 3]]),
  ];
  const all = { query: "", show: "all", category: null } as const;
  const names = (choice: Partial<Parameters<typeof chooseStock>[1]>) =>
    chooseStock(styles, { ...all, ...choice }, TODAY).map(({ name }) => name);

  test("what runs out first is first, and what does not sell last", () => {
    expect(names({})).toEqual([
      "Gone",
      "Running out",
      "Plenty",
      "Slow boots",
      "Slow sandals",
    ]);
  });

  test("stuck stock is ordered by the money in it", () => {
    expect(names({ show: "slow" })).toEqual(["Slow sandals", "Slow boots"]);
  });

  test("each filter goes by what is true of the style", () => {
    expect(names({ show: "sizes_out" })).toEqual(["Gone"]);
    expect(names({ show: "overstocked" })).toEqual(["Plenty"]);
    expect(names({ category: "boots" })).toEqual(["Slow boots"]);
    expect(names({ category: "boots", show: "overstocked" })).toEqual([]);
  });

  test("searches the name and the supplier, in any order and case", () => {
    expect(names({ query: "  SLOW " })).toHaveLength(2);
    expect(names({ query: "heartland boots" })).toEqual(["Slow boots"]);
    expect(names({ query: "zzz" })).toEqual([]);
  });
});

test("the margin is a percent of the price", () => {
  expect(unitMarginPct(150_00, 90_00)).toBe(40);
  expect(unitMarginPct(100_00, 52_00)).toBe(48);
  expect(unitMarginPct(90_00, 47_00)).toBe(47.8);
  expect(unitMarginPct(0, 5_00)).toBeNull();
});

test("only shoes are counted in pairs", () => {
  expect(isCountedInPairs("kids")).toBe(true);
  expect(isCountedInPairs("sandals")).toBe(true);
  expect(isCountedInPairs("accessories")).toBe(false);
  expect(isCountedInPairs("apparel")).toBe(false);
});

describe("the address", () => {
  test("goes there and back", () => {
    const choice = {
      query: "air max & co",
      show: "slow",
      category: "boots",
      styleId: "abc",
    } as const;
    const href = stockHref(choice);
    expect(readStockAddress(new URL(href, "http://x").searchParams)).toEqual(
      choice,
    );
  });

  test("leaves out what is not chosen", () => {
    expect(stockHref({})).toBe("/stock");
    expect(stockHref({ show: "all", query: "", category: null })).toBe(
      "/stock",
    );
    expect(stockHref({ styleId: "abc" })).toBe("/stock?style=abc");
  });

  test("ignores what it does not know", () => {
    const params = new URLSearchParams("show=purple&category=hats&style=");
    expect(readStockAddress(params)).toEqual({
      query: "",
      show: "all",
      category: null,
      styleId: null,
    });
  });
});
