import "server-only";
import type { CurrentStore, Viewer } from "@/lib/auth/current-store";
import {
  parseCashPoints,
  type CashOutlook,
  type DailyMetrics,
  type DayRange,
} from "@/lib/domain/kpis";
import {
  buildStatement,
  cashAhead,
  profitHistoryRange,
  STYLE_PROFIT_WEEKS,
  weeklyGrossProfit,
  type CashAhead,
  type ProfitWeek,
  type Statement,
  type StyleCost,
  type StyleWeek,
} from "@/lib/domain/profit";
import { everyRow } from "@/lib/supabase/every-row";
import { addDays } from "@/lib/time/calendar-day";

/**
 * The reads behind Profit and loss, one function for each part, so that one can
 * fail without the others. Ask Jambo uses the same ones. All are for owners and
 * managers only.
 *
 * `store_id` repeats what Row Level Security enforces. It also keeps two stores
 * apart for somebody who belongs to both.
 */
export type ProfitReader = {
  supabase: Viewer["supabase"];
  store: CurrentStore;
  /** The calendar day it is now in the store. */
  today: string;
};

async function readDays(
  { supabase, store }: ProfitReader,
  { from, to }: DayRange,
): Promise<DailyMetrics[]> {
  const { data } = await supabase
    .from("daily_store_metrics")
    .select(
      "business_date, sales_cents, cogs_cents, missed_demand_cents, missed_demand_requests",
    )
    .eq("store_id", store.id)
    .gte("business_date", from)
    .lte("business_date", to)
    .throwOnError();
  return data.map((row) => ({
    day: row.business_date,
    salesCents: row.sales_cents,
    cogsCents: row.cogs_cents,
    missedDemandCents: row.missed_demand_cents,
    missedDemandRequests: row.missed_demand_requests,
  }));
}

export type Earnings = {
  /** `null` when no sales are recorded for the last 30 days. */
  statement: Statement | null;
  weeks: ProfitWeek[];
};

export async function readEarnings(reader: ProfitReader): Promise<Earnings> {
  const { supabase, store, today } = reader;
  const range = profitHistoryRange(today);
  const [days, expenses] = await Promise.all([
    readDays(reader, range),
    everyRow((from, to) =>
      supabase
        .from("expenses")
        .select("category, spent_on, amount_cents, note")
        .eq("store_id", store.id)
        .gte("spent_on", range.from)
        .lte("spent_on", range.to)
        .order("id")
        .range(from, to)
        .throwOnError(),
    ),
  ]);
  return {
    statement: buildStatement({
      today,
      days,
      expenses: expenses.map((row) => ({
        category: row.category,
        day: row.spent_on,
        amountCents: row.amount_cents,
        note: row.note,
      })),
    }),
    weeks: weeklyGrossProfit(days, today),
  };
}

/** What each style costs and what it sold in the newest weeks on record. */
export async function readStyleSales({
  supabase,
  store,
  today,
}: ProfitReader): Promise<{
  styles: StyleCost[];
  weeks: StyleWeek[];
  today: string;
}> {
  const [styles, weeks] = await Promise.all([
    everyRow((from, to) =>
      supabase
        .from("styles")
        .select("id, name, unit_cost_cents")
        .eq("store_id", store.id)
        .order("id")
        .range(from, to)
        .throwOnError(),
    ),
    everyRow((from, to) =>
      supabase
        .from("style_weekly_sales")
        .select("style_id, week_start_date, units, sales_cents")
        .eq("store_id", store.id)
        // Two weeks more than are shown, in case the newest are not in yet.
        .gte("week_start_date", addDays(today, -7 * (STYLE_PROFIT_WEEKS + 2)))
        .order("id")
        .range(from, to)
        .throwOnError(),
    ),
  ]);
  return {
    today,
    styles: styles.map((row) => ({
      id: row.id,
      name: row.name,
      unitCostCents: row.unit_cost_cents,
    })),
    weeks: weeks.map((row) => ({
      styleId: row.style_id,
      weekStart: row.week_start_date,
      units: row.units,
      salesCents: row.sales_cents,
    })),
  };
}

async function readOutlook({
  supabase,
  store,
}: ProfitReader): Promise<CashOutlook | null> {
  const { data } = await supabase
    .from("cash_outlook")
    .select("as_of_date, horizon_days, cash_after_bills_cents, daily_points")
    .eq("store_id", store.id)
    .order("as_of_date", { ascending: false })
    .limit(1)
    .maybeSingle()
    .throwOnError();
  return (
    data && {
      asOfDay: data.as_of_date,
      horizonDays: data.horizon_days,
      cashAfterBillsCents: data.cash_after_bills_cents,
      points: parseCashPoints(data.daily_points),
    }
  );
}

export async function readCashAhead(reader: ProfitReader): Promise<CashAhead> {
  const { supabase, store, today } = reader;
  const [cash, bills] = await Promise.all([
    readOutlook(reader),
    everyRow((from, to) =>
      supabase
        .from("bills")
        .select("id, payee, kind, amount_cents, due_on, paid_on")
        .eq("store_id", store.id)
        .is("paid_on", null)
        .order("id")
        .range(from, to)
        .throwOnError(),
    ),
  ]);
  return cashAhead({
    today,
    cash,
    bills: bills.map((row) => ({
      id: row.id,
      payee: row.payee,
      kind: row.kind,
      amountCents: row.amount_cents,
      dueOn: row.due_on,
      paidOn: row.paid_on,
    })),
  });
}
