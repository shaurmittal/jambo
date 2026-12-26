/**
 * The seeded Northside week as the Schedule page's input. Only tests use this.
 *
 * It does the job the page's query does for real: turn database rows into the
 * shapes the rules work on, and pick the shifts of one week plus a day either
 * side.
 */
import { demoStores } from "../../demo/accounts.ts";
import {
  buildDemoSchedule,
  demoEmployees,
  demoWeeks,
  type DemoEmployeeKey,
  type DemoSchedule,
  type DemoStoreFacts,
} from "../../demo/schedule.ts";
import { addDays, weekdayOf } from "../../time/calendar-day.ts";
import { zonedTimeToUtc } from "../../time/zoned.ts";
import type { PlannedShift, WeekPosting } from "../schedule-types.ts";
import type { WeekViewInput } from "../schedule-view.ts";
import { shiftsStartingIn } from "../shifts.ts";

export const TIME_ZONE = "America/New_York";

const northside: DemoStoreFacts = {
  storeId: demoStores.northside.storeId,
  timeZone: TIME_ZONE,
  weekStartsOn: 1,
  openingHours: [0, 1, 2, 3, 4, 5, 6].map((weekday) => ({
    weekday,
    opensAt: weekday === 0 ? "11:00" : "10:00",
    closesAt: weekday === 0 ? "18:00" : "20:00",
    isClosed: false,
  })),
};

export type DemoWeekName = "last" | "this" | "empty";

const SATURDAY = 6;

/**
 * The day the demo was seeded, for a test that looks at it on `today`.
 *
 * Usually the same day. But many tests look at the week on its busy Saturday,
 * and a seed run on a Saturday builds the week after (see `demoWeeks`). For
 * them the demo was seeded the day before, on the Friday.
 */
function seedDayFor(today: string): string {
  return weekdayOf(today) === SATURDAY ? addDays(today, -1) : today;
}

/** The first day of one of the demo's three weeks, as seen on `today`. */
export function demoWeekStart(today: string, week: DemoWeekName): string {
  const weeks = demoWeeks(seedDayFor(today), northside.weekStartsOn);
  return {
    last: weeks.lastWeekStart,
    this: weeks.thisWeekStart,
    empty: weeks.emptyWeekStart,
  }[week];
}

const toShifts = (built: DemoSchedule): PlannedShift[] =>
  built.shifts.map((row, index) => ({
    id: `seeded-${index}`,
    employeeId: row.employee_id,
    startsAt: new Date(row.starts_at),
    endsAt: new Date(row.ends_at),
    breakMinutes: row.break_minutes,
    note: row.note,
    status: row.status,
    source: row.source,
    publishedAt: new Date(row.published_at),
  }));

const toPosting = (
  built: DemoSchedule,
  weekStart: string,
): WeekPosting | null => {
  const row = built.scheduleWeeks.find(
    ({ week_start_date }) => week_start_date === weekStart,
  );
  if (!row) return null;
  return {
    publishedAt: new Date(row.published_at),
    removedSincePublished: row.removed_since_published,
  };
};

/**
 * What the owner's Schedule page would load for one of the demo weeks, on
 * `today`.
 */
export function demoWeekInput(
  today: string,
  week: DemoWeekName = "this",
): WeekViewInput {
  const weekStart = demoWeekStart(today, week);
  const built = buildDemoSchedule("northside", seedDayFor(today), northside);
  return {
    weekStart,
    today,
    settings: {
      timeZone: TIME_ZONE,
      weekStartsOn: northside.weekStartsOn,
      minStaffOnFloor: 1,
      transactionsPerStaffHour: 4,
      overtimeWeeklyHours: 40,
      minRestHours: 10,
      laborTargetPct: 14,
    },
    openingHours: northside.openingHours,
    employees: built.employees.map((row) => ({
      id: row.id,
      isActive: row.is_active,
      maxWeeklyHours: row.max_weekly_hours,
      fullName: row.full_name,
      roleTitle: row.role_title,
      color: row.color,
    })),
    rates: Object.fromEntries(
      built.pay.map((row) => [row.employee_id, row.hourly_rate_cents]),
    ),
    shifts: shiftsStartingIn(toShifts(built), {
      start: zonedTimeToUtc(addDays(weekStart, -1), "00:00", TIME_ZONE),
      end: zonedTimeToUtc(addDays(weekStart, 8), "00:00", TIME_ZONE),
    }),
    availability: built.availability.map((row) => ({
      employeeId: row.employee_id,
      weekday: row.weekday,
      from: row.available_from,
      to: row.available_to,
    })),
    timeOff: built.timeOff.map((row) => ({
      employeeId: row.employee_id,
      startsOn: row.starts_on,
      endsOn: row.ends_on,
    })),
    forecastHours: built.forecast.map((row) => ({
      hourStart: new Date(row.hour_start),
      expectedTransactions: row.expected_transactions,
      expectedSalesCents: row.expected_sales_cents,
      baselineTransactions: row.baseline_transactions,
    })),
    posting: toPosting(built, weekStart),
  };
}

/**
 * A new draft shift in store time. `who` is `null` for an open shift. An end
 * at or before the start means it ends the next day.
 */
export function draftShift(
  id: string,
  who: DemoEmployeeKey | null,
  day: string,
  from: string,
  to: string,
  breakMinutes = 0,
): PlannedShift {
  const endDay = to <= from ? addDays(day, 1) : day;
  return {
    id,
    employeeId: who === null ? null : demoEmployees[who].id,
    startsAt: zonedTimeToUtc(day, from, TIME_ZONE),
    endsAt: zonedTimeToUtc(endDay, to, TIME_ZONE),
    breakMinutes,
    note: null,
    status: "draft",
    source: "manual",
    publishedAt: null,
  };
}
