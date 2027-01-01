/**
 * The words around the four numbers: labels, chips, and what each small chart
 * shows for somebody who cannot see it. The numbers come from `buildKpis`.
 */
import type { CashPoint, KpiPeriod, Kpis, SalesKpi } from "@/lib/domain/kpis";
import type { KpiSeriesPoint } from "@/lib/domain/kpis";
import { formatMoney, formatMoneyCompact } from "@/lib/money/format";
import { formatDayMedium, formatWeekdayShort } from "@/lib/time/format";

export const salesLabels: Record<KpiPeriod, string> = {
  today: "Sales yesterday",
  week: "Sales, last 7 days",
  month: "Sales, last 30 days",
};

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
    : `${over}, nothing on any of them.`;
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
