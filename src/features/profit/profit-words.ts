/**
 * The words around the numbers on Profit and loss. The numbers come from
 * `src/lib/domain/profit.ts`.
 */
import type { ExpenseCategory } from "@/lib/domain/catalog-enums";
import type {
  CashAhead,
  Change,
  ProfitWeek,
  Statement,
  StyleProfits,
  Verdict,
} from "@/lib/domain/profit";
import { outlookWords } from "@/lib/domain/profit-records";
import { formatMoney, formatPercent } from "@/lib/money/format";
import {
  formatDayMedium,
  formatMonthDay,
  formatWeekRange,
} from "@/lib/time/format";

export const expenseNames: Record<ExpenseCategory, string> = {
  rent: "Rent",
  wages: "Wages",
  owner_pay: "Owner's pay",
  card_fees: "Card fees",
  freight: "Shipping",
  marketing: "Marketing",
  utilities: "Utilities",
  software: "Software",
  insurance: "Insurance",
  other: "Other costs",
};

const signed = (text: string, isUp: boolean) => (isUp ? `+${text}` : text);

/** "+$1,240 (+3%)", "-$85 (under 1%)", "No change". In whole dollars. */
export function changeWords({ cents, pct }: Change, currency: string): string {
  const rounded = Math.round(cents / 100) * 100;
  if (rounded === 0) return "No change";
  const money = signed(formatMoney(rounded, currency), rounded > 0);
  if (pct === null) return money;
  if (pct === 0) return `${money} (under 1%)`;
  return `${money} (${signed(formatPercent(pct, 0), pct > 0)})`;
}

/** "+0.8 points", "-1 point", "No change". */
export function pointsWords(points: number): string {
  if (points === 0) return "No change";
  const unit = Math.abs(points) === 1 ? "point" : "points";
  return `${signed(String(points), points > 0)} ${unit}`;
}

/** What the last line is called. It says so when the owner's pay is taken off. */
export const leftName = (running: Statement["running"]): string =>
  running?.ownerPay ? "Left after the owner's pay" : "What is left";

/** What a change means for the store. Nothing when it stayed the same. */
export function verdictWords(verdict: Verdict | null): string | null {
  if (verdict === null || verdict === "same") return null;
  return verdict;
}

/** "Dec 3 – Jan 1" */
export const daysWords = ({ from, to }: { from: string; to: string }) =>
  `${formatMonthDay(from)} – ${formatMonthDay(to)}`;

/** What the statement does not hold. It follows the rows that were read. */
export function leftOutWords(running: Statement["running"]): string {
  return running && !running.ownerPay
    ? "It leaves out income tax and paying back loans, and no pay for the owner is recorded."
    : "It leaves out income tax and paying back loans.";
}

/** The chart of weekly gross profit, for somebody who cannot see it. */
export function weeksSummary(
  weeks: readonly ProfitWeek[],
  currency: string,
): string {
  const known = weeks.flatMap(({ range, grossProfitCents }) =>
    grossProfitCents === null ? [] : [{ range, cents: grossProfitCents }],
  );
  const last = known.at(-1);
  if (!last) return "Gross profit by week, no full week recorded yet.";
  const highest = known.reduce((best, week) =>
    week.cents > best.cents ? week : best,
  );
  return `Gross profit by week, ${formatMoney(last.cents, currency)} in the last full one. The highest was ${formatMoney(highest.cents, currency)}, ${formatWeekRange(highest.range.from)}.`;
}

/** Why there is no number for the last seven days. `null` when there is one. */
export function lastWeekMissing({
  range,
  daysRecorded,
  grossProfitCents,
}: ProfitWeek): string | null {
  if (grossProfitCents !== null) return null;
  const days = `the last seven days, ${formatWeekRange(range.from)}`;
  return daysRecorded === 0
    ? `No sales are recorded for ${days}.`
    : `Sales are recorded for ${daysRecorded} of ${days}, so there is no number for them yet.`;
}

/** Which days the two lists of styles cover, and why they differ from the rest. */
export function stylesIntro({ weeks, range }: StyleProfits): string {
  return `Gross profit by style over ${weeks * 7} days, ${daysWords(range)}. Sales by style are kept in whole weeks, so this doesn't add up to the 30 days of the statement.`;
}

/** The lines under "Cash and the bills ahead". */
export function cashIntro(
  { outlook, range, billsCents, billDays }: CashAhead,
  currency: string,
): string {
  const until = formatDayMedium(range.to);
  const due =
    billDays.length > 0
      ? `Bills of ${formatMoney(billsCents, currency)} fall due by ${until}.`
      : `No bill is recorded as due by ${until}.`;
  return outlook
    ? `${outlookWords(outlook, currency)} ${due}`
    : `There is no cash outlook for these days, so Jambo can't say how much you will have. ${due}`;
}

/** The cash line, for somebody who cannot see it. */
export function cashLineSummary(
  { points, lowest }: NonNullable<CashAhead["outlook"]>,
  currency: string,
): string {
  const at = (point: { day: string; balanceCents: number }) =>
    `${formatMoney(point.balanceCents, currency)} on ${formatDayMedium(point.day)}`;
  const ends = `Expected cash goes from ${at(points[0])} to ${at(points[points.length - 1])}.`;
  return lowest ? `${ends} The lowest is ${at(lowest)}.` : ends;
}
