import "server-only";
import type { CurrentStore, Viewer } from "@/lib/auth/current-store";
import { demandRange, type DemandRequest } from "@/lib/domain/missed-demand";
import { everyRow } from "@/lib/supabase/every-row";
import { businessDayOf, dayBounds } from "@/lib/time/zoned";

/**
 * What customers asked for in the last 30 finished days and today, newest
 * first. Call it only for an owner or a manager. Staff get no rows anyway.
 *
 * `store_id` repeats what Row Level Security enforces. It also keeps two stores
 * apart for somebody who belongs to both.
 */
export async function readDemand({
  supabase,
  store,
  today,
}: {
  supabase: Viewer["supabase"];
  store: CurrentStore;
  /** The calendar day it is now in the store. */
  today: string;
}): Promise<DemandRequest[]> {
  const { from } = demandRange("month", today);
  const rows = await everyRow((first, last) =>
    supabase
      .from("demand_requests")
      .select(
        "id, requested_at, style_id, style_name, size, outcome, bought_instead, value_cents, logged_by_name",
      )
      .eq("store_id", store.id)
      .gte("requested_at", dayBounds(from, store.timeZone).start.toISOString())
      .order("requested_at", { ascending: false })
      // The ids settle a tie, so the order is always the same.
      .order("id")
      .range(first, last)
      .throwOnError(),
  );
  return rows.map((row) => ({
    id: row.id,
    day: businessDayOf(new Date(row.requested_at), store.timeZone),
    requestedAt: row.requested_at,
    styleId: row.style_id,
    styleName: row.style_name,
    size: row.size,
    outcome: row.outcome,
    boughtInstead: row.bought_instead,
    valueCents: row.value_cents,
    loggedBy: row.logged_by_name,
  }));
}
