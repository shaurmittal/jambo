import { describe, expect, test } from "vitest";
import {
  compareSizes,
  costToComeCents,
  lateOrders,
  moneyOnOrderCents,
  openOrders,
  orderCostCents,
  ordersArrivingWithin,
  orderText,
  orderTiming,
  receivedOrders,
  stylesOnOrder,
  unitNoun,
  unitsOf,
  type OrderLine,
  type PurchaseOrder,
} from "./purchasing";

const TODAY = "2027-01-02";

const line = (changes: Partial<OrderLine> = {}): OrderLine => ({
  style: "Brooks Ghost 16",
  category: "running",
  size: "9",
  quantity: 10,
  receivedQuantity: 0,
  unitCostCents: 70_00,
  ...changes,
});

const order = (changes: Partial<PurchaseOrder> = {}): PurchaseOrder => ({
  id: changes.number ?? "PO-1",
  number: "PO-1",
  supplierId: "brooks",
  supplier: "Brooks",
  status: "sent",
  orderedOn: "2026-12-20",
  expectedOn: "2027-01-05",
  receivedOn: null,
  lines: [line()],
  ...changes,
});

const numbers = (orders: PurchaseOrder[]) => orders.map((one) => one.number);

const late = order({ number: "PO-9", expectedOn: "2027-01-01" });
const dueToday = order({ number: "PO-10", expectedOn: TODAY });
const inTwoWeeks = order({ number: "PO-3", expectedOn: "2027-01-16" });
const later = order({ number: "PO-2", expectedOn: "2027-01-17" });
const partHere = order({
  number: "PO-4",
  status: "part_received",
  expectedOn: "2027-01-04",
  lines: [line({ receivedQuantity: 10 }), line({ size: "10", quantity: 4 })],
});
const done = order({
  number: "PO-5",
  status: "received",
  expectedOn: "2026-12-28",
  receivedOn: "2026-12-30",
  lines: [line({ receivedQuantity: 8 })],
});
const all = [later, done, inTwoWeeks, late, dueToday, partHere];

describe("which orders", () => {
  test("open is sent or part received, promised first on top", () => {
    expect(numbers(openOrders(all))).toEqual([
      "PO-9",
      "PO-10",
      "PO-4",
      "PO-3",
      "PO-2",
    ]);
  });

  test("two orders promised for the same day stand by their number", () => {
    const a = order({ number: "PO-10" });
    const b = order({ number: "PO-9" });
    expect(numbers(openOrders([a, b]))).toEqual(["PO-9", "PO-10"]);
  });

  test("received orders come latest first", () => {
    const earlier = { ...done, number: "PO-1", receivedOn: "2026-12-01" };
    expect(numbers(receivedOrders([earlier, ...all]))).toEqual([
      "PO-5",
      "PO-1",
    ]);
  });

  test("late starts the day after the promised day", () => {
    expect(numbers(lateOrders(all, TODAY))).toEqual(["PO-9"]);
  });

  test("arriving soon counts today and the last day, and no late order", () => {
    expect(numbers(ordersArrivingWithin(all, TODAY, 14))).toEqual([
      "PO-10",
      "PO-4",
      "PO-3",
    ]);
  });
});

describe("how much", () => {
  test("money on order is only what has not arrived", () => {
    expect(orderCostCents(partHere)).toBe(14 * 70_00);
    expect(costToComeCents(partHere)).toBe(4 * 70_00);
    expect(moneyOnOrderCents([late, partHere])).toBe(14 * 70_00);
    expect(moneyOnOrderCents([])).toBe(0);
  });

  test("what a received order came short is not on its way", () => {
    expect(unitsOf(done.lines)).toEqual({ ordered: 10, arrived: 8, toCome: 2 });
    expect(costToComeCents(done)).toBe(0);
  });

  test("a cost agreed on the order counts per line", () => {
    const lines = [line({ quantity: 2, unitCostCents: 33_33 }), line()];
    expect(orderCostCents({ lines })).toBe(66_66 + 700_00);
  });

  test("only shoes are pairs", () => {
    expect(unitNoun([line({ category: "kids" })])).toBe("pair");
    expect(unitNoun([line(), line({ category: "accessories" })])).toBe("item");
  });
});

describe("when", () => {
  test.each([
    [late, { kind: "late", daysLate: 1 }],
    [dueToday, { kind: "expected", daysLeft: 0 }],
    [inTwoWeeks, { kind: "expected", daysLeft: 14 }],
    [done, { kind: "arrived", daysLate: 2 }],
    [
      { ...done, receivedOn: "2026-12-27" },
      { kind: "arrived", daysLate: -1 },
    ],
    [
      { ...done, receivedOn: "2026-12-28" },
      { kind: "arrived", daysLate: 0 },
    ],
  ])("$number against the promised day", (one, timing) => {
    expect(orderTiming(one, TODAY)).toEqual(timing);
  });
});

test("the lines of an order by style, sizes in shelf order", () => {
  const styles = stylesOnOrder([
    line({ size: "10", quantity: 3, receivedQuantity: 1 }),
    line({ style: "Crew Socks", category: "accessories", size: "M" }),
    line({ size: "9.5", quantity: 2 }),
  ]);
  expect(styles).toEqual([
    {
      style: "Brooks Ghost 16",
      noun: "pair",
      ordered: 5,
      arrived: 1,
      toCome: 4,
      sizes: [
        { size: "9.5", ordered: 2, arrived: 0, toCome: 2 },
        { size: "10", ordered: 3, arrived: 1, toCome: 2 },
      ],
    },
    {
      style: "Crew Socks",
      noun: "item",
      ordered: 10,
      arrived: 0,
      toCome: 10,
      sizes: [{ size: "M", ordered: 10, arrived: 0, toCome: 10 }],
    },
  ]);
});

test("sizes stand as on a shelf", () => {
  const sizes = "One size,L,10,1Y,9.5,S,12K,9,M,11K".split(",");
  expect(sizes.toSorted(compareSizes).join()).toBe(
    "11K,12K,1Y,9,9.5,10,S,M,L,One size",
  );
});

describe("an approved order as text", () => {
  const payload = {
    style: "Nike Air Max 90",
    supplier: "Nike",
    unitCostCents: 90_00,
    sizes: [
      { size: "8.5", quantity: 0 },
      { size: "9", quantity: 1 },
      { size: "9.5", quantity: 11 },
    ],
    arrivesOn: "2027-01-16",
  };

  test("says who, what, how many and for how much", () => {
    expect(
      orderText(payload, {
        name: "Corner Shoes",
        currency: "USD",
        isDemo: false,
      }),
    ).toBe(
      [
        "Order from Corner Shoes",
        "Supplier: Nike",
        "",
        "Nike Air Max 90",
        "Size 9: 1 pair",
        "Size 9.5: 11 pairs",
        "",
        "Total: 12 pairs",
        "Unit cost: $90.00",
        "Order total: $1,080.00 USD",
      ].join("\n"),
    );
  });

  test("a demo store's order says that it is not real", () => {
    const text = orderText(payload, {
      name: "Northside Shoes",
      currency: "USD",
      isDemo: true,
    });
    expect(text.split("\n")[0]).toBe("DEMO DATA, not a real order");
  });
});
