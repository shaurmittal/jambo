import type { CoverageHour } from "@/lib/domain/coverage";
import { forecastShape } from "@/lib/domain/forecast-shape";
import { formatHourLabel } from "@/lib/time/format";
import { cn } from "@/lib/utils";

// The drawing has its own units: every hour is 10 wide and the busiest is 24
// high. The browser stretches it to the space there is.
const STEP = 10;
const BAR = 7;
const HEIGHT = 24;
/** So that an hour with next to no sales still shows as a bar. */
const MIN_BAR = 1.5;

type ForecastBarsProps = {
  hours: readonly CoverageHour[];
  timeZone: string;
  className?: string;
};

/** The shape of a day: one small bar for how busy each open hour should be. */
export function ForecastBars({
  hours,
  timeZone,
  className,
}: ForecastBarsProps) {
  const { bars, busiest } = forecastShape(hours);

  return (
    <svg
      role="img"
      aria-label={
        busiest
          ? `Busiest at ${formatHourLabel(busiest.start, timeZone)}, with about ${busiest.expectedSales} sales expected that hour`
          : "No sales expected"
      }
      viewBox={`0 0 ${bars.length * STEP - (STEP - BAR)} ${HEIGHT}`}
      preserveAspectRatio="none"
      className={cn("h-6 w-full fill-brand", className)}
    >
      {bars.map(({ start, share }, index) => {
        if (share === null) return null;
        const height = Math.max(share * HEIGHT, MIN_BAR);
        return (
          <rect
            key={start.getTime()}
            x={index * STEP}
            y={HEIGHT - height}
            width={BAR}
            height={height}
          />
        );
      })}
    </svg>
  );
}
