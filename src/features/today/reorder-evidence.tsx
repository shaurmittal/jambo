import { ProductTile } from "@/components/illustrations/product-tile";
import type {
  ReorderEvidence as Evidence,
  ReorderPayload,
} from "@/lib/domain/recommendation-payloads";
import { countOf } from "@/lib/domain/recommendation-words";
import { cn } from "@/lib/utils";
import { EvidencePanel, ProductPanel } from "./evidence-panel";

type ReorderEvidenceProps = { payload: ReorderPayload; evidence: Evidence };

/** What is left of each size, and what customers asked for. */
export function ReorderEvidence({
  payload: { style },
  evidence: { sizes, requests },
}: ReorderEvidenceProps) {
  return (
    <>
      <ProductPanel tile={<ProductTile style={style} isFootwear />}>
        <p className="text-small font-medium">{style}</p>
        <ul aria-label="In stock by size" className="grid grid-cols-2 gap-2">
          {sizes.map(({ size, onHand }) => (
            <SizeBox key={size} size={size} onHand={onHand} />
          ))}
        </ul>
      </ProductPanel>
      <EvidencePanel className="flex flex-1 flex-col justify-center gap-1 px-4 py-3">
        <p className="font-semibold">
          {countOf(requests.total, "request")} in{" "}
          {countOf(requests.days, "day")}
        </p>
        <p className="text-small text-pretty text-ink-muted">
          {requests.leftWithoutBuying} left without buying,{" "}
          {requests.boughtSomethingElse} bought something else
        </p>
      </EvidencePanel>
    </>
  );
}

function SizeBox({ size, onHand }: { size: string; onHand: number }) {
  const isOut = onHand === 0;
  return (
    <li
      className={cn(
        "flex items-center justify-between gap-2 rounded-sm border px-2.5 py-1.5 text-small tabular-nums",
        isOut ? "border-danger/30 bg-danger-tint" : "bg-surface-inset",
      )}
    >
      <span>
        <span className="sr-only">Size </span>
        {size}
      </span>
      <span className={cn("font-semibold", isOut && "text-danger")}>
        {isOut ? (
          <>
            <span aria-hidden>0</span>
            <span className="sr-only">out of stock</span>
          </>
        ) : (
          onHand
        )}
      </span>
    </li>
  );
}
