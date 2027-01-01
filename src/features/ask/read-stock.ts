import "server-only";
import type { CurrentStore, Viewer } from "@/lib/auth/current-store";
import type { StyleName } from "@/lib/domain/ask/find-style";
import type { StockStyle } from "@/lib/domain/stock";
import { everyRow } from "@/lib/supabase/every-row";

type Reader = { supabase: Viewer["supabase"]; store: CurrentStore };

/** What the store carries, to recognise a name in a question. */
export async function readStyleNames({
  supabase,
  store,
}: Reader): Promise<StyleName[]> {
  return everyRow((first, last) =>
    supabase
      .from("styles")
      .select("id, name")
      // `store_id` repeats what Row Level Security enforces. It also keeps two
      // stores apart for somebody who belongs to both.
      .eq("store_id", store.id)
      .order("name")
      .range(first, last)
      .throwOnError(),
  );
}

/** Styles with their sizes, for the functions the Stock page uses. */
export async function readStockStyles({
  supabase,
  store,
}: Reader): Promise<StockStyle[]> {
  const rows = await everyRow((first, last) =>
    supabase
      .from("styles")
      .select(
        "id, name, category, price_cents, unit_cost_cents, first_stocked_on, last_sold_on, supplier:suppliers(name), variants(size, on_hand, sold_last_28_days)",
      )
      .eq("store_id", store.id)
      .order("name")
      .order("sort_order", { referencedTable: "variants" })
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
  }));
}
