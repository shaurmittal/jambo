/**
 * What is on the shelf: how much, what it cost, how long it lasts and what is
 * stuck. Everything is worked out from the rows a query hands over, and `today`
 * (the calendar day in the store) is passed in.
 *
 * The Stock page, and any other page that shows one of these numbers, calls
 * these functions, so the same number is never worked out twice.
 */
import { daysBetween } from "../time/calendar-day.ts";
import { styleCategories, type StyleCategory } from "./catalog-enums.ts";
import { unitNoun } from "./purchasing.ts";

// ---------------------------------------------------------------------------
// The limits
// ---------------------------------------------------------------------------

/** The days `sold_last_28_days` covers. The database decides this, not us. */
export const RECENT_DAYS = 28;

/**
 * OUR LIMIT, a first guess and not an industry rule: stock without a sale for
 * this many days is "slow".
 */
export const SLOW_AFTER_DAYS = 28;

/**
 * OUR LIMIT, a first guess: more than this many weeks of stock is
 * "overstocked". It is half a year, which is about two selling seasons.
 */
export const OVERSTOCKED_WEEKS = 26;

// ---------------------------------------------------------------------------
// What goes in
// ---------------------------------------------------------------------------

export type StockSize = {
  /** As printed on the box: "9.5", "2Y", "One size". */
  size: string;
  onHand: number;
  /** Up to and including yesterday. */
  soldLast28Days: number;
};

/** One product, with its sizes in order, smallest first. */
export type StockStyle = {
  id: string;
  name: string;
  supplier: string;
  category: StyleCategory;
  priceCents: number;
  unitCostCents: number;
  /** Calendar days in the store. */
  firstStockedOn: string;
  /** `null`: it has never sold. */
  lastSoldOn: string | null;
  sizes: readonly StockSize[];
};

// ---------------------------------------------------------------------------
// What is true of one style
// ---------------------------------------------------------------------------

/**
 * The one word for where a style stands. More than one can be true at once (a
 * slow style can miss sizes), and then the first in this list is used. The
 * filters go by what is true, not by this word.
 */
export const stockStatuses = [
  "sold_out",
  "slow",
  "overstocked",
  "sizes_out",
  "in_stock",
] as const;
export type StockStatus = (typeof stockStatuses)[number];

export type StockFacts = {
  /** Pairs for shoes, items for anything else: see `isCountedInPairs`. */
  onHand: number;
  soldLast28Days: number;
  /** What the stock on the shelf cost the store. */
  costCents: number;
  /**
   * How long the stock lasts at the pace of the last 28 days, to one decimal.
   * `null` when there is no pace to go by: nothing sold, or the style has been
   * in the store for less than those 28 days.
   */
  weeksOfStock: number | null;
  /** The sizes with nothing left, smallest first. */
  sizesOut: string[];
  isSoldOut: boolean;
  isSlow: boolean;
  isOverstocked: boolean;
  /** In the store for less than 28 days, so too new to judge. */
  isNew: boolean;
  status: StockStatus;
};

/** Shoes are. Socks, sprays and jackets are not. The same rule as on orders. */
export function isCountedInPairs(category: StyleCategory): boolean {
  return unitNoun([{ category }]) === "pair";
}

export function stockFacts(style: StockStyle, today: string): StockFacts {
  const onHand = sumOf(style.sizes, ({ onHand }) => onHand);
  const soldLast28Days = sumOf(
    style.sizes,
    ({ soldLast28Days }) => soldLast28Days,
  );
  const sizesOut = style.sizes
    .filter(({ onHand }) => onHand === 0)
    .map(({ size }) => size);

  const isNew = daysBetween(style.firstStockedOn, today) < RECENT_DAYS;
  const weeksOfStock =
    isNew || soldLast28Days === 0
      ? null
      : // Units, divided by the units sold in one of the four weeks.
        Math.round((onHand * 10 * (RECENT_DAYS / 7)) / soldLast28Days) / 10;

  const isSoldOut = onHand === 0;
  // What arrived last week has not had 28 days to sell, so it is not slow. A
  // sale today is not in the 28-day count yet, but the last day sold is.
  const daysWithoutSale = daysBetween(
    style.lastSoldOn ?? style.firstStockedOn,
    today,
  );
  const isSlow =
    !isSoldOut && soldLast28Days === 0 && daysWithoutSale > SLOW_AFTER_DAYS;
  const isOverstocked =
    weeksOfStock !== null && weeksOfStock > OVERSTOCKED_WEEKS;

  return {
    onHand,
    soldLast28Days,
    costCents: onHand * style.unitCostCents,
    weeksOfStock,
    sizesOut,
    isSoldOut,
    isSlow,
    isOverstocked,
    isNew,
    status: isSoldOut
      ? "sold_out"
      : isSlow
        ? "slow"
        : isOverstocked
          ? "overstocked"
          : sizesOut.length > 0
            ? "sizes_out"
            : "in_stock",
  };
}

/**
 * What is left of the price after the cost, as a percent of the price, to one
 * decimal: 40 for $150 and $90. `null` for a price of zero.
 */
export function unitMarginPct(
  priceCents: number,
  unitCostCents: number,
): number | null {
  if (priceCents === 0) return null;
  return Math.round(((priceCents - unitCostCents) * 1000) / priceCents) / 10;
}

/** What sold in one of the last full weeks. */
export type WeekOfSales = { weekStart: string; units: number };

/** The weekly sales in three numbers. `weeks` is oldest first. */
export function salesSummary(weeks: readonly WeekOfSales[]) {
  const units = weeks.map((week) => week.units);
  return {
    total: units.reduce((sum, count) => sum + count, 0),
    lastWeek: units.at(-1) ?? 0,
    bestWeek: Math.max(0, ...units),
  };
}

// ---------------------------------------------------------------------------
// The whole store
// ---------------------------------------------------------------------------

export type StockTotals = {
  styles: number;
  /** Shoes only. */
  pairs: number;
  /** Everything that is not a pair of shoes. */
  otherItems: number;
  /** At cost, of everything. */
  costCents: number;
  /** Styles with at least one size out, the sold out ones included. */
  stylesWithSizeOut: number;
  stylesSoldOut: number;
  slowStyles: number;
  slowCostCents: number;
};

export function stockTotals(
  styles: readonly StockStyle[],
  today: string,
): StockTotals {
  const all = styles.map((style) => ({
    isPairs: isCountedInPairs(style.category),
    ...stockFacts(style, today),
  }));
  const slow = all.filter(({ isSlow }) => isSlow);
  const onHand = ({ onHand }: StockFacts) => onHand;
  const cost = ({ costCents }: StockFacts) => costCents;
  return {
    styles: all.length,
    pairs: sumOf(
      all.filter(({ isPairs }) => isPairs),
      onHand,
    ),
    otherItems: sumOf(
      all.filter(({ isPairs }) => !isPairs),
      onHand,
    ),
    costCents: sumOf(all, cost),
    stylesWithSizeOut: all.filter(({ sizesOut }) => sizesOut.length > 0).length,
    stylesSoldOut: all.filter(({ isSoldOut }) => isSoldOut).length,
    slowStyles: slow.length,
    slowCostCents: sumOf(slow, cost),
  };
}

// ---------------------------------------------------------------------------
// Searching and filtering
// ---------------------------------------------------------------------------

export const stockFilters = [
  "all",
  "sizes_out",
  "slow",
  "overstocked",
] as const;
export type StockFilter = (typeof stockFilters)[number];

export type StockChoice = {
  /** What was typed in the search box. */
  query: string;
  show: StockFilter;
  category: StyleCategory | null;
};

const passes: Record<StockFilter, (facts: StockFacts) => boolean> = {
  all: () => true,
  sizes_out: ({ sizesOut }) => sizesOut.length > 0,
  slow: ({ isSlow }) => isSlow,
  overstocked: ({ isOverstocked }) => isOverstocked,
};

/**
 * The styles to show, in order. Stock that is stuck is ordered by the money in
 * it, most first. Everything else by what runs out first, and what has no pace
 * to go by comes last.
 */
export function chooseStock<Style extends StockStyle>(
  styles: readonly Style[],
  { query, show, category }: StockChoice,
  today: string,
): (Style & StockFacts)[] {
  const words = foldText(query).split(" ").filter(Boolean);
  const byMoney = show === "slow" || show === "overstocked";
  return styles
    .filter((style) => {
      const text = foldText(`${style.name} ${style.supplier}`);
      return (
        (category === null || style.category === category) &&
        words.every((word) => text.includes(word))
      );
    })
    .map((style) => ({ ...style, ...stockFacts(style, today) }))
    .filter(passes[show])
    .sort(
      (a, b) =>
        (byMoney ? b.costCents - a.costCents : lasts(a) - lasts(b)) ||
        a.name.localeCompare(b.name),
    );
}

/** Nothing left is the most urgent. No pace is put after every known one. */
function lasts({ isSoldOut, weeksOfStock }: StockFacts): number {
  return isSoldOut ? -1 : (weeksOfStock ?? Number.MAX_SAFE_INTEGER);
}

/** For comparing what people type: no capitals, accents or extra spaces. */
export function foldText(text: string): string {
  return text
    .normalize("NFD")
    .replace(/\p{Diacritic}/gu, "")
    .toLowerCase()
    .replace(/\s+/g, " ")
    .trim();
}

// ---------------------------------------------------------------------------
// The address
// ---------------------------------------------------------------------------

/** Everything the Stock page keeps in the address. */
export type StockAddress = StockChoice & {
  /** The style whose sheet is open. It may not exist. */
  styleId: string | null;
};

/** A mistyped address must not break the page, so what is unknown is ignored. */
export function readStockAddress(params: {
  get(name: string): string | null;
}): StockAddress {
  return {
    query: params.get("q") ?? "",
    show: stockFilters.find((one) => one === params.get("show")) ?? "all",
    category:
      styleCategories.find((one) => one === params.get("category")) ?? null,
    styleId: params.get("style") || null,
  };
}

/** The address of the Stock page with these choices. For links too. */
export function stockHref({
  query,
  show,
  category,
  styleId,
}: Partial<StockAddress>): string {
  const params = new URLSearchParams();
  if (query) params.set("q", query);
  if (show && show !== "all") params.set("show", show);
  if (category) params.set("category", category);
  if (styleId) params.set("style", styleId);
  const text = params.toString();
  return text ? `/stock?${text}` : "/stock";
}

function sumOf<Item>(items: readonly Item[], of: (item: Item) => number) {
  return items.reduce((sum, item) => sum + of(item), 0);
}
