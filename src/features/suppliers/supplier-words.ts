/** The short words about how a supplier has done. */
import { countOf } from "@/lib/domain/recommendation-words";
import type { OnTimeRecord, Supplier } from "@/lib/domain/suppliers";
import { formatPercent } from "@/lib/money/format";

/**
 * The share of orders that came on time, and what it stands on. With too few
 * orders it is a count, because "50%" of two orders sounds like a finding.
 */
export function onTimeWords({ received, onTime, pct }: OnTimeRecord): {
  value: string;
  note: string;
} {
  if (received === 0) return { value: "Not known", note: "nothing received" };
  const count = `${onTime} of ${countOf(received, "order")}`;
  return pct === null
    ? { value: count, note: "too few to judge" }
    : { value: formatPercent(pct), note: count };
}

/** What the supplier says, and what its orders really took. */
export function leadTimeWords(
  { leadTimeDays }: Pick<Supplier, "leadTimeDays">,
  measuredDays: number | null,
  { received }: Pick<OnTimeRecord, "received">,
): { value: string; note: string } {
  const over = countOf(received, "order");
  return {
    value: countOf(leadTimeDays, "day"),
    note:
      measuredDays === null
        ? "not measured yet"
        : received === 1
          ? `took ${measuredDays} on ${over}`
          : `averaged ${measuredDays} over ${over}`,
  };
}

/** When the bill for an order is due: "45 days after arrival". */
export function termsWords({
  paymentTermsDays,
}: Pick<Supplier, "paymentTermsDays">): string {
  return paymentTermsDays === 0
    ? "On arrival"
    : `${countOf(paymentTermsDays, "day")} after arrival`;
}
