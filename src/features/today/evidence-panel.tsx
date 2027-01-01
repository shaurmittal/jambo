import type { ReactNode } from "react";
import { cn } from "@/lib/utils";

/** A box inside a card that holds the facts behind the suggestion. */
export function EvidencePanel({
  children,
  className,
}: {
  children: ReactNode;
  className?: string;
}) {
  return (
    <div
      data-slot="evidence"
      className={cn("rounded-panel border bg-surface-inset", className)}
    >
      {children}
    </div>
  );
}

/** A product tile on the left and the facts about it on the right. */
export function ProductPanel({
  tile,
  children,
}: {
  tile: ReactNode;
  children: ReactNode;
}) {
  return (
    <EvidencePanel className="grid min-h-37 grid-cols-[38%_1fr] overflow-hidden bg-surface">
      {/* The drawing gives way when the card is narrow. */}
      <div className="grid min-w-0 grid-cols-[minmax(0,1fr)] border-r [&_svg]:min-w-0">
        {tile}
      </div>
      <div className="flex min-w-0 flex-col justify-center gap-3 p-4">
        {children}
      </div>
    </EvidencePanel>
  );
}
