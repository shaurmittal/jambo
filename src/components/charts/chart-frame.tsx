"use client";

import type { ReactNode } from "react";
import { ResponsiveContainer } from "recharts";
import { cn } from "@/lib/utils";

/** What every small chart takes. */
export type ChartProps = {
  /**
   * The chart's point in one sentence, for people who cannot see it:
   * "Sales over the last 14 days, highest on Saturday at $6,953".
   */
  "aria-label": string;
  /** In pixels. Fixed, so nothing moves when the chart arrives. */
  height?: number;
  /** For the width: a chart is as wide as the room it is given. */
  className?: string;
};

/**
 * Holds a Recharts chart. To a screen reader it is one picture with one
 * sentence, so nothing drawn inside is read out as well. Give the charts inside
 * `accessibilityLayer={false}`, or each becomes a stop for the Tab key.
 *
 * The chart is only drawn once the browser knows how wide it is. Its height is
 * there from the start. A hidden chart (the KPI cards on a phone) is not drawn.
 */
export function ChartFrame({
  "aria-label": label,
  height,
  className,
  children,
}: ChartProps & { height: number; children: ReactNode }) {
  return (
    <div
      role="img"
      aria-label={label}
      data-slot="chart"
      style={{ height }}
      className={cn("w-full min-w-0", className)}
    >
      <ResponsiveContainer width="100%" height={height}>
        {children}
      </ResponsiveContainer>
    </div>
  );
}
