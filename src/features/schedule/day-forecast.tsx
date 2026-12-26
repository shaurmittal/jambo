import type { DayView } from "@/lib/domain/schedule-view";
import { formatMoneyCompact } from "@/lib/money/format";
import { cn } from "@/lib/utils";
import { CoverageChip } from "./coverage-chip";
import { ForecastBars } from "./forecast-bars";

type DayForecastProps = {
  view: DayView;
  currency: string;
  timeZone: string;
  /** Under each other in the grid, or on one line in the phone's day view. */
  layout: "column" | "row";
};

/** What one day should sell, when it is busy, and whether it has the people. */
export function DayForecast({
  view,
  currency,
  timeZone,
  layout,
}: DayForecastProps) {
  if (view.isClosed) {
    return <p className="text-small text-ink-muted">Closed</p>;
  }

  const isRow = layout === "row";
  const hasForecast = view.forecastSalesCents !== null;
  return (
    <div
      className={cn(
        "flex",
        isRow ? "items-center gap-3" : "flex-col items-start gap-1.5",
      )}
    >
      <p className="text-body font-medium text-ink tabular-nums">
        {view.forecastSalesCents === null ? (
          <span aria-hidden>–</span>
        ) : (
          <>
            {formatMoneyCompact(view.forecastSalesCents, currency)}
            <span className="sr-only"> expected sales</span>
          </>
        )}
        {isRow && hasForecast && (
          <span aria-hidden className="text-small text-ink-muted">
            {" "}
            expected
          </span>
        )}
      </p>
      {hasForecast ? (
        <ForecastBars
          hours={view.coverageHours}
          timeZone={timeZone}
          className={isRow ? "max-w-20 min-w-10 flex-1" : "max-w-24"}
        />
      ) : (
        <p className="flex h-6 items-center text-caption text-ink-muted">
          No forecast
        </p>
      )}
      <div className={cn(isRow && "ml-auto")}>
        <CoverageChip view={view} timeZone={timeZone} />
      </div>
    </div>
  );
}
