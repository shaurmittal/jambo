import { ArrowRightIcon } from "lucide-react";
import { MiniBars } from "@/components/charts/mini-bars";
import { ProductTile } from "@/components/illustrations/product-tile";
import {
  markdownPrices,
  type MarkdownEvidence as Evidence,
  type MarkdownPayload,
} from "@/lib/domain/recommendation-payloads";
import { countOf } from "@/lib/domain/recommendation-words";
import { formatMoney } from "@/lib/money/format";
import { EvidencePanel, ProductPanel } from "./evidence-panel";

type MarkdownEvidenceProps = {
  payload: MarkdownPayload;
  evidence: Evidence;
  currency: string;
};

/** The old and the new price, and how sales faded. */
export function MarkdownEvidence({
  payload,
  evidence: { weeklyUnitsSold, unitsOnShelf, nextStockInWeeks },
  currency,
}: MarkdownEvidenceProps) {
  const { style, percentOff, originalPriceCents } = payload;
  return (
    <>
      <ProductPanel tile={<ProductTile style={style} />}>
        <p className="text-small font-medium">{style}</p>
        <div className="flex flex-col items-start gap-2">
          <span className="rounded-sm bg-mustard px-2 py-0.5 text-body font-semibold text-ink tabular-nums">
            -{percentOff}%
          </span>
          <p className="flex flex-wrap items-center gap-x-2 text-xl tabular-nums">
            <span className="text-ink-muted">
              {formatMoney(originalPriceCents, currency)}
            </span>
            <ArrowRightIcon aria-hidden className="size-4 text-ink-muted" />
            <span className="sr-only">becomes</span>
            <span className="font-semibold text-brand">
              {formatMoney(markdownPrices(payload).newPriceCents, currency)}
            </span>
          </p>
        </div>
      </ProductPanel>
      <EvidencePanel className="flex flex-1 flex-col justify-center gap-2 px-4 py-3">
        {weeklyUnitsSold.length > 0 && (
          <MiniBars
            aria-label={`Sold per week over the last ${countOf(weeklyUnitsSold.length, "week")}, oldest first: ${weeklyUnitsSold.join(", ")}.`}
            values={weeklyUnitsSold}
            tone="solid"
            height={32}
          />
        )}
        <p className="text-small text-ink-muted">
          {unitsOnShelf} on the shelf
          {nextStockInWeeks !== null &&
            ` · New stock in ${countOf(nextStockInWeeks, "week")}`}
        </p>
      </EvidencePanel>
    </>
  );
}
