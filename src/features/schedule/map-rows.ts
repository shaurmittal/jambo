/**
 * Turns the database rows of one week into the shapes the schedule rules work
 * on. It is on its own, away from the query, so it can be tested without a
 * database.
 *
 * Three things change on the way. Names go from `starts_at` to `startsAt`.
 * Instants go from text to `Date`. Days and times of day stay the text the
 * database wrote ("2026-12-26", "10:00:00"), because they belong to the store's
 * calendar and are not moments.
 *
 * The demo seed reads a week through here too, with plain Node, which cannot
 * follow "@/". So whatever is not only a type is imported by its own path.
 */
import type { CurrentStore } from "@/lib/auth/current-store";
import { canManageSchedule, type StoreRole } from "../../lib/domain/roles.ts";
import type {
  HourlyRates,
  PlannedShift,
  WeekPosting,
} from "@/lib/domain/schedule-types";
import type { WeekViewInput } from "@/lib/domain/schedule-view";
import type { SavedTimeOff } from "@/lib/domain/time-off";
import type { Tables } from "@/lib/supabase/database.types";

/** Only the columns the page asks for, so nothing else can slip through. */
export type ScheduleRows = {
  storeHours: Pick<
    Tables<"store_hours">,
    "weekday" | "opens_at" | "closes_at" | "is_closed"
  >[];
  employees: Pick<
    Tables<"employees">,
    | "id"
    | "full_name"
    | "role_title"
    | "max_weekly_hours"
    | "color"
    | "is_active"
  >[];
  /** `null` when pay was not asked for, because this person may not see it. */
  pay:
    Pick<Tables<"employee_pay">, "employee_id" | "hourly_rate_cents">[] | null;
  availability: Pick<
    Tables<"employee_availability">,
    "employee_id" | "weekday" | "available_from" | "available_to"
  >[];
  timeOff: Pick<Tables<"time_off">, "employee_id" | "starts_on" | "ends_on">[];
  shifts: Pick<
    Tables<"shifts">,
    | "id"
    | "employee_id"
    | "starts_at"
    | "ends_at"
    | "break_minutes"
    | "note"
    | "status"
    | "source"
    | "published_at"
  >[];
  forecast: Pick<
    Tables<"demand_forecast_hourly">,
    | "hour_start"
    | "expected_transactions"
    | "expected_sales_cents"
    | "baseline_transactions"
  >[];
  posting: Pick<
    Tables<"schedule_weeks">,
    "published_at" | "removed_since_published"
  > | null;
};

type MapContext = {
  weekStart: string;
  /** The calendar day it is now in the store. */
  today: string;
  role: StoreRole;
  store: CurrentStore;
};

export function mapScheduleRows(
  rows: ScheduleRows,
  { weekStart, today, role, store }: MapContext,
): WeekViewInput {
  return {
    weekStart,
    today,
    settings: {
      timeZone: store.timeZone,
      weekStartsOn: store.weekStartsOn,
      minStaffOnFloor: store.minStaffOnFloor,
      transactionsPerStaffHour: store.transactionsPerStaffHour,
      overtimeWeeklyHours: store.overtimeWeeklyHours,
      minRestHours: store.minRestHours,
      laborTargetPct: store.laborTargetPct,
    },
    ...mapCheckRows(rows),
    rates: ratesFor(role, rows.pay),
    forecastHours: rows.forecast.map((row) => ({
      hourStart: new Date(row.hour_start),
      expectedTransactions: row.expected_transactions,
      expectedSalesCents: row.expected_sales_cents,
      baselineTransactions: row.baseline_transactions,
    })),
    posting: mapPosting(rows.posting),
  };
}

/** The record of a week having been posted, or `null` if it never was. */
export function mapPosting(row: ScheduleRows["posting"]): WeekPosting | null {
  return (
    row && {
      publishedAt: new Date(row.published_at),
      removedSincePublished: row.removed_since_published,
    }
  );
}

/**
 * The rows the shift checks need. The page has them for the whole team, and a
 * Server Action only for the person whose shift is being saved.
 */
export function mapCheckRows(
  rows: Pick<
    ScheduleRows,
    "storeHours" | "employees" | "shifts" | "availability" | "timeOff"
  >,
) {
  return {
    openingHours: rows.storeHours.map((row) => ({
      weekday: row.weekday,
      opensAt: row.opens_at,
      closesAt: row.closes_at,
      isClosed: row.is_closed,
    })),
    employees: rows.employees.map((row) => ({
      id: row.id,
      fullName: row.full_name,
      roleTitle: row.role_title,
      maxWeeklyHours: row.max_weekly_hours,
      color: row.color,
      isActive: row.is_active,
    })),
    shifts: rows.shifts.map(mapShiftRow),
    availability: rows.availability.map((row) => ({
      employeeId: row.employee_id,
      weekday: row.weekday,
      from: row.available_from,
      to: row.available_to,
    })),
    timeOff: rows.timeOff.map((row) => ({
      employeeId: row.employee_id,
      startsOn: row.starts_on,
      endsOn: row.ends_on,
    })),
  };
}

/** Time off as the team sheet lists it. */
export function mapTeamTimeOff(
  rows: Pick<
    Tables<"time_off">,
    "id" | "employee_id" | "starts_on" | "ends_on" | "reason"
  >[],
): SavedTimeOff[] {
  return rows.map((row) => ({
    id: row.id,
    employeeId: row.employee_id,
    startsOn: row.starts_on,
    endsOn: row.ends_on,
    reason: row.reason,
  }));
}

export function mapShiftRow(row: ScheduleRows["shifts"][number]): PlannedShift {
  return {
    id: row.id,
    employeeId: row.employee_id,
    startsAt: new Date(row.starts_at),
    endsAt: new Date(row.ends_at),
    breakMinutes: row.break_minutes,
    note: row.note,
    status: row.status,
    source: row.source,
    publishedAt: row.published_at === null ? null : new Date(row.published_at),
  };
}

/**
 * Everyone's hourly pay, or `null` for someone who may not see pay.
 *
 * The role decides, never the rows. The database gives staff an empty list, and
 * so does a store whose owner has not typed in any pay yet. Only the role tells
 * the two apart, and `null` is what keeps every cost off the page.
 */
function ratesFor(
  role: StoreRole,
  pay: ScheduleRows["pay"],
): HourlyRates | null {
  if (!canManageSchedule(role)) return null;
  return Object.fromEntries(
    (pay ?? []).map((row) => [row.employee_id, row.hourly_rate_cents]),
  );
}
