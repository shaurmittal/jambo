import type { ReactNode } from "react";
import { cn } from "@/lib/utils";

export type BarListItem = {
  /** Unique in the list. */
  id: string;
  label: ReactNode;
  value: number;
  /** The value as people read it: "$1,240", "9 requests". */
  valueText: string;
  /** A second, quieter line under the label. */
  detail?: ReactNode;
};

type BarListProps = {
  /** What is ranked: "Missed demand by style". */
  "aria-label": string;
  /** In the order to show. The list does not sort. */
  items: readonly BarListItem[];
  /** What a full bar is worth. The largest value, when left out. */
  max?: number;
  className?: string;
};

/**
 * A ranking: a name, its number and a bar. It is a real list with the numbers
 * as text, so a screen reader reads those and skips the bars.
 */
export function BarList({
  "aria-label": label,
  items,
  max = Math.max(0, ...items.map(({ value }) => value)),
  className,
}: BarListProps) {
  return (
    <ul aria-label={label} className={cn("flex flex-col gap-3.5", className)}>
      {items.map(({ id, label: name, value, valueText, detail }) => (
        <li key={id} className="flex flex-col gap-1.5">
          <div className="flex items-baseline justify-between gap-4">
            <span className="min-w-0 wrap-break-word">{name}</span>
            <span className="shrink-0 font-medium tabular-nums">
              {valueText}
            </span>
          </div>
          <div
            aria-hidden
            className="h-2 overflow-hidden rounded-full bg-surface-inset"
          >
            <div
              className="h-full rounded-full bg-brand"
              style={{
                width: `${max > 0 ? Math.min(Math.max(value / max, 0), 1) * 100 : 0}%`,
              }}
            />
          </div>
          {detail && (
            <span className="text-small text-ink-muted">{detail}</span>
          )}
        </li>
      ))}
    </ul>
  );
}
