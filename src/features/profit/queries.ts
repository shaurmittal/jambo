import "server-only";
import { part, type Part } from "@/features/today/part";
import { requireViewer } from "@/lib/auth/current-store";
import {
  styleProfits,
  type CashAhead,
  type StyleProfits,
} from "@/lib/domain/profit";
import { canManageSchedule } from "@/lib/domain/roles";
import { todayInTimeZone } from "@/lib/time/calendar-day";
import {
  readCashAhead,
  readEarnings,
  readStyleSales,
  type Earnings,
} from "./read";

export type ProfitData = {
  /** For example "USD". */
  currency: string;
  earnings: Part<Earnings>;
  styles: Part<StyleProfits | null>;
  cash: Part<CashAhead>;
};

export type ProfitResult =
  | ({ kind: "profit" } & ProfitData)
  /** Staff. Nothing was read. */
  | { kind: "not_allowed" }
  /** Signed in, but in no store. `StoreGate` already explains that. */
  | { kind: "no_store" };

/**
 * Everything Profit and loss shows. It finds out who is asking by itself and
 * reads as that person. It reads cookies, so call it only inside `<Suspense>`.
 */
export async function getProfit(): Promise<ProfitResult> {
  const { supabase, membership } = await requireViewer();
  if (!membership) return { kind: "no_store" };
  const { role, store } = membership;
  if (!canManageSchedule(role)) return { kind: "not_allowed" };

  const reader = { supabase, store, today: todayInTimeZone(store.timeZone) };
  const [earnings, styles, cash] = await Promise.all([
    part(readEarnings(reader)),
    part(readStyleSales(reader).then(styleProfits)),
    part(readCashAhead(reader)),
  ]);
  return { kind: "profit", currency: store.currency, earnings, styles, cash };
}
