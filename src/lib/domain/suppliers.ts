/**
 * How each supplier has done, and the bills that are coming.
 *
 * The orders are the ones in purchasing.ts. A bill is money that leaves the
 * store. It is not a cost, so never add bills and expenses together. All days
 * are calendar days in the store's own time zone.
 */
import { daysBetween } from "../time/calendar-day.ts";
import type { BillKind } from "./catalog-enums.ts";
import {
  isOpenOrder,
  lateOrders,
  openOrders,
  unitNoun,
  unitsOf,
  type PurchaseOrder,
} from "./purchasing.ts";

export type Supplier = {
  id: string;
  name: string;
  /** How long an order usually takes, as the supplier says it. */
  leadTimeDays: number;
  /** How many days after the goods arrive the bill is due. */
  paymentTermsDays: number;
  /** `null` means there is none. */
  minimumOrderCents: number | null;
  orderEmail: string | null;
  notes: string | null;
};

export type Bill = {
  id: string;
  /** Who gets the money, as written on the bill. */
  payee: string;
  kind: BillKind;
  amountCents: number;
  dueOn: string;
  /** `null` means it is not paid yet. */
  paidOn: string | null;
  /** For a supplier's bill only. */
  supplierId: string | null;
  /** The order it is for, "PO-1042", if it is known. */
  orderNumber: string | null;
};

// ---------------------------------------------------------------------------
// Bills
// ---------------------------------------------------------------------------

/** Not paid yet, whoever it goes to, the one due first on top. */
export function unpaidBills(bills: readonly Bill[]): Bill[] {
  return bills
    .filter(({ paidOn }) => paidOn === null)
    .toSorted(
      (a, b) =>
        daysBetween(b.dueOn, a.dueOn) ||
        a.payee.localeCompare(b.payee, "en") ||
        (a.id < b.id ? -1 : 1),
    );
}

/** Unpaid bills due from the first day to the last, both counted. */
export function billsDue(
  bills: readonly Bill[],
  { from, to }: { from: string; to: string },
): Bill[] {
  return unpaidBills(bills).filter(({ dueOn }) => dueOn >= from && dueOn <= to);
}

/** Unpaid, and the day it was due has passed. */
export function overdueBills(bills: readonly Bill[], today: string): Bill[] {
  return unpaidBills(bills).filter(({ dueOn }) => dueOn < today);
}

export function totalCents(bills: readonly Pick<Bill, "amountCents">[]) {
  return bills.reduce((sum, { amountCents }) => sum + amountCents, 0);
}

// ---------------------------------------------------------------------------
// How reliable
// ---------------------------------------------------------------------------

/**
 * With fewer received orders than this, one late truck would swing the share by
 * 50 points or more. This limit is ours, not a rule of the trade.
 */
export const MIN_ORDERS_TO_JUDGE = 3;

export type OnTimeRecord = {
  received: number;
  /** Of those, how many were here on the promised day or before it. */
  onTime: number;
  /** In whole percent. `null` when there are too few orders to judge. */
  pct: number | null;
};

/** From received orders only. One still on its way is not a result yet. */
export function onTimeRecord(orders: readonly PurchaseOrder[]): OnTimeRecord {
  const done = finished(orders);
  const onTime = done.filter(
    ({ expectedOn, receivedOn }) => receivedOn <= expectedOn,
  ).length;
  return {
    received: done.length,
    onTime,
    pct:
      done.length < MIN_ORDERS_TO_JUDGE
        ? null
        : Math.round((onTime * 100) / done.length),
  };
}

/** How long the received orders really took, on average, in whole days. */
export function measuredLeadDays(
  orders: readonly PurchaseOrder[],
): number | null {
  const done = finished(orders);
  if (done.length === 0) return null;
  const days = done.reduce(
    (sum, { orderedOn, receivedOn }) =>
      sum + daysBetween(orderedOn, receivedOn),
    0,
  );
  return Math.round(days / done.length);
}

function finished(orders: readonly PurchaseOrder[]) {
  return orders.filter(
    (order): order is PurchaseOrder & { receivedOn: string } =>
      !isOpenOrder(order) && order.receivedOn !== null,
  );
}

// ---------------------------------------------------------------------------
// One card per supplier
// ---------------------------------------------------------------------------

export type SupplierSummary = {
  supplier: Supplier;
  openCount: number;
  lateCount: number;
  onTime: OnTimeRecord;
  /** Of the received orders: how many were ordered and how many came. */
  arrival: { ordered: number; arrived: number; noun: "pair" | "item" };
  measuredLeadDays: number | null;
  /** The unpaid bill due first, also when that day has passed. */
  nextBill: Bill | null;
};

export function supplierSummaries({
  suppliers,
  orders,
  bills,
  today,
}: {
  suppliers: readonly Supplier[];
  orders: readonly PurchaseOrder[];
  bills: readonly Bill[];
  today: string;
}): SupplierSummary[] {
  return suppliers
    .toSorted((a, b) => a.name.localeCompare(b.name, "en"))
    .map((supplier) => {
      const own = orders.filter(({ supplierId }) => supplierId === supplier.id);
      const lines = finished(own).flatMap((order) => order.lines);
      const { ordered, arrived } = unitsOf(lines);
      const ownBills = bills.filter(
        ({ supplierId }) => supplierId === supplier.id,
      );
      return {
        supplier,
        openCount: openOrders(own).length,
        lateCount: lateOrders(own, today).length,
        onTime: onTimeRecord(own),
        arrival: { ordered, arrived, noun: unitNoun(lines) },
        measuredLeadDays: measuredLeadDays(own),
        nextBill: unpaidBills(ownBills)[0] ?? null,
      };
    });
}
