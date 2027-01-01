import "server-only";
import { readDemand } from "@/features/missed-demand/read-demand";
import { readPending } from "@/features/recommendations/read-pending";
import {
  requireViewer,
  type CurrentStore,
  type Viewer,
} from "@/lib/auth/current-store";
import type { DemandRequest } from "@/lib/domain/missed-demand";
import { unitsOf } from "@/lib/domain/purchasing";
import { canManageSchedule } from "@/lib/domain/roles";
import type { StockStyle, WeekOfSales } from "@/lib/domain/stock";
import { everyRow } from "@/lib/supabase/every-row";
import { todayInTimeZone } from "@/lib/time/calendar-day";

/** What is still to come of one style on one open order. */
export type StyleOrder = {
  id: string;
  /** "PO-1042". */
  number: string;
  expectedOn: string;
  toCome: number;
};

/** A style with everything its side sheet shows. */
export type StockItem = StockStyle & {
  /** The last 12 full weeks, oldest first. */
  weeks: WeekOfSales[];
  /** Open orders with some of this style still to come, the next one first. */
  orders: StyleOrder[];
  /** What customers asked for in the last 30 finished days and today. */
  requests: DemandRequest[];
  /** The titles of what Jambo suggests for it and nobody has decided yet. */
  suggestions: { id: string; title: string }[];
};

export type StockData = {
  items: StockItem[];
  /** The calendar day it is now in the store. */
  today: string;
  currency: string;
};

export type StockResult =
  | ({ kind: "stock" } & StockData)
  /** Staff. Nothing was read for them. */
  | { kind: "not_allowed" }
  /** Signed in, but in no store. `StoreGate` already explains that. */
  | { kind: "no_store" };

type Reader = {
  supabase: Viewer["supabase"];
  store: CurrentStore;
  today: string;
};

/**
 * Everything the Stock page shows, for every style at once, so that filtering
 * and opening a style need no second visit to the server.
 *
 * It reads as the person who asks, so Row Level Security applies to every row.
 * It reads cookies, so call it only inside `<Suspense>`.
 */
export async function getStock(): Promise<StockResult> {
  const { supabase, membership } = await requireViewer();
  if (!membership) return { kind: "no_store" };
  const { role, store } = membership;
  if (!canManageSchedule(role)) return { kind: "not_allowed" };

  const today = todayInTimeZone(store.timeZone);
  const reader = { supabase, store, today };
  const [styles, orders, requests, pending] = await Promise.all([
    readStyles(reader),
    readOpenOrders(reader),
    readDemand(reader),
    readPending(reader),
  ]);

  return {
    kind: "stock",
    today,
    currency: store.currency,
    items: styles.map((style) => ({
      ...style,
      orders: orders.flatMap(({ lines, ...order }) => {
        const own = lines.filter(({ styleId }) => styleId === style.id);
        const { toCome } = unitsOf(own);
        return toCome > 0 ? [{ ...order, toCome }] : [];
      }),
      requests: requests.filter(({ styleId }) => styleId === style.id),
      suggestions: pending.flatMap((one) =>
        // A suggestion knows its style by name. Names are unique in a store.
        one.kind !== "add_shift" && one.payload.style === style.name
          ? [{ id: one.id, title: one.title }]
          : [],
      ),
    })),
  };
}

/**
 * The styles with their sizes and weekly sales. Supabase limits how many rows
 * one answer may have, but not how many are nested in a row, so asking for the
 * sizes with their style can never leave some out.
 */
async function readStyles({
  supabase,
  store,
}: Reader): Promise<Omit<StockItem, "orders" | "requests" | "suggestions">[]> {
  const rows = await everyRow((first, last) =>
    supabase
      .from("styles")
      .select(
        "id, name, category, price_cents, unit_cost_cents, first_stocked_on, last_sold_on, supplier:suppliers(name), variants(size, on_hand, sold_last_28_days), style_weekly_sales(week_start_date, units)",
      )
      .eq("store_id", store.id)
      .order("name")
      .order("sort_order", { referencedTable: "variants" })
      .order("week_start_date", { referencedTable: "style_weekly_sales" })
      .range(first, last)
      .throwOnError(),
  );
  return rows.map((row) => ({
    id: row.id,
    name: row.name,
    supplier: row.supplier.name,
    category: row.category,
    priceCents: row.price_cents,
    unitCostCents: row.unit_cost_cents,
    firstStockedOn: row.first_stocked_on,
    lastSoldOn: row.last_sold_on,
    sizes: row.variants.map(({ size, on_hand, sold_last_28_days }) => ({
      size,
      onHand: on_hand,
      soldLast28Days: sold_last_28_days,
    })),
    weeks: row.style_weekly_sales.map(({ week_start_date, units }) => ({
      weekStart: week_start_date,
      units,
    })),
  }));
}

async function readOpenOrders({ supabase, store }: Reader) {
  const rows = await everyRow((first, last) =>
    supabase
      .from("purchase_orders")
      .select(
        "id, number, expected_on, purchase_order_lines(style_id, quantity, received_quantity)",
      )
      .eq("store_id", store.id)
      .in("status", ["sent", "part_received"])
      .order("expected_on")
      .order("id")
      .range(first, last)
      .throwOnError(),
  );
  return rows.map((row) => ({
    id: row.id,
    number: row.number,
    expectedOn: row.expected_on,
    lines: row.purchase_order_lines.map((line) => ({
      styleId: line.style_id,
      quantity: line.quantity,
      receivedQuantity: line.received_quantity,
    })),
  }));
}
