/**
 * The short lines on a recommendation card that follow from its data. The
 * numbers come from the payload through the same functions the Edit dialog
 * uses, so the card, the dialog and the log never disagree.
 */
import { formatMoney } from "../money/format.ts";
import { formatHours, formatMonthDay } from "../time/format.ts";
import {
  markdownPrices,
  reorderTotals,
  type RecommendationContent,
} from "./recommendation-payloads.ts";
import { paidMinutes } from "./shifts.ts";
import { firstName } from "./shift-messages.ts";
import { listOf } from "./words.ts";

/** "1 pair", "12 pairs". */
export function countOf(count: number, one: string, many = `${one}s`): string {
  return `${count} ${count === 1 ? one : many}`;
}

/** Paid time in words: "4 hours", "1 hour", "3.5 hours". */
export function hoursWords(minutes: number): string {
  return minutes === 60 ? "1 hour" : `${formatHours(minutes)} hours`;
}

/** The line under a card's title: "12 pairs · $1,080 · arrives Jan 6". */
export function metricsLine(
  content: RecommendationContent,
  currency: string,
): string {
  return metricsOf(content, currency).join(" · ");
}

function metricsOf(content: RecommendationContent, currency: string): string[] {
  const money = (cents: number) => formatMoney(cents, currency);
  switch (content.kind) {
    case "reorder": {
      const { pairs, costCents } = reorderTotals(content.payload);
      return [
        countOf(pairs, "pair"),
        money(costCents),
        `arrives ${formatMonthDay(content.payload.arrivesOn)}`,
      ];
    }
    case "markdown": {
      // "In stock" and not "pairs": a markdown can be about jackets too.
      return [
        `${content.payload.units} in stock`,
        `up to ${money(markdownPrices(content.payload).backIfAllSellCents)} back`,
      ];
    }
    case "add_shift": {
      const { payload, metrics } = content;
      const { costCents, employeeName, weekPaidMinutesAfter, maxWeeklyHours } =
        metrics;
      return [
        hoursWords(
          paidMinutes({
            startsAt: new Date(payload.startsAt),
            endsAt: new Date(payload.endsAt),
            breakMinutes: payload.breakMinutes,
          }),
        ),
        ...(costCents === null ? [] : [money(costCents)]),
        weekHoursWords(employeeName, weekPaidMinutesAfter, maxWeeklyHours),
      ];
    }
  }
}

/** "Sam at 20 of 24 hours", with the new shift already counted. */
export function weekHoursWords(
  fullName: string | null,
  minutes: number | null,
  maxWeeklyHours: number | null,
): string {
  if (fullName === null) return "open shift, nobody assigned";
  const name = firstName(fullName);
  if (minutes === null || maxWeeklyHours === null) return name;
  return `${name} at ${formatHours(minutes)} of ${maxWeeklyHours} hours`;
}

/**
 * What the owner changed before approving, for the row that stays behind. Its
 * title still says what Jambo suggested, which is then no longer the whole
 * truth. A shift has none: the answer about it already names the new one.
 */
export function changeWords(
  suggested: RecommendationContent,
  approved: RecommendationContent["payload"],
): string | null {
  if (suggested.kind === "markdown" && "percentOff" in approved) {
    return `You changed it to ${approved.percentOff}% off.`;
  }
  if (suggested.kind === "reorder" && "sizes" in approved) {
    const sizes = approved.sizes
      .filter(({ quantity }) => quantity > 0)
      .map(({ size, quantity }) => `${quantity} of size ${size}`);
    const { pairs } = reorderTotals(approved);
    return `You changed it to ${countOf(pairs, "pair")}: ${listOf(sizes)}.`;
  }
  return null;
}
