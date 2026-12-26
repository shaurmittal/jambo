/**
 * Everything the Schedule page shows for one week, worked out in one place.
 *
 * The server runs this to draw the page, and the browser runs it again when a
 * shift is dragged, before the server has answered. Both get the same numbers
 * because it is the same function, and because everything it needs is passed
 * in: it never looks at the clock, the machine's time zone or the database.
 *
 * It adds no arithmetic of its own. The hours, costs, coverage and checks come
 * from the other files in this folder. This file only arranges them.
 *
 * The answer is plain data, because that is all that can be sent from the
 * server to the browser.
 */
import { weekDays } from "../time/calendar-day.ts";
import { dayBounds, weekBounds } from "../time/zoned.ts";
import {
  coverageForWeek,
  type CoverageHour,
  type DayCoverage,
  type ShortfallRun,
} from "./coverage.ts";
import {
  summarizeLabor,
  weeklyPaidMinutes,
  type LaborSummary,
} from "./labor.ts";
import { weekStatus, type WeekStatus } from "./schedule-status.ts";
import type {
  AvailabilityWindow,
  ForecastHour,
  HourlyRates,
  OpeningHours,
  PlannedShift,
  StoreScheduleSettings,
  TeamMember,
  TimeOffRange,
  TimeRange,
  WeekPosting,
} from "./schedule-types.ts";
import {
  checkAllShifts,
  type ShiftCheckResult,
  type ShiftErrorCode,
  type ShiftWarningCode,
} from "./shift-checks.ts";
import { paidMinutes, shiftsInWeek, shiftsOnDay } from "./shifts.ts";

export type WeekViewInput = {
  /** The first day of the store's week, such as "2026-12-21". */
  weekStart: string;
  /** The calendar day it is now in the store. */
  today: string;
  settings: StoreScheduleSettings & {
    /** 14 means 14% of sales. */
    laborTargetPct: number;
  };
  openingHours: readonly OpeningHours[];
  /**
   * Everyone in the store, people who are no longer active too. A shift whose
   * person is missing here makes the checks throw.
   */
  employees: readonly TeamMember[];
  /**
   * `null` means the person looking may not see pay. An object, even an empty
   * one, means they may.
   */
  rates: HourlyRates | null;
  /**
   * The week's shifts, plus those of the day before and the day after. The
   * extra days are only used to spot a short rest across the week's edge.
   */
  shifts: readonly PlannedShift[];
  availability: readonly AvailabilityWindow[];
  timeOff: readonly TimeOffRange[];
  forecastHours: readonly ForecastHour[];
  /** `null` if the week was never posted. */
  posting: WeekPosting | null;
};

/** A shift with what the page says about it. */
export type ShiftView = ShiftCheckResult & {
  shift: PlannedShift;
  paidMinutes: number;
};

/** Whether a day has enough people, for the chip in the forecast row. */
export type DayCoverageStatus =
  | { kind: "closed" }
  | { kind: "covered" }
  | {
      kind: "short";
      /** The run missing the most staff-hours. The earliest one wins a tie. */
      largest: ShortfallRun;
      runs: ShortfallRun[];
    };

export type DayView = {
  day: string;
  isToday: boolean;
  isClosed: boolean;
  /** `null` means there is no forecast for the day. */
  forecastSalesCents: number | null;
  /** One entry for every hour the store is open. */
  coverageHours: CoverageHour[];
  coverage: DayCoverageStatus;
  paidMinutes: number;
  shiftCount: number;
  /** `null` means the person looking may not see pay. */
  costCents: number | null;
};

export type DayShifts = {
  day: string;
  /** In the order they start. */
  shifts: ShiftView[];
};

export type EmployeeDayCell = DayShifts & { isTimeOff: boolean };

export type EmployeeRow = {
  employee: TeamMember;
  /** No longer active, but still on this week's schedule. */
  isDeactivated: boolean;
  weekPaidMinutes: number;
  /** Over their own weekly maximum. */
  isOverMax: boolean;
  /** Seven, one for each day. */
  cells: EmployeeDayCell[];
};

/** One line in the warnings panel. */
export type ScheduleIssue = {
  shiftId: string;
  /** `null` for an open shift. */
  employeeId: string | null;
  day: string;
} & (
  | { severity: "error"; code: ShiftErrorCode }
  | { severity: "warning"; code: ShiftWarningCode }
);

export type WeekSummary = {
  paidMinutes: number;
  /** `null` means the person looking may not see pay. */
  costCents: number | null;
  /** Not rounded. `null` without a forecast, or without the right to see pay. */
  laborPct: number | null;
  forecastSalesCents: number | null;
  laborTargetPct: number;
  /** `null` whenever `laborPct` is. */
  isOverTarget: boolean | null;
  /** All shifts, open ones included. */
  shiftCount: number;
  openShiftCount: number;
  /** Errors and warnings together. */
  issueCount: number;
  /** Shifts the cost leaves out because no rate is known. */
  unpricedShiftCount: number | null;
};

export type WeekView = {
  /** Seven, in order. */
  days: DayView[];
  /** Seven, one for each day. */
  openShifts: DayShifts[];
  rows: EmployeeRow[];
  issues: ScheduleIssue[];
  summary: WeekSummary;
  status: WeekStatus;
  /** Copy last week only works on a week without shifts. */
  hasShifts: boolean;
  canSeePay: boolean;
};

export function buildWeekView(input: WeekViewInput): WeekView {
  const { weekStart, settings, posting } = input;
  const weekShifts = shiftsInWeek(input.shifts, weekStart, settings);
  const shiftsByDay = groupByDay(weekShifts, input);
  const issues = shiftsByDay.flatMap(issuesOnDay);
  return {
    days: buildDays(input),
    openShifts: shiftsByDay.map((day) => shiftsOf(null, day)),
    rows: buildRows(shiftsByDay, input),
    issues,
    summary: buildSummary(input, issues.length),
    status: weekStatus(weekShifts, posting),
    hasShifts: weekShifts.length > 0,
    canSeePay: input.rates !== null,
  };
}

// ---------------------------------------------------------------------------
// Shifts
// ---------------------------------------------------------------------------

/** The week's shifts, checked, in order, in the day each one belongs to. */
function groupByDay(
  weekShifts: readonly PlannedShift[],
  input: WeekViewInput,
): DayShifts[] {
  // The checks see the neighbouring days too, or they would miss a short rest.
  const checks = checkAllShifts(input);
  const ordered = weekShifts.toSorted(byStart);
  return weekDays(input.weekStart).map((day) => ({
    day,
    shifts: shiftsOnDay(ordered, day, input.settings.timeZone).map((shift) => ({
      shift,
      paidMinutes: paidMinutes(shift),
      ...checks[shift.id],
    })),
  }));
}

/**
 * By start. Shifts that start together go by end and then by id, so blocks
 * never swap places when the same shifts arrive in another order.
 */
function byStart(a: PlannedShift, b: PlannedShift): number {
  return (
    a.startsAt.getTime() - b.startsAt.getTime() ||
    a.endsAt.getTime() - b.endsAt.getTime() ||
    (a.id < b.id ? -1 : 1)
  );
}

/** One person's shifts of a day, or the open ones for `null`. */
function shiftsOf(
  employeeId: string | null,
  { day, shifts }: DayShifts,
): DayShifts {
  return {
    day,
    shifts: shifts.filter(({ shift }) => shift.employeeId === employeeId),
  };
}

function issuesOnDay({ day, shifts }: DayShifts): ScheduleIssue[] {
  return shifts.flatMap(({ shift, errors, warnings }) => {
    const about = { shiftId: shift.id, employeeId: shift.employeeId, day };
    return [
      ...errors.map((code) => ({
        ...about,
        severity: "error" as const,
        code,
      })),
      ...warnings.map((code) => ({
        ...about,
        severity: "warning" as const,
        code,
      })),
    ];
  });
}

// ---------------------------------------------------------------------------
// Totals
// ---------------------------------------------------------------------------

type VisibleLabor = Omit<
  LaborSummary,
  "costCents" | "laborPct" | "unpricedShiftCount"
> & {
  costCents: number | null;
  laborPct: number | null;
  unpricedShiftCount: number | null;
};

/**
 * The labor totals of a day or a week, without the figures that give pay away
 * when the person looking may not see it. Every cost in the view comes through
 * here, so this is the only place that rule has to be right.
 *
 * Hidden figures are `null` and not 0, because "$0" would be a wrong number.
 */
function visibleLabor(input: WeekViewInput, period: TimeRange): VisibleLabor {
  const labor = summarizeLabor({ ...input, rates: input.rates ?? {}, period });
  if (input.rates !== null) return labor;
  return {
    ...labor,
    costCents: null,
    laborPct: null,
    unpricedShiftCount: null,
  };
}

function buildSummary(input: WeekViewInput, issueCount: number): WeekSummary {
  const { timeZone, laborTargetPct } = input.settings;
  const labor = visibleLabor(input, weekBounds(input.weekStart, timeZone));
  return {
    ...labor,
    laborTargetPct,
    isOverTarget:
      labor.laborPct === null ? null : labor.laborPct > laborTargetPct,
    issueCount,
  };
}

function buildDays(input: WeekViewInput): DayView[] {
  return coverageForWeek(input).map((dayCoverage) => {
    const { day, hours } = dayCoverage;
    const labor = visibleLabor(input, dayBounds(day, input.settings.timeZone));
    const coverage = coverageStatus(dayCoverage);
    return {
      day,
      isToday: day === input.today,
      isClosed: coverage.kind === "closed",
      forecastSalesCents: labor.forecastSalesCents,
      coverageHours: hours,
      coverage,
      paidMinutes: labor.paidMinutes,
      shiftCount: labor.shiftCount,
      costCents: labor.costCents,
    };
  });
}

function coverageStatus({ hours, runs }: DayCoverage): DayCoverageStatus {
  // No open hours means closed. "Covered" would be a strange thing to say.
  if (hours.length === 0) return { kind: "closed" };
  if (runs.length === 0) return { kind: "covered" };
  // The runs are in time order, so only a strictly larger one takes over.
  const largest = runs.reduce((best, run) =>
    run.missingStaffHours > best.missingStaffHours ? run : best,
  );
  return { kind: "short", largest, runs };
}

// ---------------------------------------------------------------------------
// The people
// ---------------------------------------------------------------------------

function buildRows(
  shiftsByDay: readonly DayShifts[],
  input: WeekViewInput,
): EmployeeRow[] {
  const { shifts, weekStart, settings, timeOff } = input;
  const minutesByPerson = weeklyPaidMinutes(shifts, weekStart, settings);
  return (
    input.employees
      // Only people with a shift this week have an entry in the minutes. A
      // deactivated person's shifts must stay visible, or nobody could
      // reassign them.
      .filter(({ id, isActive }) => isActive || id in minutesByPerson)
      .toSorted(byRoleThenName)
      .map((employee) => {
        const weekPaidMinutes = minutesByPerson[employee.id] ?? 0;
        return {
          employee,
          isDeactivated: !employee.isActive,
          weekPaidMinutes,
          // In hours, exactly as the `over_max_hours` warning compares them, so
          // the row and the warning never disagree.
          isOverMax: weekPaidMinutes / 60 > employee.maxWeeklyHours,
          cells: shiftsByDay.map((dayShifts) => ({
            ...shiftsOf(employee.id, dayShifts),
            isTimeOff: isOffOn(employee.id, dayShifts.day, timeOff),
          })),
        };
      })
  );
}

/**
 * The order of the grid's rows: active people first, then by role, then by
 * name.
 */
export function byRoleThenName(a: TeamMember, b: TeamMember): number {
  return (
    Number(b.isActive) - Number(a.isActive) ||
    // The language is fixed, so the server and every browser sort alike.
    a.roleTitle.localeCompare(b.roleTitle, "en") ||
    a.fullName.localeCompare(b.fullName, "en")
  );
}

/** Days written as "2026-12-26" sort in date order as plain text. */
function isOffOn(
  employeeId: string,
  day: string,
  timeOff: readonly TimeOffRange[],
): boolean {
  return timeOff.some(
    (range) =>
      range.employeeId === employeeId &&
      range.startsOn <= day &&
      day <= range.endsOn,
  );
}
