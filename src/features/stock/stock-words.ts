/** The words on the Stock page. The numbers in them come from `stock.ts`. */
import type { StyleCategory } from "@/lib/domain/catalog-enums";
import { countOf } from "@/lib/domain/recommendation-words";
import {
  isCountedInPairs,
  type StockFacts,
  type StockFilter,
} from "@/lib/domain/stock";
import { daysBetween } from "@/lib/time/calendar-day";

// `Record` makes TypeScript refuse a category that has no name here.
export const categoryNames: Record<StyleCategory, string> = {
  sneakers: "Sneakers",
  running: "Running",
  boots: "Boots",
  sandals: "Sandals",
  kids: "Kids",
  accessories: "Accessories",
  apparel: "Apparel",
};

export const filterNames: Record<StockFilter, string> = {
  all: "All",
  sizes_out: "Sizes out",
  slow: "Slow",
  overstocked: "Overstocked",
};

const wholeNumber = new Intl.NumberFormat("en-US");

/** "1,240 pairs", or "1 item" for a shoe care kit. */
export function unitWords(count: number, category: StyleCategory): string {
  return countOfMany(count, isCountedInPairs(category) ? "pair" : "item");
}

/** `countOf` with a comma in the thousands. */
export function countOfMany(count: number, one: string): string {
  return `${wholeNumber.format(count)} ${count === 1 ? one : `${one}s`}`;
}

/** How long the stock lasts, or why nobody can say. */
export function lastsWords(
  facts: Pick<StockFacts, "isSoldOut" | "isNew" | "weeksOfStock">,
  lastSoldOn: string | null,
  today: string,
): string {
  const { isSoldOut, isNew, weeksOfStock } = facts;
  if (isSoldOut) return "None left";
  if (weeksOfStock !== null) {
    if (weeksOfStock < 1) return "Under a week of stock";
    return `${weeksOfStock} ${weeksOfStock === 1 ? "week" : "weeks"} of stock`;
  }
  if (isNew) return "Too new to say how long it lasts";
  if (lastSoldOn === null) return "No sale yet";
  const days = daysBetween(lastSoldOn, today);
  return days < 1
    ? "First sale in weeks today"
    : `No sale in ${countOf(days, "day")}`;
}

/** The word on the chip of a row. */
export function statusWords({
  status,
  sizesOut,
}: Pick<StockFacts, "status" | "sizesOut">): string {
  switch (status) {
    case "sold_out":
      return "Sold out";
    case "slow":
      return "Slow";
    case "overstocked":
      return "Overstocked";
    case "sizes_out":
      return `${countOf(sizesOut.length, "size")} out`;
    case "in_stock":
      return "In stock";
  }
}
