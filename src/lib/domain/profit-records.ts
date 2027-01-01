/**
 * Whether the records behind Profit and loss are complete enough to compare.
 * A cost nobody wrote down yet must never look like money saved.
 */
import { daysBetween } from "../time/calendar-day.ts";
import { formatMoney } from "../money/format.ts";
import { formatDayMedium, formatMonthDay } from "../time/format.ts";
import type { ExpenseCategory } from "./catalog-enums.ts";
import { listOf } from "./words.ts";

/** Something that was recorded regularly, and then stopped. */
export type Missing = {
  what: "sales" | ExpenseCategory;
  /** The last day it was recorded. */
  lastDay: string;
};

/** From this many gaps on, one that was seen only once is an exception. */
const ENOUGH_GAPS = 10;

/**
 * The last day on record, when the next one should have been there by `until`.
 * How often something comes is taken from its own past: wages every day the
 * store is open, rent once a month. `null` when nothing is late, and when there
 * are too few records to know how often it comes.
 */
export function stoppedOn(
  recorded: readonly string[],
  until: string,
): string | null {
  const days = [...new Set(recorded)].filter((day) => day <= until).toSorted();
  const last = days.at(-1);
  if (last === undefined || days.length < 2) return null;
  const gaps = days
    .slice(1)
    .map((day, index) => daysBetween(days[index], day))
    .toSorted((a, b) => b - a);
  // One hole in the records does not make a daily cost a weekly one.
  const usual = gaps.length >= ENOUGH_GAPS ? gaps[1] : gaps[0];
  return daysBetween(last, until) >= usual ? last : null;
}

/** Rent falls on one day a month, so 30 days can hold none of it, or two. */
export type UnevenRent = { now: number; before: number };

const names: Record<Missing["what"], string> = {
  sales: "sales",
  rent: "rent",
  wages: "wages",
  owner_pay: "the owner's pay",
  card_fees: "card fees",
  freight: "shipping",
  marketing: "marketing",
  utilities: "utilities",
  software: "software",
  insurance: "insurance",
  other: "other costs",
};

const times = (count: number) =>
  count === 0 ? "not at all" : count === 1 ? "once" : `${count} times`;

/** What is not complete, in a sentence or two. `null` when nothing is. */
export function incompleteWords({
  missing,
  unevenRent,
}: {
  missing: readonly Missing[];
  unevenRent: UnevenRent | null;
}): string | null {
  const byDay = Map.groupBy(missing, ({ lastDay }) => lastDay);
  const parts = [...byDay].map(
    ([day, ones]) =>
      `${listOf(ones.map(({ what }) => names[what]))} after ${formatMonthDay(day)}`,
  );
  const sentences = [
    parts.length > 0 &&
      `These 30 days are not complete: nothing is recorded for ${listOf(parts)}.`,
    unevenRent &&
      `Rent is recorded ${times(unevenRent.now)} in these 30 days and ${times(unevenRent.before)} in the 30 before.`,
  ].filter(Boolean);
  return sentences.length > 0 ? sentences.join(" ") : null;
}

/** What the cash outlook expects, and how old it is when it is not today's. */
export function outlookWords(
  outlook: {
    asOfDay: string;
    isOld: boolean;
    horizonDays: number;
    endDay: string;
    endCents: number;
  },
  currency: string,
): string {
  const left = `About ${formatMoney(outlook.endCents, currency)} is expected to be left`;
  return outlook.isOld
    ? `${left} on ${formatDayMedium(outlook.endDay)}. That was worked out on ${formatDayMedium(outlook.asOfDay)} and has not been updated since.`
    : `${left} after the bills of the next ${outlook.horizonDays} days.`;
}
