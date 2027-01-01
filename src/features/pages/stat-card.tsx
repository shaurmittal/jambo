import type { ReactNode } from "react";
import { Card } from "@/components/ui/card";
import { cn } from "@/lib/utils";

type StatCardProps = {
  label: string;
  /** Already formatted. `null` shows a dash and "No data yet". */
  value: string | null;
  /** One short line or a chip under the number. */
  note?: ReactNode;
  /** Brown, for the one number the page is about. */
  isMain?: boolean;
};

/** One number with its name. Put three or four of them in a `StatRow`. */
export function StatCard({
  label,
  value,
  note,
  isMain = false,
}: StatCardProps) {
  return (
    <Card size="sm" className="gap-2 px-(--card-spacing)">
      <dt className="section-label">{label}</dt>
      <dd className="flex flex-col gap-2">
        <span
          className={cn(
            // On a phone "$116,718" has to fit in half the width.
            "text-kpi wrap-break-word tabular-nums max-sm:text-2xl max-sm:leading-8",
            isMain && "text-brand",
          )}
        >
          {value ?? (
            <>
              <span aria-hidden>–</span>
              <span className="sr-only">Not known</span>
            </>
          )}
        </span>
        <span className="text-small text-ink-muted">
          {value === null ? "No data yet" : note}
        </span>
      </dd>
    </Card>
  );
}

/** Two cards in a row on a phone, four on a desk. */
export function StatRow({
  children,
  "aria-label": label,
}: {
  children: ReactNode;
  "aria-label": string;
}) {
  return (
    <dl
      aria-label={label}
      className="grid grid-cols-2 gap-3 sm:gap-4 lg:grid-cols-4"
    >
      {children}
    </dl>
  );
}
