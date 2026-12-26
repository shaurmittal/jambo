import "server-only";
import { requireViewer } from "@/lib/auth/current-store";
import { canManageSchedule } from "@/lib/domain/roles";
import type { WeekViewInput } from "@/lib/domain/schedule-view";
import type { SavedTimeOff } from "@/lib/domain/time-off";
import { resolveWeekParam } from "@/lib/domain/week-param";
import { addDays, todayInTimeZone } from "@/lib/time/calendar-day";
import { dayBounds, weekBounds } from "@/lib/time/zoned";
import { mapScheduleRows, mapTeamTimeOff } from "./map-rows";

export type ScheduleWeek = {
  /** For example "USD". */
  currency: string;
  /** May this person change the schedule and see pay? */
  canManage: boolean;
  /** Everything `buildWeekView` needs to work out the page. */
  input: WeekViewInput;
  /**
   * Everybody's current and upcoming time off, whatever week is shown, for the
   * team sheet. `null` for staff: they have no team sheet, and it holds the
   * reasons.
   */
  teamTimeOff: SavedTimeOff[] | null;
};

export type ScheduleWeekResult =
  | ({ kind: "week" } & ScheduleWeek)
  /** Go to this week's address. `null` is the page without `?week=`. */
  | { kind: "redirect"; weekStart: string | null }
  /** Signed in, but in no store. `StoreGate` already explains that. */
  | { kind: "no_store" };

/**
 * Everything the Schedule page needs for one week. `weekParam` is the `week`
 * in the address, exactly as Next gives it.
 *
 * It finds out who is asking by itself and reads as that person, so Row Level
 * Security applies to every row. It reads cookies, so call it only inside
 * `<Suspense>`.
 */
export async function getScheduleWeek(
  weekParam: string | string[] | undefined,
): Promise<ScheduleWeekResult> {
  const { supabase, membership } = await requireViewer();
  if (!membership) return { kind: "no_store" };

  const { role, store } = membership;
  const { timeZone } = store;
  const today = todayInTimeZone(timeZone);
  const week = resolveWeekParam(weekParam, today, store.weekStartsOn);
  if (week.kind === "redirect") return week;

  const { weekStart } = week;
  const canManage = canManageSchedule(role);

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
    teamTimeOff,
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
    canManage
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
    // For the team sheet, with the reasons. Like pay, it is not even asked for
    // when staff are looking.
    canManage
      ? supabase
          .from("time_off")
          .select("id, employee_id, starts_on, ends_on, reason")
          .eq("store_id", store.id)
          .gte("ends_on", today)
          .order("starts_on")
          .throwOnError()
      : null,
  ]);

  return {
    kind: "week",
    currency: store.currency,
    canManage,
    teamTimeOff: teamTimeOff && mapTeamTimeOff(teamTimeOff.data),
    input: mapScheduleRows(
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
    ),
  };
}
