import "server-only";
import { readDemand } from "@/features/missed-demand/read-demand";
import { mapPosting, mapShiftRow } from "@/features/schedule/map-rows";
import type { CurrentStore, Viewer } from "@/lib/auth/current-store";
import {
  comingUpDays,
  nextWeekStart,
  type AgendaItem,
} from "@/lib/domain/coming-up";
import { floorNow, type FloorNow } from "@/lib/domain/floor-now";
import {
  buildKpis,
  kpiHistoryRange,
  parseCashPoints,
  type KpiPeriod,
  type Kpis,
} from "@/lib/domain/kpis";
import { demandByDay } from "@/lib/domain/missed-demand";
import { weekStatus } from "@/lib/domain/schedule-status";
import type { ForecastHour } from "@/lib/domain/schedule-types";
import { timeAgo } from "@/lib/domain/today-words";
import { addDays } from "@/lib/time/calendar-day";
import { dayBounds } from "@/lib/time/zoned";

/**
 * The reads behind the parts of the Today page, one function for each, so that
 * one can fail without the others. All are for owners and managers only.
 *
 * `store_id` repeats what Row Level Security enforces. It also keeps two stores
 * apart for somebody who belongs to both.
 */
type Reader = {
  supabase: Viewer["supabase"];
  store: CurrentStore;
  now: Date;
  /** The calendar day it is now in the store. */
  today: string;
};

export async function readKpis(
  { supabase, store, today }: Reader,
  period: KpiPeriod,
): Promise<Kpis> {
  const { from, to } = kpiHistoryRange(period, today);
  const [days, cash, settings, requests] = await Promise.all([
    supabase
      .from("daily_store_metrics")
      .select(
        "business_date, sales_cents, cogs_cents, missed_demand_cents, missed_demand_requests",
      )
      .eq("store_id", store.id)
      .gte("business_date", from)
      .lte("business_date", to)
      .throwOnError(),
    supabase
      .from("cash_outlook")
      .select("as_of_date, horizon_days, cash_after_bills_cents, daily_points")
      .eq("store_id", store.id)
      .order("as_of_date", { ascending: false })
      .limit(1)
      .maybeSingle()
      .throwOnError(),
    supabase
      .from("stores")
      .select("gross_margin_target_pct")
      .eq("id", store.id)
      .single()
      .throwOnError(),
    readDemand({ supabase, store, today }),
  ]);
  const salesDays = days.data.map((row) => ({
    day: row.business_date,
    salesCents: row.sales_cents,
    cogsCents: row.cogs_cents,
    missedDemandCents: row.missed_demand_cents,
    missedDemandRequests: row.missed_demand_requests,
  }));
  return buildKpis({
    period,
    today,
    days: salesDays,
    // The Missed demand page counts the same requests, so the two agree.
    demand: demandByDay(
      requests,
      today,
      salesDays.map(({ day }) => day),
    ),
    cash: cash.data && {
      asOfDay: cash.data.as_of_date,
      horizonDays: cash.data.horizon_days,
      cashAfterBillsCents: cash.data.cash_after_bills_cents,
      points: parseCashPoints(cash.data.daily_points),
    },
    grossMarginTargetPct: settings.data.gross_margin_target_pct,
  });
}

/** Who is on shift, from the same shifts as the Schedule page. */
export async function readFloor({
  supabase,
  store,
  now,
  today,
}: Reader): Promise<FloorNow> {
  // Up to the end of tomorrow, so that a shift ending at midnight and the next
  // one starting then are both there.
  const until = dayBounds(addDays(today, 1), store.timeZone).end;
  const [shifts, employees] = await Promise.all([
    supabase
      .from("shifts")
      .select(
        "id, employee_id, starts_at, ends_at, break_minutes, note, status, source, published_at",
      )
      .eq("store_id", store.id)
      .gt("ends_at", now.toISOString())
      .lt("starts_at", until.toISOString())
      .throwOnError(),
    supabase
      .from("employees")
      .select("id, full_name")
      .eq("store_id", store.id)
      .throwOnError(),
  ]);
  return floorNow(
    shifts.data.map(mapShiftRow),
    employees.data.map(({ id, full_name }) => ({ id, fullName: full_name })),
    now,
    store.timeZone,
  );
}

export type ActivityRow = {
  id: string;
  /** The bold start of the line: "Priya". */
  actor: string;
  text: string;
  /** "20 min ago", and the same moment for a machine to read. */
  ago: string;
  at: string;
};

export async function readActivity({
  supabase,
  store,
  now,
}: Reader): Promise<ActivityRow[]> {
  const { data } = await supabase
    .from("activity_events")
    .select("id, actor_name, verb, summary, occurred_at")
    .eq("store_id", store.id)
    .lte("occurred_at", now.toISOString())
    .order("occurred_at", { ascending: false })
    .limit(5)
    .throwOnError();
  return data.map(({ id, actor_name, verb, summary, occurred_at }) => ({
    id,
    actor: actor_name,
    text: summary ? `${verb} ${summary}` : verb,
    ago: timeAgo(new Date(occurred_at), now, store.timeZone),
    at: occurred_at,
  }));
}

/** The forecast of the days "Coming up" looks at. */
export async function readForecast({
  supabase,
  store,
  today,
}: Reader): Promise<ForecastHour[]> {
  const { from, to } = comingUpDays(today);
  const { data } = await supabase
    .from("demand_forecast_hourly")
    .select(
      "hour_start, expected_transactions, expected_sales_cents, baseline_transactions",
    )
    .eq("store_id", store.id)
    .gte("hour_start", dayBounds(from, store.timeZone).start.toISOString())
    .lt("hour_start", dayBounds(to, store.timeZone).end.toISOString())
    .throwOnError();
  return data.map((row) => ({
    hourStart: new Date(row.hour_start),
    expectedTransactions: row.expected_transactions,
    expectedSalesCents: row.expected_sales_cents,
    baselineTransactions: row.baseline_transactions,
  }));
}

/** Whether the team has been given next week, by the Schedule page's rule. */
export async function readIsNextWeekPosted({
  supabase,
  store,
  today,
}: Reader): Promise<boolean> {
  const { data } = await supabase
    .from("schedule_weeks")
    .select("published_at, removed_since_published")
    .eq("store_id", store.id)
    .eq("week_start_date", nextWeekStart(today, store.weekStartsOn))
    .maybeSingle()
    .throwOnError();
  // Changes since the posting do not matter here, so the shifts are not read.
  return weekStatus([], mapPosting(data)).kind !== "draft";
}

export async function readAgenda({
  supabase,
  store,
  today,
}: Reader): Promise<AgendaItem[]> {
  const { data } = await supabase
    .from("agenda_items")
    .select("id, title, detail, due_on")
    .eq("store_id", store.id)
    .gte("due_on", today)
    .order("due_on")
    .limit(5)
    .throwOnError();
  return data.map(({ id, title, detail, due_on }) => ({
    id,
    title,
    detail,
    dueOn: due_on,
  }));
}
