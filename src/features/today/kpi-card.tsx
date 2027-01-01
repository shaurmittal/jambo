import type { ReactNode } from "react";
import { Card } from "@/components/ui/card";
import { cn } from "@/lib/utils";

type KpiCardProps = {
  label: string;
  /** `null` shows a dash and why there is no number. */
  value: string | null;
  /** In brown, for the number Jambo is there to make smaller. */
  isBrand?: boolean;
  /** Why there is no number. */
  noValue?: string;
  chip?: ReactNode;
  /** What to know about the number, such as the days it is missing. */
  note?: string | null;
  chart?: ReactNode;
};

/** One number, one chip and a small chart. Nothing in it can be pressed. */
export function KpiCard({
  label,
  value,
  isBrand = false,
  noValue = "No data yet",
  chip,
  note,
  chart,
}: KpiCardProps) {
  return (
    <Card size="sm" className="gap-2 max-md:p-4 md:px-5">
      <h3 className={cn("section-label", isBrand && "text-brand")}>{label}</h3>
      <div className="flex flex-1 items-center gap-4 max-md:items-end">
        <div className="flex min-w-0 flex-col items-start gap-2">
          <p
            className={cn(
              // A month of sales has to fit half a phone's width.
              "text-2xl leading-8 font-[650] tracking-tight tabular-nums md:text-kpi",
              isBrand && "text-brand",
            )}
          >
            {value ?? <span aria-hidden>–</span>}
          </p>
          {value === null ? (
            <p className="text-small text-ink-muted">{noValue}</p>
          ) : (
            chip
          )}
          {note && <p className="text-caption text-ink-muted">{note}</p>}
        </div>
        {/* On a small screen the cards are narrow, and the numbers matter most. */}
        {chart && (
          <div className="ml-auto max-w-40 min-w-0 flex-1 max-lg:hidden">
            {chart}
          </div>
        )}
      </div>
    </Card>
  );
}
