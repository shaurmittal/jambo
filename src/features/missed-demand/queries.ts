import "server-only";
import { requireViewer } from "@/lib/auth/current-store";
import type { DemandRequest } from "@/lib/domain/missed-demand";
import { canManageSchedule } from "@/lib/domain/roles";
import { everyRow } from "@/lib/supabase/every-row";
import { todayInTimeZone } from "@/lib/time/calendar-day";
import { readDemand } from "./read-demand";

/** What the log form knows about a style. */
export type AskableStyle = {
  id: string;
  name: string;
  priceCents: number;
  /** Smallest first. */
  sizes: string[];
};

export type DemandData = {
  /** The last 30 finished days and today, whatever period is shown. */
  requests: DemandRequest[];
  /** The store's catalogue, by name. */
  styles: AskableStyle[];
  /** The calendar day it is now in the store. */
  today: string;
  currency: string;
  /** An IANA name such as "America/New_York". */
  timeZone: string;
};

export type DemandResult =
  | ({ kind: "demand" } & DemandData)
  /** Staff. Nothing was read for them. */
  | { kind: "not_allowed" }
  /** Signed in, but in no store. `StoreGate` already explains that. */
  | { kind: "no_store" };

/**
 * Everything the Missed demand page shows, for both periods at once, so that
 * changing the period needs no second visit to the server.
 *
 * It reads as the person who asks, so Row Level Security applies to every row.
 * It reads cookies, so call it only inside `<Suspense>`.
 */
export async function getDemand(): Promise<DemandResult> {
  const { supabase, membership } = await requireViewer();
  if (!membership) return { kind: "no_store" };
  const { role, store } = membership;
  if (!canManageSchedule(role)) return { kind: "not_allowed" };

  const today = todayInTimeZone(store.timeZone);
  const [requests, styles] = await Promise.all([
    readDemand({ supabase, store, today }),
    everyRow((first, last) =>
      supabase
        .from("styles")
        .select("id, name, price_cents, variants(size)")
        .eq("store_id", store.id)
        .order("name")
        .order("sort_order", { referencedTable: "variants" })
        .range(first, last)
        .throwOnError(),
    ),
  ]);
  return {
    kind: "demand",
    requests,
    styles: styles.map(({ id, name, price_cents, variants }) => ({
      id,
      name,
      priceCents: price_cents,
      sizes: variants.map(({ size }) => size),
    })),
    today,
    currency: store.currency,
    timeZone: store.timeZone,
  };
}
