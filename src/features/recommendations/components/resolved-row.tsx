import { CheckIcon, SkipForwardIcon } from "lucide-react";
import Link from "next/link";
import { Button, buttonVariants } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import type { Resolution } from "./use-decisions";

type ResolvedRowProps = {
  /** What was decided on: "Reorder Nike Air Max 90". */
  title: string;
  resolution: Resolution;
  isUndoing: boolean;
  /** Some request is on its way, this one or another. */
  isBusy: boolean;
  onUndo: () => void;
};

/**
 * What is left of a card after a decision. It says what really happened and no
 * more: for an order or a price it is the server's "nothing was sent".
 */
export function ResolvedRow({
  title,
  resolution: { kind, message, weekStart },
  isUndoing,
  isBusy,
  onUndo,
}: ResolvedRowProps) {
  const Icon = kind === "approved" ? CheckIcon : SkipForwardIcon;
  return (
    <div className="flex items-start gap-3 rounded-card border bg-surface p-4 shadow-card">
      <span
        aria-hidden
        className={cn(
          "flex size-8 shrink-0 items-center justify-center rounded-full",
          kind === "approved"
            ? "bg-success-tint text-success-ink"
            : "bg-surface-inset text-ink-muted",
        )}
      >
        <Icon className="size-4" />
      </span>
      <div className="flex min-w-0 flex-1 flex-col gap-0.5 pt-1">
        <p className="text-body font-medium">{title}</p>
        <p className="text-small text-ink-muted">{message}</p>
        <div className="-ml-3 flex flex-wrap gap-1 pt-1">
          {weekStart && (
            <Link
              href={`/schedule?week=${weekStart}`}
              className={cn(buttonVariants({ variant: "ghost", size: "sm" }))}
            >
              View schedule
            </Link>
          )}
          <Button
            variant="ghost"
            size="sm"
            disabled={isBusy}
            focusableWhenDisabled
            aria-label={isUndoing ? `Undoing: ${title}` : `Undo: ${title}`}
            onClick={onUndo}
          >
            {isUndoing ? "Undoing…" : "Undo"}
          </Button>
        </div>
      </div>
    </div>
  );
}
