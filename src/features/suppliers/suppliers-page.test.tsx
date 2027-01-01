// @vitest-environment jsdom
import { cleanup, render, screen, within } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";
import type { PurchaseOrder } from "@/lib/domain/purchasing";
import type { Bill, Supplier } from "@/lib/domain/suppliers";
import { SuppliersPage } from "./suppliers-page";

const nike: Supplier = {
  id: "nike",
  name: "Nike",
  leadTimeDays: 14,
  paymentTermsDays: 45,
  minimumOrderCents: 1000_00,
  orderEmail: null,
  notes: null,
};
const order = (number: string, receivedOn: string): PurchaseOrder => ({
  id: number,
  number,
  supplierId: "nike",
  supplier: "Nike",
  status: "received",
  orderedOn: "2026-12-01",
  expectedOn: "2026-12-15",
  receivedOn,
  lines: [
    {
      style: "Pegasus",
      category: "running",
      size: "9",
      quantity: 10,
      receivedQuantity: 9,
      unitCostCents: 70_00,
    },
  ],
});
const bill = (
  id: string,
  dueOn: string,
  changes: Partial<Bill> = {},
): Bill => ({
  id,
  payee: "Nike",
  kind: "supplier",
  amountCents: 700_00,
  dueOn,
  paidOn: null,
  supplierId: "nike",
  orderNumber: "PO-1",
  ...changes,
});
const show = (orders: PurchaseOrder[], bills: Bill[] = []) =>
  render(
    <SuppliersPage
      today="2027-01-02"
      currency="USD"
      suppliers={[nike]}
      orders={orders}
      bills={bills}
    />,
  );
const card = () =>
  screen.getByRole("heading", { level: 3, name: "Nike" }).closest("li")!;
afterEach(cleanup);

const onTime = order("PO-1", "2026-12-15");
const late = order("PO-2", "2026-12-17");

test("two received orders are a count, never a percentage", () => {
  const { container } = show([onTime, late]);
  expect(card().textContent).toContain("1 of 2 orders, too few to judge");
  expect(card().textContent).toContain("18 of 20 pairs");
  expect(card().textContent).toContain("14 days, averaged 15 over 2 orders");
  expect(card().textContent).toContain("45 days after arrival");
  expect(container.textContent).not.toContain("%");
});

test("from three on there is a percentage, with the count beside it", () => {
  show([onTime, late, order("PO-3", "2026-12-14")]);
  expect(card().textContent).toContain("67%, 2 of 3 orders");
});

test("a card leads to the supplier's orders, when there are any", () => {
  const { unmount } = show([onTime]);
  expect(
    within(card())
      .getByRole("link", { name: "See orders from Nike" })
      .getAttribute("href"),
  ).toBe("/purchasing?supplier=nike");
  unmount();
  show([]);
  expect(within(card()).queryByRole("link")).toBeNull();
  expect(card().textContent).toContain("No orders in the last 12 months.");
});

test("bills add up, and an overdue one is kept apart", () => {
  show(
    [],
    [
      bill("a", "2027-01-05"),
      bill("rent", "2027-02-01", {
        payee: "Landlord",
        kind: "rent",
        supplierId: null,
        orderNumber: null,
        amountCents: 4400_00,
      }),
      bill("old", "2026-12-30", { amountCents: 100_00 }),
      bill("far", "2027-02-02"),
    ],
  );
  const panel = screen.getByRole("region", { name: "Bills due in 30 days" });
  const items = (name: string) =>
    within(within(panel).getByRole("list", { name })).getAllByRole("listitem");
  expect(items("Bills due in 30 days").map((one) => one.textContent)).toEqual([
    "NikeTue, Jan 5 · Supplier · PO-1$700",
    "LandlordMon, Feb 1 · Rent$4,400",
  ]);
  expect(items("Overdue bills")).toHaveLength(1);
  expect(panel.textContent).toContain("Due in 30 days$5,100");
  expect(panel.textContent).toContain("Overdue$100");
  expect(panel.textContent).toContain("Jambo can't pay any of them");
  expect(screen.getByText("Plus $100 overdue")).toBeTruthy();
  expect(card().textContent).toContain("$100, was due Dec 30");
});

test("without bills it says so", () => {
  show([]);
  expect(screen.getByText("No bill is due in the next 30 days.")).toBeTruthy();
});
