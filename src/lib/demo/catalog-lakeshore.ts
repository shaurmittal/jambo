/**
 * Lakeshore Outfitters' part of the demo catalogue. It is only here so the
 * tests can prove that stores cannot see each other, and that staff see
 * nothing. Every number is made up. It agrees with the store's own Today page
 * where that page names something: the canvas jackets, the rain shells that
 * arrive in 3 weeks, and the two drops in the cash outlook.
 *
 * Unlike Northside's, its weekly sales and its requests do not add up to its
 * daily numbers: four styles are not a whole store.
 */
import type { MoneyPlan } from "./catalog-money.ts";
import type { OrderPlan, StylePlan, SupplierPlan } from "./catalog-plan.ts";

export const lakeshoreSuppliers: SupplierPlan[] = [
  {
    name: "Great Lakes Outerwear",
    leadTimeDays: 28,
    paymentTermsDays: 30,
    minimumOrderDollars: 800,
    orderEmail: "greatlakes.orders@example.com",
    notes: null,
  },
  {
    name: "Prairie Basics",
    leadTimeDays: 9,
    paymentTermsDays: 30,
    minimumOrderDollars: null,
    orderEmail: null,
    notes: "Orders are placed by phone.",
  },
];

export const lakeshoreStyles: StylePlan[] = [
  {
    name: "Canvas Jackets",
    supplier: "Great Lakes Outerwear",
    category: "apparel",
    priceDollars: 100,
    costDollars: 52,
    sizes: "letters",
    stockedDaysAgo: 150,
    // 28 whole days without a sale, which makes the last four weeks empty.
    lastSoldDaysAgo: 29,
    sales: { weeks: [6, 5, 5, 4, 4, 3, 2, 1, 0, 0, 0, 0] },
    stock: { total: 12 },
  },
  {
    name: "Rain Shells",
    supplier: "Great Lakes Outerwear",
    category: "apparel",
    priceDollars: 120,
    costDollars: 64,
    sizes: "letters",
    stockedDaysAgo: 200,
    lastSoldDaysAgo: 1,
    sales: { weeks: [3, 4, 3, 5, 4, 4, 6, 5, 6, 5, 4, 3] },
    stock: { bySize: { S: 2, L: 1 } },
  },
  {
    name: "Trail Socks",
    supplier: "Prairie Basics",
    category: "accessories",
    priceDollars: 18,
    costDollars: 8,
    sizes: "letters",
    stockedDaysAgo: 300,
    lastSoldDaysAgo: 1,
    sales: { weeks: [12, 10, 14, 11, 13, 12, 15, 11, 12, 14, 13, 12] },
    stock: { total: 90 },
  },
  {
    name: "Wool Beanies",
    supplier: "Prairie Basics",
    category: "accessories",
    priceDollars: 24,
    costDollars: 10,
    sizes: "one",
    stockedDaysAgo: 300,
    lastSoldDaysAgo: 1,
    sales: { weeks: [8, 9, 11, 12, 12, 14, 13, 15, 14, 16, 15, 14] },
    stock: { total: 85 },
  },
];

export const lakeshoreOrders: OrderPlan[] = [
  // Its bill, due in 4 days, is the first drop in the cash outlook:
  // 100 x $8 + 120 x $10 = $2,000.
  {
    supplier: "Prairie Basics",
    status: "received",
    orderedDaysAgo: 35,
    expectedInDays: -26,
    receivedDaysAgo: 26,
    lines: [
      { style: "Trail Socks", units: 100 },
      { style: "Wool Beanies", units: 120 },
    ],
  },
  {
    supplier: "Great Lakes Outerwear",
    status: "sent",
    orderedDaysAgo: 7,
    expectedInDays: 21,
    receivedDaysAgo: null,
    lines: [{ style: "Rain Shells", units: 24 }],
  },
];

export const lakeshoreMoney: MoneyPlan = {
  days: 14,
  nextPaydayInDays: null,
  monthly: [
    {
      category: "rent",
      note: "Rent for the store",
      cents: 350_000,
      nextInDays: 9,
      bill: { payee: "Harborside Realty", kind: "rent" },
    },
  ],
  weekly: [],
};
