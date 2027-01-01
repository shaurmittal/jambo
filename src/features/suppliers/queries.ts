import "server-only";
import { readOrders } from "@/features/purchasing/read-orders";
import { requireViewer } from "@/lib/auth/current-store";
import type { PurchaseOrder } from "@/lib/domain/purchasing";
import { canManageSchedule } from "@/lib/domain/roles";
import type { Bill, Supplier } from "@/lib/domain/suppliers";
import { everyRow } from "@/lib/supabase/every-row";
import { todayInTimeZone } from "@/lib/time/calendar-day";

export type SuppliersData = {
  /** The calendar day it is now in the store. */
  today: string;
  currency: string;
  suppliers: Supplier[];
  /** The open ones, and those that arrived in the last 12 months. */
  orders: PurchaseOrder[];
  /** Every bill that is not paid yet, whoever it goes to. */
  bills: Bill[];
};

export type SuppliersResult =
  | ({ kind: "suppliers" } & SuppliersData)
  /** Staff. Nothing was read for them. */
  | { kind: "not_allowed" }
  /** Signed in, but in no store. `StoreGate` already explains that. */
  | { kind: "no_store" };

/**
 * Everything the Suppliers page shows. It finds out who is asking by itself and
 * reads cookies, so call it only inside `<Suspense>`.
 */
export async function getSuppliers(): Promise<SuppliersResult> {
  const { supabase, membership } = await requireViewer();
  if (!membership) return { kind: "no_store" };
  const { role, store } = membership;
  if (!canManageSchedule(role)) return { kind: "not_allowed" };

  const today = todayInTimeZone(store.timeZone);
  // `store_id` repeats what Row Level Security enforces. It also keeps two
  // stores apart for somebody who belongs to both.
  const [suppliers, orders, bills] = await Promise.all([
    everyRow((first, last) =>
      supabase
        .from("suppliers")
        .select(
          "id, name, lead_time_days, payment_terms_days, minimum_order_cents, order_email, notes",
        )
        .eq("store_id", store.id)
        .order("name")
        .order("id")
        .range(first, last)
        .throwOnError(),
    ),
    readOrders({ supabase, store, today }),
    everyRow((first, last) =>
      supabase
        .from("bills")
        .select(
          "id, payee, kind, amount_cents, due_on, paid_on, supplier_id, order:purchase_orders(number)",
        )
        .eq("store_id", store.id)
        .is("paid_on", null)
        .order("due_on")
        .order("id")
        .range(first, last)
        .throwOnError(),
    ),
  ]);

  return {
    kind: "suppliers",
    today,
    currency: store.currency,
    suppliers: suppliers.map((row) => ({
      id: row.id,
      name: row.name,
      leadTimeDays: row.lead_time_days,
      paymentTermsDays: row.payment_terms_days,
      minimumOrderCents: row.minimum_order_cents,
      orderEmail: row.order_email,
      notes: row.notes,
    })),
    orders,
    bills: bills.map((row) => ({
      id: row.id,
      payee: row.payee,
      kind: row.kind,
      amountCents: row.amount_cents,
      dueOn: row.due_on,
      paidOn: row.paid_on,
      supplierId: row.supplier_id,
      orderNumber: row.order?.number ?? null,
    })),
  };
}
