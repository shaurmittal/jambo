import { StatCard, StatRow } from "@/features/pages/stat-card";
import type { DemandView } from "@/lib/domain/missed-demand";
import { formatMoney } from "@/lib/money/format";
import { requestsWords, todayWords } from "./demand-words";

/** The period in four numbers, up to yesterday. Today stands beside them. */
export function DemandCards({
  view: { totals, today },
  currency,
}: {
  view: DemandView;
  currency: string;
}) {
  const worth = (cents: number | null) =>
    cents === null
      ? "No price known"
      : `${formatMoney(cents, currency)} asked for`;
  return (
    <StatRow aria-label="Missed demand in this period">
      <StatCard
        label="Requests"
        value={String(totals.requests)}
        note={todayWords(today)}
      />
      <StatCard
        label="Value asked for"
        isMain
        value={
          totals.valueCents === null
            ? "Not known"
            : formatMoney(totals.valueCents, currency)
        }
        note={
          totals.withoutValue > 0
            ? `${requestsWords(totals.withoutValue)} without a price, not counted`
            : "At full price"
        }
      />
      <StatCard
        label="Left without buying"
        value={String(totals.left)}
        note={worth(totals.leftValueCents)}
      />
      <StatCard
        label="Bought something else"
        value={String(totals.boughtOther)}
        note={
          <>
            {worth(totals.boughtOtherValueCents)}
            {totals.willWait > 0 && `. ${totals.willWait} more will wait`}
          </>
        }
      />
    </StatRow>
  );
}
