import { CheckIcon, TriangleAlertIcon } from "lucide-react";
import type { ReactNode } from "react";
import { Card } from "@/components/ui/card";
import { Chip } from "@/components/ui/chip";
import type { WeekSummary } from "@/lib/domain/schedule-view";
import { formatMoney, formatPercent } from "@/lib/money/format";
import { formatHours } from "@/lib/time/format";
import { cn } from "@/lib/utils";
import { shiftCountText, unpricedNote } from "./summary-text";

type SummaryStripProps = {
  summary: WeekSummary;
  currency: string;
  /** Staff see only the hours and the open shifts. */
  canManage: boolean;
  /** `WarningsSheet`, which lies over the card and makes it a button. */
  warningsButton?: ReactNode;
};

/** The week in five numbers. */
export function SummaryStrip({
  summary,
  currency,
  canManage,
  warningsButton,
}: SummaryStripProps) {
  const { openShiftCount, issueCount, shiftCount } = summary;
  return (
    <section
      aria-label="Week summary"
      className={cn(
        "grid grid-cols-2 gap-3 md:gap-4",
        // The money cards hold the longest numbers, so they get more room.
        canManage
          ? "lg:grid-cols-12 xl:grid-cols-[0.95fr_1.5fr_1.6fr_0.9fr_0.85fr]"
          : "lg:max-w-md",
      )}
    >
      <SummaryCard
        label="Hours"
        value={formatHours(summary.paidMinutes)}
        className={cn(canManage && "lg:col-span-3 xl:col-span-1")}
      >
        {shiftCountText(shiftCount)}
      </SummaryCard>
      {canManage && (
        <>
          <LaborCostCard summary={summary} currency={currency} />
          <LaborPercentCard summary={summary} />
        </>
      )}
      <SummaryCard
        label="Open shifts"
        value={`${openShiftCount}`}
        className={cn(canManage && "lg:col-span-6 xl:col-span-1")}
      >
        {openShiftCount === 0 ? "None to fill" : "To fill"}
      </SummaryCard>
      {canManage && (
        <SummaryCard
          label="Warnings"
          value={`${issueCount}`}
          className="lg:col-span-6 xl:col-span-1"
        >
          {issueCount === 0 ? (
            "All clear"
          ) : (
            <span className="inline-flex items-center gap-1">
              <TriangleAlertIcon aria-hidden className="size-3.5" />
              See the list
            </span>
          )}
          {warningsButton}
        </SummaryCard>
      )}
    </section>
  );
}

function LaborCostCard({
  summary: { costCents, unpricedShiftCount },
  currency,
}: Pick<SummaryStripProps, "summary" | "currency">) {
  // `null` means this person may not see pay. Never write "$0" for that.
  if (costCents === null) return null;
  const unpriced = unpricedNote(unpricedShiftCount);
  return (
    <SummaryCard
      label="Labor cost"
      // To the cent, so that it can be held next to payroll.
      value={formatMoney(costCents, currency, { cents: "always" })}
      className="lg:col-span-4 xl:col-span-1"
    >
      {unpriced ? (
        <span className="inline-flex items-start gap-1">
          <TriangleAlertIcon aria-hidden className="mt-0.5 size-3.5 shrink-0" />
          {unpriced}
        </span>
      ) : (
        "Before overtime"
      )}
    </SummaryCard>
  );
}

function LaborPercentCard({
  summary: {
    laborPct,
    laborTargetPct,
    isOverTarget,
    unpricedShiftCount,
    shiftCount,
  },
}: Pick<SummaryStripProps, "summary">) {
  const target = `Target ${formatPercent(laborTargetPct)}`;
  const className = "col-span-2 lg:col-span-5 xl:col-span-1";
  if (laborPct === null) {
    return (
      <SummaryCard
        label="Labor"
        value="No forecast yet"
        isValueWords
        className={className}
      >
        <Chip>{target}</Chip>
      </SummaryCard>
    );
  }
  // With part of the cost missing, "on target" would be a guess. Over the
  // target is true either way, because the real cost can only be higher.
  // An empty week has not earned a green check either.
  const isUnsure = Boolean(unpricedShiftCount) || shiftCount === 0;
  const chip = isOverTarget
    ? ({ variant: "warning", icon: <TriangleAlertIcon /> } as const)
    : isUnsure
      ? ({ variant: "neutral" } as const)
      : ({ variant: "success", icon: <CheckIcon /> } as const);
  return (
    <SummaryCard
      label="Labor"
      value={formatPercent(laborPct)}
      className={className}
    >
      of forecast
      <Chip {...chip}>
        {target}
        {isOverTarget && <span className="sr-only">, over target</span>}
      </Chip>
    </SummaryCard>
  );
}

type SummaryCardProps = {
  label: string;
  value: string;
  /** Words in place of a number, which would not fit at the big size. */
  isValueWords?: boolean;
  /** One short line under the number. */
  children: ReactNode;
  className?: string;
};

function SummaryCard({
  label,
  value,
  isValueWords = false,
  children,
  className,
}: SummaryCardProps) {
  return (
    <Card
      size="sm"
      className={cn("relative gap-0 px-4 py-3.5 lg:px-5 lg:py-5", className)}
    >
      <h2 className="section-label">{label}</h2>
      {/* The big number needs a wide card, so phones get a smaller one. */}
      <p
        className={cn(
          "mt-1 text-title tabular-nums lg:mt-2",
          // The same line height either way keeps the cards level.
          isValueWords ? "lg:leading-9.5" : "lg:text-kpi",
        )}
      >
        {value}
      </p>
      <div className="mt-1 flex min-h-6 flex-wrap items-center gap-x-2 gap-y-1 text-small text-ink-muted">
        {children}
      </div>
    </Card>
  );
}
