import { useState, type ReactNode, type RefObject } from "react";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { FormError } from "@/components/ui/form-error";
import type { WeekView } from "@/lib/domain/schedule-view";
import { formatMoney, formatPercent } from "@/lib/money/format";
import { formatHours, formatWeekRange } from "@/lib/time/format";
import { postWeek } from "./actions/week";
import { shiftCountText, unpricedNote } from "./summary-text";
import { useRequest } from "./use-request";

type PostWeekDialogProps = {
  weekStart: string;
  /** The same view as the page behind it, so the numbers are the same. */
  view: WeekView;
  currency: string;
  isOpen: boolean;
  onClose: () => void;
  /** Where the keyboard goes when this closes. */
  finalFocus: RefObject<HTMLElement | null>;
};

/**
 * Sums the week up and says what posting does, which is less than the name of
 * the button may suggest: nobody gets a message yet.
 */
export function PostWeekDialog({
  weekStart,
  view,
  currency,
  isOpen,
  onClose,
  finalFocus,
}: PostWeekDialogProps) {
  const { isBusy, send } = useRequest();
  const [error, setError] = useState<string | null>(null);

  /** Not while it is being sent: a no would have no place to show. */
  function close() {
    if (isBusy) return;
    setError(null);
    onClose();
  }

  function post() {
    setError(null);
    send(
      () => postWeek({ weekStart }),
      (result) => (result.ok ? onClose() : setError(result.error)),
    );
  }

  return (
    <Dialog
      open={isOpen}
      onOpenChange={(nextOpen) => {
        if (!nextOpen) close();
      }}
    >
      <DialogContent role="alertdialog" finalFocus={finalFocus}>
        <DialogHeader>
          <DialogTitle>Post {formatWeekRange(weekStart)}?</DialogTitle>
        </DialogHeader>
        <WeekFacts view={view} currency={currency} />
        <DialogDescription>
          Posting marks this week as final. Sending it to your team by text
          arrives with the shop floor app.
        </DialogDescription>
        {error && <FormError message={error} />}
        <DialogFooter>
          <Button
            variant="secondary"
            disabled={isBusy}
            focusableWhenDisabled
            onClick={close}
          >
            Cancel
          </Button>
          <Button disabled={isBusy} focusableWhenDisabled onClick={post}>
            {isBusy ? "Posting…" : "Post week"}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}

function WeekFacts({
  view: { summary, status, issues },
  currency,
}: Pick<PostWeekDialogProps, "view" | "currency">) {
  const { costCents, laborPct, isOverTarget, issueCount } = summary;
  // The dialog can be open when a shift turns out to need fixing.
  const hasErrors = issues.some(({ severity }) => severity === "error");
  const target = formatPercent(summary.laborTargetPct);
  return (
    <dl className="flex flex-col rounded-panel border bg-surface-inset px-4">
      {status.kind === "posted_with_changes" && (
        <Fact label="Unposted changes" value={`${status.unpostedChanges}`} />
      )}
      <Fact
        label="Hours"
        value={formatHours(summary.paidMinutes)}
        note={shiftCountText(summary.shiftCount)}
      />
      {/* `null` means this person may not see pay. They cannot post either. */}
      {costCents !== null && (
        <Fact
          label="Labor cost"
          value={formatMoney(costCents, currency, { cents: "always" })}
          note={unpricedNote(summary.unpricedShiftCount) ?? "Before overtime"}
        />
      )}
      <Fact
        label="Labor"
        value={laborPct === null ? "No forecast yet" : formatPercent(laborPct)}
        note={
          laborPct === null
            ? `Target ${target}`
            : isOverTarget
              ? `of forecast, over the ${target} target`
              : `of forecast, target ${target}`
        }
      />
      <Fact label="Open shifts" value={`${summary.openShiftCount}`} />
      <Fact
        label="Warnings"
        value={`${issueCount}`}
        note={issueCount > 0 && !hasErrors && "You can still post"}
      />
    </dl>
  );
}

function Fact({
  label,
  value,
  note,
}: {
  label: string;
  value: string;
  note?: ReactNode;
}) {
  return (
    <div className="flex items-baseline justify-between gap-4 border-b py-2.5 last:border-b-0">
      <dt className="shrink-0 text-ink-muted">{label}</dt>
      <dd className="text-right tabular-nums">
        <span className="font-medium">{value}</span>
        {note && (
          <span className="block text-caption text-ink-muted">{note}</span>
        )}
      </dd>
    </div>
  );
}
