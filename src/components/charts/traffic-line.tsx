"use client";

import { useId } from "react";
import {
  Area,
  AreaChart,
  ReferenceDot,
  ReferenceLine,
  XAxis,
  YAxis,
} from "recharts";
import { ChartFrame, type ChartProps } from "./chart-frame";
import { hourTicks, tickLabel, trafficPoints } from "./traffic-points";

type TrafficLineProps = ChartProps & {
  /**
   * Every open hour in order, by when it starts on the store's clock. `null`
   * is an hour without a forecast.
   */
  hours: readonly { time: string; value: number | null }[];
};

/**
 * A day's traffic by the hour, with a dot on the busiest one. Each hour's value
 * sits in the middle of that hour, so the line lines up with opening hours from
 * opening to closing.
 */
export function TrafficLine({
  hours,
  height = 104,
  ...frame
}: TrafficLineProps) {
  const fillId = useId();
  const { points, peak, opens, closes } = trafficPoints(hours);

  return (
    <ChartFrame height={height} {...frame}>
      <AreaChart
        data={points}
        margin={{ top: 8, right: 16, bottom: 0, left: 16 }}
        accessibilityLayer={false}
      >
        <defs>
          <linearGradient id={fillId} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="var(--brand)" stopOpacity={0.2} />
            <stop offset="100%" stopColor="var(--brand)" stopOpacity={0} />
          </linearGradient>
        </defs>
        <XAxis
          dataKey="minute"
          type="number"
          domain={[opens, closes]}
          ticks={hourTicks(opens, closes)}
          tickFormatter={tickLabel}
          interval={0}
          height={26}
          tickLine={false}
          tickMargin={6}
          axisLine={{ stroke: "var(--border)" }}
          // The darker of the two muted inks: these labels sit on the inset
          // panel, where the subtle one is too faint.
          tick={{ fontSize: 12, fill: "var(--ink-muted)" }}
        />
        <YAxis hide domain={[0, "dataMax"]} />
        <Area
          dataKey="value"
          type="monotone"
          stroke="var(--brand)"
          strokeWidth={2}
          strokeLinecap="round"
          fill={`url(#${fillId})`}
          dot={false}
          activeDot={false}
          isAnimationActive={false}
        />
        {peak && (
          <ReferenceLine
            segment={[
              { x: peak.minute, y: 0 },
              { x: peak.minute, y: peak.value },
            ]}
            stroke="var(--brand)"
            strokeDasharray="3 3"
          />
        )}
        {peak && (
          <ReferenceDot
            x={peak.minute}
            y={peak.value}
            r={5}
            fill="var(--brand)"
            stroke="var(--surface)"
            strokeWidth={2}
            ifOverflow="visible"
          />
        )}
      </AreaChart>
    </ChartFrame>
  );
}
