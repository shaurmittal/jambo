/** The words on the Missed demand page. The numbers come from `missed-demand.ts`. */
import type { DemandOutcome } from "@/lib/domain/catalog-enums";
import type { DemandTotals, StyleDemand } from "@/lib/domain/missed-demand";
import { countOf } from "@/lib/domain/recommendation-words";
import { formatMoney } from "@/lib/money/format";
import { daysBetween } from "@/lib/time/calendar-day";
import { formatDayMedium } from "@/lib/time/format";

// `Record` makes TypeScript refuse an outcome that has no words here.
export const outcomeNames: Record<DemandOutcome, string> = {
  left: "Left without buying",
  bought_other: "Bought something else",
  will_wait: "Will wait for it",
};

/** "9 ×3, 9.5 ×2, 10": how often, when it was more than once. */
export function countedWords(names: StyleDemand["sizes"]): string {
  return names
    .map(({ name, count }) => (count > 1 ? `${name} ×${count}` : name))
    .join(", ");
}

/** "4 left without buying, 2 bought something else, 1 will wait". */
export function outcomeWords({
  left,
  boughtOther,
  willWait,
}: DemandTotals): string {
  return [
    left > 0 && `${left} left without buying`,
    boughtOther > 0 && `${boughtOther} bought something else`,
    willWait > 0 && `${willWait} will wait`,
  ]
    .filter(Boolean)
    .join(", ");
}

/** "$450", "$450 and 1 without a price", or only the second half. */
export function valueWords(
  { requests, valueCents, withoutValue }: DemandTotals,
  currency: string,
): string {
  if (valueCents === null) return "No price known";
  const money = formatMoney(valueCents, currency);
  return withoutValue > 0 && withoutValue < requests
    ? `${money} and ${withoutValue} without a price`
    : money;
}

/** What was written down today, which is not in the totals. */
export function todayWords({ requests }: DemandTotals): string {
  return requests === 0 ? "None so far today" : `and ${requests} so far today`;
}

/** The heading over a day in the list: "Today", "Yesterday", "Wed, Dec 30". */
export function dayWords(day: string, today: string): string {
  const ago = daysBetween(day, today);
  if (ago === 0) return "Today";
  if (ago === 1) return "Yesterday";
  return formatDayMedium(day);
}

export const requestsWords = (count: number) => countOf(count, "request");
