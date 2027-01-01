import { CheckIcon } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Chip } from "@/components/ui/chip";
import { reorderTotals } from "@/lib/domain/recommendation-payloads";
import { countOf } from "@/lib/domain/recommendation-words";
import { formatMoney } from "@/lib/money/format";
import { formatDayMedium, formatMonthDay } from "@/lib/time/format";
import type { ApprovedReorder } from "./approved-reorders";
import { CopyOrderButton } from "./copy-order-button";

type ApprovedOrderProps = {
  order: ApprovedReorder;
  currency: string;
  isUndoing: boolean;
  /** Some request is on its way, this one or another. */
  isBusy: boolean;
  onUndo: () => void;
};

/** An order the owner said yes to. Jambo could not send it, and says so. */
export function ApprovedOrder({
  order: { payload, isEdited, approvedOn, text },
  currency,
  isUndoing,
  isBusy,
  onUndo,
}: ApprovedOrderProps) {
  const { style, supplier, sizes, unitCostCents, arrivesOn } = payload;
  const { pairs, costCents } = reorderTotals(payload);
  return (
    <Card size="sm" className="h-full">
      <div className="flex flex-wrap items-start justify-between gap-x-4 gap-y-2 px-5">
        <div className="min-w-0">
          <h3 className="text-title">{style}</h3>
          <p className="text-small text-ink-muted tabular-nums">
            {supplier} · {countOf(pairs, "pair")} ·{" "}
            {formatMoney(costCents, currency)}
          </p>
        </div>
        <Chip variant="success" icon={<CheckIcon />}>
          Approved {formatDayMedium(approvedOn)}
        </Chip>
      </div>

      <p className="mx-5 rounded-panel bg-mustard-tint px-4 py-3 text-small text-mustard-ink">
        <strong className="font-semibold">
          Not sent. No supplier is connected yet.
        </strong>{" "}
        Copy the order and send it to {supplier} yourself.
      </p>

      <div className="flex flex-1 flex-col gap-3 px-5">
        <ul aria-label="Pairs by size" className="flex flex-wrap gap-2">
          {sizes
            .filter(({ quantity }) => quantity > 0)
            .map(({ size, quantity }) => (
              <li
                key={size}
                className="rounded-sm border bg-surface-inset px-2.5 py-1 text-small tabular-nums"
              >
                <span className="text-ink-muted">Size {size}</span>{" "}
                <span className="font-semibold">
                  <span aria-hidden>×</span> {quantity}
                </span>
              </li>
            ))}
        </ul>
        <p className="text-small text-ink-muted tabular-nums">
          {formatMoney(unitCostCents, currency)} a pair. Planned arrival{" "}
          {formatMonthDay(arrivesOn)}.
          {isEdited && " You changed the quantities."}
        </p>
      </div>

      <div className="flex flex-wrap items-center gap-x-3 gap-y-3 px-5">
        <CopyOrderButton style={style} text={text}>
          <Button
            variant="secondary"
            disabled={isBusy}
            focusableWhenDisabled
            aria-label={isUndoing ? `Undoing: ${style}` : `Undo: ${style}`}
            onClick={onUndo}
          >
            {isUndoing ? "Undoing…" : "Undo"}
          </Button>
        </CopyOrderButton>
      </div>
    </Card>
  );
}
