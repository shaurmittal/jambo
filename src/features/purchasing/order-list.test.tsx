// @vitest-environment jsdom
import { cleanup, render, screen, within } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";
import type { PurchaseOrder } from "@/lib/domain/purchasing";
import { OrderList } from "./order-list";

const order = (changes: Partial<PurchaseOrder> = {}): PurchaseOrder => ({
  id: changes.number ?? "PO-1",
  number: "PO-1",
  supplierId: "brooks",
  supplier: "Brooks",
  status: "received",
  orderedOn: "2026-12-10",
  expectedOn: "2026-12-20",
  receivedOn: "2026-12-23",
  lines: [
    {
      style: "Ghost 16",
      category: "running",
      size: "9",
      quantity: 10,
      receivedQuantity: 8,
      unitCostCents: 70_00,
    },
  ],
  ...changes,
});
const list = (orders: PurchaseOrder[]) => (
  <OrderList
    id="orders"
    title="Received"
    orders={orders}
    empty="Nothing here."
    today="2027-01-02"
    currency="USD"
  />
);
const rows = (name: string) =>
  within(screen.getByRole("list", { name })).getAllByText(/^PO-/);
afterEach(cleanup);

test("a received order that was late and short says both", () => {
  render(list([order()]));
  const text = screen.getByRole("list", { name: "Received" }).textContent;
  expect(text).toContain("Arrived Dec 23");
  expect(text).toContain("3 days late");
  expect(text).toContain("8 of 10 pairs arrived, 2 short");
  expect(text).toContain("$700 ordered");
});

test("an open order is not short, and shows only the money to come", () => {
  render(
    list([
      order({
        status: "part_received",
        receivedOn: null,
        expectedOn: "2027-01-02",
      }),
    ]),
  );
  const text = screen.getByRole("list", { name: "Received" }).textContent;
  expect(text).toContain("Due today");
  expect(text).toContain("$140 to come");
  expect(text).not.toContain("short");
});

test("after ten, the older ones are one press away", () => {
  const many = Array.from({ length: 12 }, (_, at) =>
    order({ number: `PO-${at}` }),
  );
  render(list(many));
  expect(screen.getByText("2 older orders")).toBeTruthy();
  expect(rows("Received, older")).toHaveLength(2);
});

test("says so when there are none", () => {
  render(list([]));
  expect(screen.getByText("Nothing here.")).toBeTruthy();
});
