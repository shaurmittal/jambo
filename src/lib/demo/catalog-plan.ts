/**
 * The shapes of the hand-written part of the demo catalogue, with the size runs
 * and Northside's suppliers. Its styles are in catalog-plan-styles.ts, its
 * orders and requests in catalog-plan-orders.ts, and Lakeshore's few rows in
 * catalog-lakeshore.ts. The other catalog files turn these lists into rows.
 *
 * Brand and product names are sample data, as in the founders' mock-up. The
 * prices, costs, terms and email addresses are made up.
 *
 * "Days ago" and "in days" are always counted from the seed day.
 */
import type {
  PurchaseOrderStatus,
  StyleCategory,
} from "../domain/catalog-enums.ts";

// ---------------------------------------------------------------------------
// Sizes
// ---------------------------------------------------------------------------

/** The sizes a style comes in, and how its sales fall across them. */
export const sizeRuns = {
  shoes: {
    sizes: "7 7.5 8 8.5 9 9.5 10 10.5 11 12 13".split(" "),
    weights: [3, 5, 8, 11, 14, 14, 14, 11, 10, 6, 4],
  },
  european: {
    sizes: "37 38 39 40 41 42 43 44".split(" "),
    weights: [4, 7, 10, 12, 12, 10, 7, 4],
  },
  kids: {
    sizes: "11K 12K 13K 1Y 2Y 3Y".split(" "),
    weights: [4, 6, 7, 7, 6, 4],
  },
  letters: { sizes: ["S", "M", "L"], weights: [3, 5, 4] },
  one: { sizes: ["One size"], weights: [1] },
} satisfies Record<string, { sizes: string[]; weights: number[] }>;
export type SizeRun = keyof typeof sizeRuns;

// ---------------------------------------------------------------------------
// Suppliers
// ---------------------------------------------------------------------------

export type SupplierPlan = {
  name: string;
  leadTimeDays: number;
  paymentTermsDays: number;
  minimumOrderDollars: number | null;
  orderEmail: string | null;
  notes: string | null;
};

export const northsideSuppliers: SupplierPlan[] = [
  {
    name: "Nike",
    leadTimeDays: 14,
    paymentTermsDays: 45,
    // Below the $1,080 reorder Jambo suggests, so that order can be placed.
    minimumOrderDollars: 1000,
    orderEmail: "nike.orders@example.com",
    notes: "Extra pairs of one style can be ordered at any time of the year.",
  },
  {
    name: "Adidas",
    leadTimeDays: 10,
    paymentTermsDays: 30,
    minimumOrderDollars: 1000,
    orderEmail: "adidas.orders@example.com",
    notes: null,
  },
  {
    name: "New Balance",
    leadTimeDays: 12,
    paymentTermsDays: 45,
    minimumOrderDollars: 750,
    orderEmail: "newbalance.orders@example.com",
    notes: "Often ships an order in two parts.",
  },
  {
    name: "Deckers",
    leadTimeDays: 10,
    paymentTermsDays: 30,
    minimumOrderDollars: 500,
    orderEmail: "deckers.orders@example.com",
    notes: "Hoka, UGG and Teva.",
  },
  {
    name: "Brooks",
    leadTimeDays: 7,
    paymentTermsDays: 30,
    minimumOrderDollars: 500,
    orderEmail: "brooks.orders@example.com",
    notes: null,
  },
  {
    name: "Birkenstock",
    leadTimeDays: 21,
    paymentTermsDays: 30,
    minimumOrderDollars: 1500,
    orderEmail: "birkenstock.orders@example.com",
    notes: "Spring orders are placed in winter, about two months ahead.",
  },
  {
    name: "Vans",
    leadTimeDays: 12,
    paymentTermsDays: 30,
    minimumOrderDollars: 500,
    orderEmail: "vans.orders@example.com",
    notes: null,
  },
  {
    name: "Heartland Footwear Supply",
    leadTimeDays: 8,
    paymentTermsDays: 30,
    minimumOrderDollars: null,
    orderEmail: "orders@example.com",
    notes: "Store-brand boots, kids' shoes, socks and shoe care.",
  },
];

// ---------------------------------------------------------------------------
// Styles
// ---------------------------------------------------------------------------

export type StylePlan = {
  name: string;
  supplier: string;
  category: StyleCategory;
  priceDollars: number;
  costDollars: number;
  sizes: SizeRun;
  /** Most styles have been in the store longer than the weeks shown. */
  stockedDaysAgo: number;
  lastSoldDaysAgo: number;
  /**
   * Either fixed numbers for the 12 weeks, oldest first, or how many sell in a
   * normal week. `trend` is how that rate moves from the first week to the
   * last, and `lastWeek` how much is left of it when sizes ran out.
   */
  sales:
    | { weeks: number[] }
    | { perWeek: number; trend?: number[]; lastWeek?: number };
  /** Units sold per size in the last 28 days, when the split matters. */
  soldBySize?: Record<string, number>;
  /**
   * Units on the shelf: per size, or a total that is spread over the sizes.
   * The sizes in `out` have none.
   */
  stock: { bySize: Record<string, number> } | { total: number; out?: string[] };
};

// ---------------------------------------------------------------------------
// Purchase orders, and what customers asked for
// ---------------------------------------------------------------------------

export type OrderPlan = {
  supplier: string;
  status: PurchaseOrderStatus;
  orderedDaysAgo: number;
  /** Negative when the promised day has passed. */
  expectedInDays: number;
  receivedDaysAgo: number | null;
  lines: {
    style: string;
    /** A total that is spread over the sizes, or units per size. */
    units: number | Record<string, number>;
    /** False when this style has not arrived yet, on a part received order. */
    arrived?: boolean;
  }[];
};

export type WantedPlan = {
  style: string;
  sizes: string[];
  /** Asked for from so many days ago until so many days ago. */
  from: number;
  to: number;
  /** How often it comes up compared with the others. */
  weight: number;
  /** What they might take instead: another one of these. */
  like: "sneakers" | "running" | "boots";
  /** For something the store does not carry. */
  priceDollars?: number;
};
