import "server-only";
import type { CurrentStore, Viewer } from "@/lib/auth/current-store";
import type { PurchaseOrder } from "@/lib/domain/purchasing";
import { everyRow } from "@/lib/supabase/every-row";
import { addDays } from "@/lib/time/calendar-day";

type Reader = {
  supabase: Viewer["supabase"];
  store: CurrentStore;
  /** The calendar day it is now in the store. */
  today: string;
};

/**
 * Every open order, and those that arrived in the last 12 months. What a
 * supplier did before that says little about how it is now.
 *
 * Call it only for an owner or a manager: it holds cost prices.
 */
export async function readOrders({
  supabase,
  store,
  today,
}: Reader): Promise<PurchaseOrder[]> {
  const rows = await everyRow((first, last) =>
    supabase
      .from("purchase_orders")
      .select(
        "id, number, status, ordered_on, expected_on, received_on, supplier:suppliers(id, name), lines:purchase_order_lines(size, quantity, received_quantity, unit_cost_cents, style:styles(name, category))",
      )
      // `store_id` repeats what Row Level Security enforces. It also keeps two
      // stores apart for somebody who belongs to both.
      .eq("store_id", store.id)
      .or(`received_on.is.null,received_on.gte.${addDays(today, -365)}`)
      .order("ordered_on")
      .order("id")
      .range(first, last)
      .throwOnError(),
  );
  return rows.map((row) => ({
    id: row.id,
    number: row.number,
    supplierId: row.supplier.id,
    supplier: row.supplier.name,
    status: row.status,
    orderedOn: row.ordered_on,
    expectedOn: row.expected_on,
    receivedOn: row.received_on,
    lines: row.lines
      .map((line) => ({
        style: line.style.name,
        category: line.style.category,
        size: line.size,
        quantity: line.quantity,
        receivedQuantity: line.received_quantity,
        unitCostCents: line.unit_cost_cents,
      }))
      // The database gives lines in no fixed order.
      .toSorted((a, b) => a.style.localeCompare(b.style, "en")),
  }));
}
