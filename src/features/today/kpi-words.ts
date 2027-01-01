/**
 * The words around the four numbers: labels, chips, and what each small chart
 * shows for somebody who cannot see it. The numbers come from `buildKpis`.
 */
import {
  PERIOD_DAYS,
  type CashOutlook,
  type CashPoint,
  type KpiPeriod,
  type Kpis,
  type KpiSeriesPoint,
  type SalesKpi,
} from "@/lib/domain/kpis";
import { formatMoney, formatMoneyCompact } from "@/lib/money/format";
import {
  formatDayMedium,
  formatMonthDay,
  formatWeekdayShort,
} from "@/lib/time/format";

export const salesLabels: Record<KpiPeriod, string> = {
  today: "Sales yesterday",
  week: "Sales, last 7 days",
  month: "Sales, last 30 days",
};

/**
 * "6 of 7 days recorded", when the sum is missing some of its days. With none
 * there is no sum, and the card already says that.
 */
export function recordedNote({
  period,
  daysRecorded,
}: Pick<Kpis, "period" | "daysRecorded">): string | null {
  const days = PERIOD_DAYS[period];
  return daysRecorded > 0 && daysRecorded < days
    ? `${daysRecorded} of ${days} days recorded`
    : null;
}

/**
 * "As of Jan 1", when the cash was worked out before today: its 14 days count
 * from then. Every range ends yesterday, which is how this knows what today is.
 */
export function cashAsOf(
  { asOfDay }: Pick<CashOutlook, "asOfDay">,
  range: Kpis["range"],
): string | null {
  return asOfDay <= range.to ? `As of ${formatMonthDay(asOfDay)}` : null;
}

/** "vs last Tue", or the days before the ones shown. */
function comparedWords({
  period,
  comparedWith,
}: Pick<Kpis, "period" | "comparedWith">): string {
  if (period === "today") {
    return `vs last ${formatWeekdayShort(comparedWith.from)}`;
  }
  return period === "week" ? "vs prior 7 days" : "vs prior 30 days";
}

/** "+8% vs last Tue", and which way it went. */
export function salesChange(
  { changePct }: SalesKpi,
  kpis: Pick<Kpis, "period" | "comparedWith">,
): { text: string; direction: "up" | "down" | "flat" } {
  if (changePct === null) {
    return { text: "No comparison yet", direction: "flat" };
  }
  const sign = changePct > 0 ? "+" : "";
  return {
    text: `${sign}${changePct}% ${comparedWords(kpis)}`,
    direction: changePct > 0 ? "up" : changePct < 0 ? "down" : "flat",
  };
}

/** "Sales over the last 14 days, highest on Sat, Dec 26 at $6,953." */
export function seriesSummary(
  what: string,
  series: readonly KpiSeriesPoint[],
  currency: string,
): string {
  const highest = series.reduce<{ day: string; cents: number } | null>(
    (best, { day, cents }) =>
      cents !== null && cents > (best?.cents ?? 0) ? { day, cents } : best,
    null,
  );
  const over = `${what} over the last ${series.length} days`;
  return highest
    ? `${over}, highest on ${formatDayMedium(highest.day)} at ${formatMoney(highest.cents, currency)}.`
    : `${over}, no amount on any of them.`;
}

/** "Expected cash, from $23.1k on Sat, Jan 2 to $18.4k on Sat, Jan 16." */
export function cashSummary(
  points: readonly CashPoint[],
  currency: string,
): string {
  const at = ({ day, balanceCents }: CashPoint) =>
    `${formatMoneyCompact(balanceCents, currency)} on ${formatDayMedium(day)}`;
  return `Expected cash, from ${at(points[0])} to ${at(points[points.length - 1])}.`;
}
