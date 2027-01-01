import "server-only";
import { readPending } from "@/features/recommendations/read-pending";
import type { PendingRecommendation } from "@/features/recommendations/types";
import { requireViewer } from "@/lib/auth/current-store";
import type { PurchaseOrder } from "@/lib/domain/purchasing";
import { canManageSchedule } from "@/lib/domain/roles";
import { everyRow } from "@/lib/supabase/every-row";
import { todayInTimeZone } from "@/lib/time/calendar-day";
import {
  APPROVED_COLUMNS,
  mapApprovedRows,
  type ApprovedReorder,
} from "./approved-reorders";
import { readOrders } from "./read-orders";

export type PendingReorder = Extract<
  PendingRecommendation,
  { kind: "reorder" }
>;

export type PurchasingData = {
  /** The calendar day it is now in the store. */
  today: string;
  currency: string;
  /** Everyone the store buys from, by name, for the filter. */
  suppliers: { id: string; name: string }[];
  /** The one the page is narrowed to. Then the rest is only about them. */
  supplier: { id: string; name: string } | null;
  pending: PendingReorder[];
  approved: ApprovedReorder[];
  orders: PurchaseOrder[];
};

export type PurchasingResult =
  | ({ kind: "purchasing" } & PurchasingData)
  /** Staff. Nothing was read for them. */
  | { kind: "not_allowed" }
  /** Signed in, but in no store. `StoreGate` already explains that. */
  | { kind: "no_store" };

/**
 * Everything the Purchasing page shows. `supplierParam` is the `supplier` in
 * the address, exactly as Next gives it. One that is not the store's own means
 * no filter.
 *
 * It finds out who is asking by itself and reads cookies, so call it only
 * inside `<Suspense>`.
 */
export async function getPurchasing(
  supplierParam: string | string[] | undefined,
): Promise<PurchasingResult> {
  const { supabase, membership } = await requireViewer();
  if (!membership) return { kind: "no_store" };
  const { role, store } = membership;
  if (!canManageSchedule(role)) return { kind: "not_allowed" };

  const today = todayInTimeZone(store.timeZone);
  const [suppliers, pending, approved, orders] = await Promise.all([
    everyRow((first, last) =>
      supabase
        .from("suppliers")
        .select("id, name")
        .eq("store_id", store.id)
        .order("name")
        .order("id")
        .range(first, last)
        .throwOnError(),
    ),
    readPending({ supabase, store }),
    everyRow((first, last) =>
      supabase
        .from("recommendations")
        .select(APPROVED_COLUMNS)
        .eq("store_id", store.id)
        .eq("kind", "reorder")
        .in("status", ["approved", "edited"])
        .order("id")
        .range(first, last)
        .throwOnError(),
    ),
    readOrders({ supabase, store, today }),
  ]);

  const supplier = suppliers.find(({ id }) => id === supplierParam) ?? null;
  // A suggestion knows its supplier by name, an order by id.
  const isShown = (name: string) => !supplier || supplier.name === name;
  return {
    kind: "purchasing",
    today,
    currency: store.currency,
    suppliers: suppliers,
    supplier,
    pending: pending
      .filter((one): one is PendingReorder => one.kind === "reorder")
      .filter(({ payload }) => isShown(payload.supplier)),
    approved: mapApprovedRows(approved, store).filter(({ payload }) =>
      isShown(payload.supplier),
    ),
    orders: orders.filter(
      ({ supplierId }) => !supplier || supplier.id === supplierId,
    ),
  };
}
