import * as React from "react";
import { BearMark } from "@/components/bear-mark";
import { cn } from "@/lib/utils";

type EmptyStateProps = {
  /** One sentence. Say what the owner can do next, not only what is missing. */
  message: React.ReactNode;
  title?: string;
  /** One button or link. */
  action?: React.ReactNode;
  className?: string;
};

/** What a list, card or page shows when it has nothing in it yet. */
function EmptyState({ message, title, action, className }: EmptyStateProps) {
  return (
    <div
      data-slot="empty-state"
      className={cn(
        "flex flex-col items-center gap-3 px-6 py-10 text-center",
        className,
      )}
    >
      <BearMark size={48} />
      <div className="flex max-w-sm flex-col gap-1 text-balance">
        {title && <p className="text-title text-ink">{title}</p>}
        <p className="text-body text-ink-muted">{message}</p>
      </div>
      {action && <div className="mt-2">{action}</div>}
    </div>
  );
}

export { EmptyState };
