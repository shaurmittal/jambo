import { describe, expect, test } from "vitest";
import type { PurchaseOrder } from "./purchasing";
import {
  billsDue,
  measuredLeadDays,
  onTimeRecord,
  overdueBills,
  supplierSummaries,
  totalCents,
  unpaidBills,
  type Bill,
  type Supplier,
} from "./suppliers";

const TODAY = "2027-01-02";

const received = (
  expectedOn: string,
  receivedOn: string,
  changes: Partial<PurchaseOrder> = {},
): PurchaseOrder => ({
  id: receivedOn,
  number: "PO-1",
  supplierId: "nike",
  supplier: "Nike",
  status: "received",
  orderedOn: "2026-12-01",
  expectedOn,
  receivedOn,
  lines: [
    {
      style: "Nike Pegasus 41",
      category: "running",
      size: "9",
      quantity: 10,
      receivedQuantity: 9,
      unitCostCents: 70_00,
    },
  ],
  ...changes,
});
const waiting = (expectedOn: string): PurchaseOrder => ({
  ...received(expectedOn, TODAY),
  status: "sent",
  receivedOn: null,
});

const onTheDay = received("2026-12-15", "2026-12-15");
const early = received("2026-12-15", "2026-12-14");
const lateOne = received("2026-12-15", "2026-12-16");

const bill = (id: string, changes: Partial<Bill> = {}): Bill => ({
  id,
  payee: "Nike",
  kind: "supplier",
  amountCents: 100_00,
  dueOn: TODAY,
  paidOn: null,
  supplierId: "nike",
  orderNumber: null,
  ...changes,
});
const ids = (bills: Bill[]) => bills.map(({ id }) => id).join();

describe("bills", () => {
  const bills = [
    bill("after", { dueOn: "2027-02-02" }),
    bill("last day", { dueOn: "2027-02-01", amountCents: 1 }),
    bill("rent", { kind: "rent", payee: "Landlord", supplierId: null }),
    bill("paid", { paidOn: "2027-01-01" }),
    bill("old", { dueOn: "2027-01-01" }),
  ];

  test("due in a span counts both ends, in order, and nothing paid", () => {
    const due = billsDue(bills, { from: TODAY, to: "2027-02-01" });
    expect(ids(due)).toBe("rent,last day");
    expect(totalCents(due)).toBe(100_01);
  });

  test("overdue starts the day after", () => {
    expect(ids(overdueBills(bills, TODAY))).toBe("old");
    expect(ids(unpaidBills(bills))).toBe("old,rent,last day,after");
  });
});

describe("on time", () => {
  test("the promised day itself and before it are on time", () => {
    expect(onTimeRecord([onTheDay, early, lateOne])).toEqual({
      received: 3,
      onTime: 2,
      pct: 67,
    });
  });

  test("under three received orders there is no percentage", () => {
    expect(onTimeRecord([onTheDay, lateOne, waiting("2026-12-20")])).toEqual({
      received: 2,
      onTime: 1,
      pct: null,
    });
    expect(onTimeRecord([])).toEqual({ received: 0, onTime: 0, pct: null });
  });
});

test("the measured lead time is an average of received orders", () => {
  expect(measuredLeadDays([onTheDay, early, waiting("2026-12-30")])).toBe(14);
  expect(measuredLeadDays([waiting("2026-12-30")])).toBeNull();
});

describe("one summary per supplier", () => {
  const supplier = (id: string, name: string): Supplier => ({
    id,
    name,
    leadTimeDays: 14,
    paymentTermsDays: 45,
    minimumOrderCents: null,
    orderEmail: null,
    notes: null,
  });

  test("by name, each with its own orders and bills only", () => {
    const [adidas, nike] = supplierSummaries({
      suppliers: [supplier("nike", "Nike"), supplier("adidas", "Adidas")],
      orders: [
        onTheDay,
        waiting("2026-12-30"),
        waiting("2027-01-20"),
        { ...lateOne, supplierId: "someone else" },
      ],
      bills: [
        bill("later", { dueOn: "2027-01-20" }),
        bill("overdue", { dueOn: "2026-12-31" }),
        bill("rent", { supplierId: null, kind: "rent", dueOn: "2026-12-01" }),
      ],
      today: TODAY,
    });
    expect(nike).toMatchObject({
      openCount: 2,
      lateCount: 1,
      onTime: { received: 1, onTime: 1, pct: null },
      arrival: { ordered: 10, arrived: 9, noun: "pair" },
      measuredLeadDays: 14,
      nextBill: { id: "overdue" },
    });
    expect(adidas).toEqual({
      supplier: supplier("adidas", "Adidas"),
      openCount: 0,
      lateCount: 0,
      onTime: { received: 0, onTime: 0, pct: null },
      arrival: { ordered: 0, arrived: 0, noun: "pair" },
      measuredLeadDays: null,
      nextBill: null,
    });
  });
});
