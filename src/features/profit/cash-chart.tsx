"use client";

import { useId } from "react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  ReferenceDot,
  XAxis,
  YAxis,
} from "recharts";
import { ChartFrame, type ChartProps } from "@/components/charts/chart-frame";
import type { CashPoint } from "@/lib/domain/kpis";
import { formatMoneyCompact } from "@/lib/money/format";
import { formatMonthDay } from "@/lib/time/format";

const tick = { fontSize: 12, fill: "var(--ink-subtle)" };

type CashChartProps = ChartProps & {
  points: readonly CashPoint[];
  /** Days to mark with a dot, because a bill falls due. */
  billDays: readonly string[];
  currency: string;
};

/** Expected cash day by day. It starts at zero, so a drop looks its real size. */
export function CashChart({
  points,
  billDays,
  currency,
  height = 220,
  ...frame
}: CashChartProps) {
  const fillId = useId();
  return (
    <ChartFrame height={height} {...frame}>
      <AreaChart
        data={[...points]}
        margin={{ top: 8, right: 12, bottom: 0, left: 0 }}
        accessibilityLayer={false}
      >
        <defs>
          <linearGradient id={fillId} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="var(--brand)" stopOpacity={0.2} />
            <stop offset="100%" stopColor="var(--brand)" stopOpacity={0} />
          </linearGradient>
        </defs>
        <CartesianGrid vertical={false} stroke="var(--border)" />
        <XAxis
          dataKey="day"
          tick={tick}
          tickFormatter={formatMonthDay}
          tickLine={false}
          tickMargin={6}
          axisLine={{ stroke: "var(--border)" }}
          interval="equidistantPreserveStart"
          minTickGap={24}
        />
        <YAxis
          width={48}
          tick={tick}
          tickLine={false}
          axisLine={false}
          tickCount={4}
          tickFormatter={(cents: number) =>
            formatMoneyCompact(Math.round(cents), currency)
          }
        />
        <Area
          dataKey="balanceCents"
          // Straight from day to day: a curve would show cash nobody expects.
          type="linear"
          stroke="var(--brand)"
          strokeWidth={2}
          strokeLinecap="round"
          fill={`url(#${fillId})`}
          dot={false}
          activeDot={false}
          isAnimationActive={false}
        />
        {points
          .filter(({ day }) => billDays.includes(day))
          .map(({ day, balanceCents }) => (
            <ReferenceDot
              key={day}
              x={day}
              y={balanceCents}
              r={4.5}
              fill="var(--brand)"
              stroke="var(--surface)"
              strokeWidth={2}
              ifOverflow="visible"
            />
          ))}
      </AreaChart>
    </ChartFrame>
  );
}
