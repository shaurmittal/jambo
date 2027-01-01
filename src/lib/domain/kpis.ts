/**
 * The four number cards on the Today page: sales, gross margin, missed demand
 * and cash after bills.
 *
 * Everything here is pure. The page's query hands over the rows it read, and
 * these functions do all the adding up, so no component ever does arithmetic.
 * `null` always means "no data", never zero: a day with no missed demand is a
 * real 0, and a day nobody recorded is `null`.
 *
 * "KPIs" in docs/04-phase-1.md has the rules.
 */
import { z } from "zod";
import {
  addDays,
  assertCalendarDay,
  isCalendarDay,
} from "../time/calendar-day.ts";

// ---------------------------------------------------------------------------
// What goes in
// ---------------------------------------------------------------------------

/** The period control on Today. */
export const kpiPeriods = ["today", "week", "month"] as const;
export type KpiPeriod = (typeof kpiPeriods)[number];

/**
 * The period in the address bar (`?period=week`). Anything else, including
 * nothing, is "today": a mistyped address must not break the page.
 */
export function parseKpiPeriod(
  param: string | string[] | undefined,
): KpiPeriod {
  return kpiPeriods.find((period) => period === param) ?? "today";
}

/** One finished day's numbers, from `daily_store_metrics`. */
export type DailyMetrics = {
  /** A calendar day in the store's time zone. */
  day: string;
  salesCents: number;
  /** What the goods sold that day cost the store. */
  cogsCents: number;
  missedDemandCents: number;
  missedDemandRequests: number;
};

/** What was asked for on one finished day and could not be sold. */
export type DailyDemand = {
  /** A calendar day in the store's time zone. */
  day: string;
  /** `null` when there were requests and nobody knows a price for any. */
  missedCents: number | null;
  requests: number;
  /** How many of them are not in `missedCents`, because of that. */
  withoutPrice: number;
};

export type CashPoint = { day: string; balanceCents: number };

/** One row of `cash_outlook`. */
export type CashOutlook = {
  /** The day it was worked out. */
  asOfDay: string;
  /** How many days ahead it looks: "Next 14 days". */
  horizonDays: number;
  /** Can be below zero. */
  cashAfterBillsCents: number;
  /** The expected balance, day by day. Empty when it could not be read. */
  points: CashPoint[];
};

const cashPointsSchema = z.array(
  z.object({
    date: z.string().refine(isCalendarDay),
    balanceCents: z.number().int(),
  }),
);

/**
 * Checks the JSON column `cash_outlook.daily_points`. If it does not hold what
 * it should, the answer is no points: the card still has its number, and only
 * its small chart is left out.
 */
export function parseCashPoints(json: unknown): CashPoint[] {
  const points = cashPointsSchema.safeParse(json);
  if (!points.success) return [];
  return points.data.map(({ date, balanceCents }) => ({
    day: date,
    balanceCents,
  }));
}

// ---------------------------------------------------------------------------
// Which days
// ---------------------------------------------------------------------------

/** Both days are included. */
export type DayRange = { from: string; to: string };

/** How many full days each setting covers. */
export const PERIOD_DAYS: Record<KpiPeriod, number> = {
  today: 1,
  week: 7,
  month: 30,
};
export const SALES_SERIES_DAYS = 14;
export const MISSED_DEMAND_SERIES_DAYS = 10;

/**
 * The days a setting covers, and the days it is compared with. All end
 * yesterday at the latest, because today is not finished.
 *
 * "Today" is the one exception to "the period just before": it compares
 * yesterday with the same weekday a week earlier, since a Saturday and a
 * Friday are not alike.
 */
export function kpiRanges(
  period: KpiPeriod,
  today: string,
): { current: DayRange; previous: DayRange } {
  assertCalendarDay(today);
  const days = PERIOD_DAYS[period];
  const back = period === "today" ? 7 : days;
  const current = { from: addDays(today, -days), to: addDays(today, -1) };
  return {
    current,
    previous: {
      from: addDays(current.from, -back),
      to: addDays(current.to, -back),
    },
  };
}

/** The days a query must read for `buildKpis`, the small charts included. */
export function kpiHistoryRange(period: KpiPeriod, today: string): DayRange {
  const { previous, current } = kpiRanges(period, today);
  const seriesStart = addDays(today, -SALES_SERIES_DAYS);
  return {
    from: previous.from < seriesStart ? previous.from : seriesStart,
    to: current.to,
  };
}

// ---------------------------------------------------------------------------
// What comes out
// ---------------------------------------------------------------------------

/** One point of a small chart. `null`: nothing was recorded that day. */
export type KpiSeriesPoint = { day: string; cents: number | null };

export type SalesKpi = {
  salesCents: number;
  /**
   * Against the days before, as a whole percent: 8 means 8% up, -8 means 8%
   * down. `null` when there is nothing fair to compare with.
   */
  changePct: number | null;
};

export type GrossMarginKpi = {
  /** To one decimal: 46.0. */
  marginPct: number;
  /** As the card shows it: 46. */
  marginWholePct: number;
  /** The store's own target: 48. */
  targetPct: number;
  /** Judged on the whole percents the card shows, so the two never disagree. */
  meetsTarget: boolean;
};

export type MissedDemandKpi = Omit<DailyDemand, "day">;

export type Kpis = {
  period: KpiPeriod;
  /** The days the numbers cover. For "today" both ends are yesterday. */
  range: DayRange;
  /** The days sales are compared with. */
  comparedWith: DayRange;
  /** How many days of `range` have sales on record. */
  daysRecorded: number;
  /** `null`: no data for this period. The card shows a dash, "No data yet". */
  sales: SalesKpi | null;
  grossMargin: GrossMarginKpi | null;
  missedDemand: MissedDemandKpi | null;
  /** The newest outlook. It does not follow the period. */
  cash: CashOutlook | null;
  /** The last 14 days, oldest first. `null` when none of them has data. */
  salesSeries: KpiSeriesPoint[] | null;
  /** The last 10 days, oldest first. `null` when none of them has data. */
  missedDemandSeries: KpiSeriesPoint[] | null;
  /**
   * The day in `missedDemandSeries` to draw darker: the highest, and the
   * latest of them on a tie. `null` when nothing was missed.
   */
  highestMissedDay: string | null;
};

// ---------------------------------------------------------------------------
// The sums
// ---------------------------------------------------------------------------

const inRange = <Day extends { day: string }>(
  days: readonly Day[],
  { from, to }: DayRange,
) => days.filter(({ day }) => day >= from && day <= to);

const sumOf = <Key extends string>(
  days: readonly Record<Key, number>[],
  key: Key,
) => days.reduce((sum, day) => sum + day[key], 0);

/** Rounds halves away from zero, so +7.5% and -7.5% read the same way. */
const roundEvenly = (value: number) =>
  // "+ 0" turns JavaScript's negative zero into an ordinary 0.
  Math.sign(value) * Math.round(Math.abs(value)) + 0;

function changePct(
  current: readonly DailyMetrics[],
  previous: readonly DailyMetrics[],
  period: KpiPeriod,
): number | null {
  // Thirty days against the eight that happen to be recorded would look like
  // huge growth. A store that closes one weekday has a day more or less in 30
  // days than in the 30 before, so that much difference is allowed: what is
  // left over after whole weeks. Seven days always hold each weekday once.
  const allowed = PERIOD_DAYS[period] % 7;
  if (Math.abs(current.length - previous.length) > allowed) return null;

  const before = sumOf(previous, "salesCents");
  if (before === 0) return null;
  // Subtracting first keeps the top a whole number. "Now divided by before,
  // minus 1" turns an exact 7.5 into 7.499999 and rounds the wrong way.
  const change = sumOf(current, "salesCents") - before;
  return roundEvenly((change * 100) / before);
}

function grossMargin(
  days: readonly DailyMetrics[],
  targetPct: number,
): GrossMarginKpi | null {
  const sales = sumOf(days, "salesCents");
  // No sales: the margin is not 0%, there is none.
  if (sales === 0) return null;
  const exact = ((sales - sumOf(days, "cogsCents")) * 100) / sales;
  const marginWholePct = roundEvenly(exact);
  return {
    marginPct: roundEvenly(exact * 10) / 10,
    marginWholePct,
    targetPct,
    meetsTarget: marginWholePct >= targetPct,
  };
}

/** Requests nobody knows a price for are never shown as worth $0. */
function missedDemandOn(days: readonly DailyDemand[]): MissedDemandKpi | null {
  if (days.length === 0) return null;
  const requests = sumOf(days, "requests");
  const withoutPrice = sumOf(days, "withoutPrice");
  return {
    missedCents:
      requests > 0 && withoutPrice === requests
        ? null
        : days.reduce((sum, { missedCents }) => sum + (missedCents ?? 0), 0),
    requests,
    withoutPrice,
  };
}

function seriesOf<Key extends string>(
  days: readonly (Record<Key, number | null> & { day: string })[],
  today: string,
  length: number,
  key: Key,
): KpiSeriesPoint[] | null {
  const byDay = new Map(days.map((row) => [row.day, row[key]]));
  const series = Array.from({ length }, (_, index) => {
    const day = addDays(today, index - length);
    return { day, cents: byDay.get(day) ?? null };
  });
  return series.some(({ cents }) => cents !== null) ? series : null;
}

function highestDay(series: KpiSeriesPoint[] | null): string | null {
  let highest: { day: string; cents: number } | null = null;
  for (const { day, cents } of series ?? []) {
    if (cents && cents >= (highest?.cents ?? 0)) highest = { day, cents };
  }
  return highest?.day ?? null;
}

/**
 * Everything the four cards show. `today` is the calendar day it is now in the
 * store's time zone. `days` may hold more than is needed, in any order.
 *
 * `demand` is counted from the requests themselves (`demandByDay`), and has its
 * own days. Left out, the daily numbers' own count is used.
 */
export function buildKpis({
  period,
  today,
  days,
  demand = days.map((day) => ({
    day: day.day,
    missedCents: day.missedDemandCents,
    requests: day.missedDemandRequests,
    withoutPrice: 0,
  })),
  cash,
  grossMarginTargetPct,
}: {
  period: KpiPeriod;
  today: string;
  days: readonly DailyMetrics[];
  demand?: readonly DailyDemand[];
  /** The newest outlook, or `null` when the store has none. */
  cash: CashOutlook | null;
  grossMarginTargetPct: number;
}): Kpis {
  const { current: range, previous: comparedWith } = kpiRanges(period, today);
  const current = inRange(days, range);
  const asked = inRange(demand, range);
  const missedDemandSeries = seriesOf(
    demand,
    today,
    MISSED_DEMAND_SERIES_DAYS,
    "missedCents",
  );
  return {
    period,
    range,
    comparedWith,
    daysRecorded: current.length,
    sales: current.length
      ? {
          salesCents: sumOf(current, "salesCents"),
          changePct: changePct(current, inRange(days, comparedWith), period),
        }
      : null,
    grossMargin: grossMargin(current, grossMarginTargetPct),
    missedDemand: missedDemandOn(asked),
    cash,
    salesSeries: seriesOf(days, today, SALES_SERIES_DAYS, "salesCents"),
    missedDemandSeries,
    highestMissedDay: highestDay(missedDemandSeries),
  };
}
