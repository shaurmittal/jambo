/**
 * Reading one schedule week from the database.
 *
 * The demo seed calls this too, so that the staffing rule works on exactly what
 * the page would show. Plain Node runs the seed and cannot follow "@/", so
 * whatever is not only a type is imported by its own path, and there is no
 * "server-only" here. Nothing in this file is secret: it reads with the client
 * it is given, and what that client may see is up to Row Level Security.
 */
import type { CurrentStore, Viewer } from "@/lib/auth/current-store";
import type { WeekViewInput } from "@/lib/domain/schedule-view";
import { canManageSchedule, type StoreRole } from "../../lib/domain/roles.ts";
import { addDays } from "../../lib/time/calendar-day.ts";
import { dayBounds, weekBounds } from "../../lib/time/zoned.ts";
import { mapScheduleRows } from "./map-rows.ts";

/** Who is reading, as `getViewer` and `requireViewer` say it. */
export type WeekReader = {
  supabase: Viewer["supabase"];
  role: StoreRole;
  store: CurrentStore;
};

/**
 * Everything `buildWeekView` and the schedule rules need for one week, read as
 * the person who is signed in. The Schedule page, the edit form of a staffing
 * suggestion and "Check coverage" all read a week here, so they can never
 * disagree about it.
 *
 * `today` is the calendar day it is now in the store.
 */
export async function readWeekInput(
  { supabase, role, store }: WeekReader,
  weekStart: string,
  today: string,
): Promise<WeekViewInput> {
  const { timeZone } = store;

  // One day extra on each side, so that closing late on Sunday and opening
  // early on Monday is noticed even though a new week starts in between.
  const dayBefore = addDays(weekStart, -1);
  const dayAfter = addDays(weekStart, 7);
  const forecastWeek = weekBounds(weekStart, timeZone);

  // Supabase returns at most 1000 rows for one request and does not say when it
  // leaves some out. A week is far below that: a team of 30 has about 200
  // shifts and 200 availability rows, and a forecast has at most 169 hours.
  //
  // `store_id` repeats what Row Level Security enforces. It also keeps two
  // stores apart for somebody who belongs to both.
  const [
    storeHours,
    employees,
    pay,
    availability,
    timeOff,
    shifts,
    forecast,
    posting,
  ] = await Promise.all([
    supabase
      .from("store_hours")
      .select("weekday, opens_at, closes_at, is_closed")
      .eq("store_id", store.id)
      .throwOnError(),
    // People who have left too: an old week still has their shifts, and the
    // checks refuse a shift whose person they do not know.
    supabase
      .from("employees")
      .select("id, full_name, role_title, max_weekly_hours, color, is_active")
      .eq("store_id", store.id)
      .throwOnError(),
    // Staff may not see pay, so for them it is not even asked for. The
    // database would refuse anyway.
    canManageSchedule(role)
      ? supabase
          .from("employee_pay")
          .select("employee_id, hourly_rate_cents")
          .eq("store_id", store.id)
          .throwOnError()
      : null,
    supabase
      .from("employee_availability")
      .select("employee_id, weekday, available_from, available_to")
      .eq("store_id", store.id)
      .throwOnError(),
    // Any time off that touches these days, even if it began long before. The
    // reason is left out, because staff get these rows too.
    supabase
      .from("time_off")
      .select("employee_id, starts_on, ends_on")
      .eq("store_id", store.id)
      .lte("starts_on", dayAfter)
      .gte("ends_on", dayBefore)
      .throwOnError(),
    supabase
      .from("shifts")
      .select(
        "id, employee_id, starts_at, ends_at, break_minutes, note, status, source, published_at",
      )
      .eq("store_id", store.id)
      .gte("starts_at", dayBounds(dayBefore, timeZone).start.toISOString())
      .lt("starts_at", dayBounds(dayAfter, timeZone).end.toISOString())
      .throwOnError(),
    supabase
      .from("demand_forecast_hourly")
      .select(
        "hour_start, expected_transactions, expected_sales_cents, baseline_transactions",
      )
      .eq("store_id", store.id)
      .gte("hour_start", forecastWeek.start.toISOString())
      .lt("hour_start", forecastWeek.end.toISOString())
      .throwOnError(),
    supabase
      .from("schedule_weeks")
      .select("published_at, removed_since_published")
      .eq("store_id", store.id)
      .eq("week_start_date", weekStart)
      .maybeSingle()
      .throwOnError(),
  ]);

  return mapScheduleRows(
    {
      storeHours: storeHours.data,
      employees: employees.data,
      pay: pay && pay.data,
      availability: availability.data,
      timeOff: timeOff.data,
      shifts: shifts.data,
      forecast: forecast.data,
      posting: posting.data,
    },
    { weekStart, today, role, store },
  );
}
