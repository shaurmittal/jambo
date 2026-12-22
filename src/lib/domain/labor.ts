/**
 * What the schedule costs. Money is always whole cents.
 *
 * Overtime pay is not modelled: every hour costs the plain hourly rate. The
 * shift checks warn the owner when somebody passes the overtime threshold.
 */
import type {
  ForecastHour,
  HourlyRates,
  ScheduleEmployee,
  ScheduleShift,
  StoreScheduleSettings,
  TimeRange,
} from "./schedule-types.ts";
import { paidMinutes, shiftsInWeek, shiftsStartingIn } from "./shifts.ts";

/** The part of an employee that decides whose pay counts in the average. */
type ActiveFlag = Pick<ScheduleEmployee, "id" | "isActive">;

/**
 * Paid hours times the hourly rate, to the nearest cent. Exactly half a cent
 * rounds up. The rate may be a fraction, because an average often is.
 */
export function shiftCostCents(
  paidMinutes: number,
  hourlyRateCents: number,
): number {
  const cents = (paidMinutes * hourlyRateCents) / 60;
  // Computers store fractions slightly off, so a true 7682.5 can come out as
  // 7682.499999999999 and round the wrong way. Six decimals removes that.
  return Math.round(Number(cents.toFixed(6)));
}

/**
 * The average rate of the active employees whose rate is known, which is what
 * an open shift costs. It is not rounded, so the cost is rounded only once.
 * `null` means there is no rate to go on.
 */
export function averageHourlyRateCents(
  employees: readonly ActiveFlag[],
  rates: HourlyRates,
): number | null {
  const known = employees
    .filter(({ id, isActive }) => isActive && rates[id] !== undefined)
    .map(({ id }) => rates[id]);
  if (known.length === 0) return null;
  return known.reduce((sum, rate) => sum + rate, 0) / known.length;
}

/**
 * Paid minutes per employee id for the shifts that start in the week. Open
 * shifts belong to nobody, so they are left out. A person with no shifts that
 * week is not in the answer.
 */
export function weeklyPaidMinutes(
  shifts: readonly ScheduleShift[],
  weekStart: string,
  settings: Pick<StoreScheduleSettings, "timeZone">,
): Partial<Record<string, number>> {
  const totals: Partial<Record<string, number>> = {};
  for (const shift of shiftsInWeek(shifts, weekStart, settings)) {
    if (shift.employeeId === null) continue;
    totals[shift.employeeId] =
      (totals[shift.employeeId] ?? 0) + paidMinutes(shift);
  }
  return totals;
}

export type LaborSummary = {
  /** Open shifts are included here and in the cost. */
  paidMinutes: number;
  costCents: number;
  /** All shifts, open ones included. */
  shiftCount: number;
  openShiftCount: number;
  /**
   * Shifts that count as 0 in the cost because no rate is known. When this is
   * above 0, the cost and the percentage are too low, and the page must say so.
   */
  unpricedShiftCount: number;
  /** `null` means there is no forecast for the period. */
  forecastSalesCents: number | null;
  /** 6.84 means 6.84%. Not rounded. `null` means it cannot be worked out. */
  laborPct: number | null;
};

/**
 * Hours, cost and labor percentage for a day or a week. Pass the period from
 * `dayBounds` or `weekBounds`. Only shifts and forecast hours that start
 * inside it count.
 */
export function summarizeLabor({
  shifts,
  employees,
  rates,
  forecastHours,
  period,
}: {
  shifts: readonly ScheduleShift[];
  employees: readonly ActiveFlag[];
  rates: HourlyRates;
  forecastHours: readonly ForecastHour[];
  period: TimeRange;
}): LaborSummary {
  const inPeriod = shiftsStartingIn(shifts, period);
  const openShiftRate = averageHourlyRateCents(employees, rates);

  let minutes = 0;
  let costCents = 0;
  let unpricedShiftCount = 0;
  for (const shift of inPeriod) {
    const rate =
      shift.employeeId === null ? openShiftRate : rates[shift.employeeId];
    minutes += paidMinutes(shift);
    // Each shift is rounded on its own, so the days add up to the week.
    if (rate == null) unpricedShiftCount += 1;
    else costCents += shiftCostCents(paidMinutes(shift), rate);
  }

  const forecastSalesCents = forecastSalesIn(forecastHours, period);
  return {
    paidMinutes: minutes,
    costCents,
    shiftCount: inPeriod.length,
    openShiftCount: inPeriod.filter((shift) => shift.employeeId === null)
      .length,
    unpricedShiftCount,
    forecastSalesCents,
    // No forecast, or a forecast of 0, leaves nothing to divide by.
    laborPct: forecastSalesCents
      ? (costCents * 100) / forecastSalesCents
      : null,
  };
}

function forecastSalesIn(
  forecastHours: readonly ForecastHour[],
  { start, end }: TimeRange,
): number | null {
  const hours = forecastHours.filter(
    ({ hourStart }) => hourStart >= start && hourStart < end,
  );
  if (hours.length === 0) return null;
  return hours.reduce((sum, hour) => sum + hour.expectedSalesCents, 0);
}
