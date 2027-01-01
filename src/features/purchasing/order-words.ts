/** The short words about an order: what is in it, and how late it is. */
import type { OrderTiming, PurchaseOrder } from "@/lib/domain/purchasing";
import { unitNoun, unitsOf } from "@/lib/domain/purchasing";
import { countOf } from "@/lib/domain/recommendation-words";

/** "today", "tomorrow", "in 5 days", and from two weeks on "in 3 weeks". */
export function whenWords(daysLeft: number): string {
  if (daysLeft === 0) return "today";
  if (daysLeft === 1) return "tomorrow";
  return daysLeft < 14
    ? `in ${daysLeft} days`
    : `in ${Math.round(daysLeft / 7)} weeks`;
}

type TimingWords = {
  text: string;
  tone: "success" | "warning" | "danger" | "neutral";
};

/** The chip beside an order's day. */
export function timingWords(timing: OrderTiming): TimingWords {
  switch (timing.kind) {
    case "expected":
      return timing.daysLeft === 0
        ? { text: "Due today", tone: "warning" }
        : { text: capitalized(whenWords(timing.daysLeft)), tone: "neutral" };
    case "late":
      return {
        text: `${countOf(timing.daysLate, "day")} late`,
        tone: "danger",
      };
    case "arrived": {
      const { daysLate } = timing;
      if (daysLate > 0) {
        return { text: `${countOf(daysLate, "day")} late`, tone: "warning" };
      }
      return {
        text:
          daysLate === 0 ? "On the day" : `${countOf(-daysLate, "day")} early`,
        tone: "success",
      };
    }
  }
}

const capitalized = (words: string) => words[0].toUpperCase() + words.slice(1);

/** What has not arrived of these orders: "84 pairs to come". */
export function toComeWords(orders: readonly PurchaseOrder[]): string {
  const lines = orders.flatMap((order) => order.lines);
  return `${countOf(unitsOf(lines).toCome, unitNoun(lines))} to come`;
}
