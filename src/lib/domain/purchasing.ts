/**
 * Orders with suppliers: what is on its way, what is late, what has arrived and
 * how much money is still tied up in goods that are not here yet.
 *
 * Every page that shows one of these numbers takes it from here. All days are
 * calendar days in the store's own time zone, and the day it is now is always
 * passed in.
 */
import { formatMoney } from "../money/format.ts";
import { addDays, daysBetween } from "../time/calendar-day.ts";
import type { PurchaseOrderStatus, StyleCategory } from "./catalog-enums.ts";
import {
  reorderTotals,
  type ReorderPayload,
} from "./recommendation-payloads.ts";
import { countOf } from "./recommendation-words.ts";

/** One size of one style on an order. */
export type OrderLine = {
  style: string;
  category: StyleCategory;
  size: string;
  quantity: number;
  /** How many of them have arrived. Never more than `quantity`. */
  receivedQuantity: number;
  /** The cost agreed on this order. */
  unitCostCents: number;
};

export type PurchaseOrder = {
  id: string;
  /** "PO-1042". */
  number: string;
  supplierId: string;
  supplier: string;
  status: PurchaseOrderStatus;
  orderedOn: string;
  /** The day the supplier promised. */
  expectedOn: string;
  /** The day the last of it arrived. `null` while anything is still to come. */
  receivedOn: string | null;
  lines: readonly OrderLine[];
};

// ---------------------------------------------------------------------------
// Which orders
// ---------------------------------------------------------------------------

/** Sent or part received: something of it is still to come. */
export function isOpenOrder({ status }: Pick<PurchaseOrder, "status">) {
  return status !== "received";
}

/** The orders on their way, the one promised first on top. */
export function openOrders<Order extends PurchaseOrder>(
  orders: readonly Order[],
): Order[] {
  return orders
    .filter(isOpenOrder)
    .toSorted(
      (a, b) =>
        daysBetween(b.expectedOn, a.expectedOn) || byNumber(a.number, b.number),
    );
}

/** The orders that are done, the latest arrival on top. */
export function receivedOrders<Order extends PurchaseOrder>(
  orders: readonly Order[],
): Order[] {
  return orders
    .filter((order) => !isOpenOrder(order))
    .toSorted(
      (a, b) =>
        daysBetween(
          a.receivedOn ?? a.expectedOn,
          b.receivedOn ?? b.expectedOn,
        ) || byNumber(b.number, a.number),
    );
}

const byNumber = (a: string, b: string) =>
  a.localeCompare(b, "en", { numeric: true });

/** Open, and the promised day has passed. On the day itself it is not late. */
export function lateOrders<Order extends PurchaseOrder>(
  orders: readonly Order[],
  today: string,
): Order[] {
  return openOrders(orders).filter(({ expectedOn }) => expectedOn < today);
}

/**
 * Open orders promised for today or one of the `days` after it. A late order is
 * not among them: nobody knows when that one comes.
 */
export function ordersArrivingWithin<Order extends PurchaseOrder>(
  orders: readonly Order[],
  today: string,
  days: number,
): Order[] {
  const last = addDays(today, days);
  return openOrders(orders).filter(
    ({ expectedOn }) => expectedOn >= today && expectedOn <= last,
  );
}

// ---------------------------------------------------------------------------
// How much
// ---------------------------------------------------------------------------

export type UnitCount = { ordered: number; arrived: number; toCome: number };

/** How many were ordered, how many are here and how many are not. */
export function unitsOf(
  lines: readonly Pick<OrderLine, "quantity" | "receivedQuantity">[],
): UnitCount {
  const ordered = lines.reduce((sum, { quantity }) => sum + quantity, 0);
  const arrived = lines.reduce((sum, line) => sum + line.receivedQuantity, 0);
  return { ordered, arrived, toCome: ordered - arrived };
}

/**
 * "pair" when everything is shoes. Socks, spray and jackets are not pairs of
 * shoes, so a mixed order is counted in items.
 */
export function unitNoun(
  lines: readonly Pick<OrderLine, "category">[],
): "pair" | "item" {
  return lines.every(
    ({ category }) => category !== "accessories" && category !== "apparel",
  )
    ? "pair"
    : "item";
}

/** What the whole order costs, arrived or not. */
export function orderCostCents({ lines }: Pick<PurchaseOrder, "lines">) {
  return lines.reduce(
    (sum, { quantity, unitCostCents }) => sum + quantity * unitCostCents,
    0,
  );
}

/** At cost, only what has not arrived. A received order has nothing to come. */
export function costToComeCents(
  order: Pick<PurchaseOrder, "status" | "lines">,
): number {
  // Short is short: what a finished order is missing is not on its way.
  if (!isOpenOrder(order)) return 0;
  return order.lines.reduce(
    (sum, { quantity, receivedQuantity, unitCostCents }) =>
      sum + (quantity - receivedQuantity) * unitCostCents,
    0,
  );
}

/** Money on order: what everything still on its way costs the store. */
export function moneyOnOrderCents(orders: readonly PurchaseOrder[]): number {
  return orders.reduce((sum, order) => sum + costToComeCents(order), 0);
}

// ---------------------------------------------------------------------------
// When
// ---------------------------------------------------------------------------

export type OrderTiming =
  /** Still to come, and the promised day is today (0) or ahead. */
  | { kind: "expected"; daysLeft: number }
  /** Still to come, and the promised day has passed. */
  | { kind: "late"; daysLate: number }
  /** Here. Negative is days early, 0 is on the day. */
  | { kind: "arrived"; daysLate: number };

/** Where an order stands against the day the supplier promised. */
export function orderTiming(
  order: Pick<PurchaseOrder, "expectedOn" | "receivedOn">,
  today: string,
): OrderTiming {
  const { expectedOn, receivedOn } = order;
  if (receivedOn !== null) {
    return { kind: "arrived", daysLate: daysBetween(expectedOn, receivedOn) };
  }
  const daysLeft = daysBetween(today, expectedOn);
  return daysLeft < 0
    ? { kind: "late", daysLate: -daysLeft }
    : { kind: "expected", daysLeft };
}

// ---------------------------------------------------------------------------
// What is in an order
// ---------------------------------------------------------------------------

export type StyleOnOrder = UnitCount & {
  style: string;
  noun: "pair" | "item";
  /** Smallest first. */
  sizes: (UnitCount & { size: string })[];
};

/** The lines of an order put together by style, in the order they come. */
export function stylesOnOrder(lines: readonly OrderLine[]): StyleOnOrder[] {
  return [...Map.groupBy(lines, ({ style }) => style)].map(([style, own]) => ({
    style,
    noun: unitNoun(own),
    ...unitsOf(own),
    sizes: own
      .toSorted((a, b) => compareSizes(a.size, b.size))
      .map((line) => ({ size: line.size, ...unitsOf([line]) })),
  }));
}

const letterSizes = ["XXS", "XS", "S", "M", "L", "XL", "XXL", "XXXL"];

/**
 * Sizes as they stand on a shelf: "9" before "10", children's "13K" before
 * "1Y" before the adults' sizes, "S" before "M". Anything else comes last.
 */
export function compareSizes(a: string, b: string): number {
  const [groupA, placeA] = placeOfSize(a);
  const [groupB, placeB] = placeOfSize(b);
  return groupA - groupB || placeA - placeB || a.localeCompare(b, "en");
}

function placeOfSize(size: string): [group: number, place: number] {
  const numbered = /^(\d+(?:\.\d+)?)([KCY]?)$/i.exec(size);
  if (numbered) {
    const suffix = numbered[2].toUpperCase();
    const group = suffix === "" ? 2 : suffix === "Y" ? 1 : 0;
    return [group, Number(numbered[1])];
  }
  const letter = letterSizes.indexOf(size.toUpperCase());
  return letter >= 0 ? [3, letter] : [4, 0];
}

// ---------------------------------------------------------------------------
// An approved order as text
// ---------------------------------------------------------------------------

/**
 * An approved reorder as plain text, for the owner to send. It says only what
 * the store really knows, so no address and no order number. A demo store's
 * order says so, because this text leaves Jambo.
 */
export function orderText(
  { supplier, style, sizes, unitCostCents }: ReorderPayload,
  store: { name: string; currency: string; isDemo: boolean },
): string {
  const { pairs, costCents } = reorderTotals({ sizes, unitCostCents });
  // To the cent: the supplier will compare it with an invoice.
  const money = (cents: number) =>
    formatMoney(cents, store.currency, { cents: "always" });
  return [
    ...(store.isDemo ? ["DEMO DATA, not a real order", ""] : []),
    `Order from ${store.name}`,
    `Supplier: ${supplier}`,
    "",
    style,
    ...sizes
      .filter(({ quantity }) => quantity > 0)
      .map(
        ({ size, quantity }) => `Size ${size}: ${countOf(quantity, "pair")}`,
      ),
    "",
    `Total: ${countOf(pairs, "pair")}`,
    `Unit cost: ${money(unitCostCents)}`,
    `Order total: ${money(costCents)} ${store.currency}`,
  ].join("\n");
}
