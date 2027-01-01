"use client";

import { useId } from "react";
import { Area, AreaChart, YAxis } from "recharts";
import { ChartFrame, type ChartProps } from "./chart-frame";

const colors = {
  success: "var(--success)",
  brand: "var(--brand)",
  neutral: "var(--border-strong)",
} as const;

type SparklineProps = ChartProps & {
  /** Oldest first, evenly spaced in time. `null` is a day without a number. */
  values: readonly (number | null)[];
  /** Green only for good news. */
  tone?: keyof typeof colors;
};

/**
 * A small line with a soft fill, to show a direction. It has no axis, and it
 * does not start at zero, so put the real number next to it.
 */
export function Sparkline({
  values,
  tone = "brand",
  height = 56,
  ...frame
}: SparklineProps) {
  const fillId = useId();
  const color = colors[tone];

  return (
    <ChartFrame height={height} {...frame}>
      <AreaChart
        data={values.map((value) => ({ value }))}
        margin={{ top: 3, right: 2, bottom: 0, left: 2 }}
        accessibilityLayer={false}
      >
        <defs>
          <linearGradient id={fillId} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor={color} stopOpacity={0.2} />
            <stop offset="100%" stopColor={color} stopOpacity={0} />
          </linearGradient>
        </defs>
        <YAxis hide domain={withRoomBelow} />
        <Area
          dataKey="value"
          // Never goes above or below the real points, as a plain curve would.
          type="monotone"
          stroke={color}
          strokeWidth={2}
          strokeLinecap="round"
          fill={`url(#${fillId})`}
          dot={false}
          activeDot={false}
          isAnimationActive={false}
        />
      </AreaChart>
    </ChartFrame>
  );
}

/** A little room under the lowest point, so the line does not sit on the edge. */
function withRoomBelow([min, max]: readonly [number, number]): [
  number,
  number,
] {
  return [min - (max - min || 1) * 0.35, max];
}
