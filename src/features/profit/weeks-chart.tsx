"use client";

import { Bar, BarChart, CartesianGrid, XAxis, YAxis } from "recharts";
import { ChartFrame, type ChartProps } from "@/components/charts/chart-frame";
import type { ProfitWeek } from "@/lib/domain/profit";
import { formatMoneyCompact } from "@/lib/money/format";
import { formatMonthDay } from "@/lib/time/format";

const tick = { fontSize: 12, fill: "var(--ink-subtle)" };

/** One bar for each week, named by its first day. */
export function WeeksChart({
  weeks,
  currency,
  height = 190,
  ...frame
}: ChartProps & { weeks: readonly ProfitWeek[]; currency: string }) {
  return (
    <ChartFrame height={height} {...frame}>
      <BarChart
        data={weeks.map(({ range, grossProfitCents }) => ({
          week: formatMonthDay(range.from),
          cents: grossProfitCents,
        }))}
        margin={{ top: 8, right: 0, bottom: 0, left: 0 }}
        barCategoryGap="28%"
        accessibilityLayer={false}
      >
        <CartesianGrid vertical={false} stroke="var(--border)" />
        <XAxis
          dataKey="week"
          tick={tick}
          tickLine={false}
          tickMargin={6}
          axisLine={{ stroke: "var(--border)" }}
          interval="equidistantPreserveStart"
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
        <Bar
          dataKey="cents"
          fill="var(--brand)"
          radius={[4, 4, 0, 0]}
          isAnimationActive={false}
        />
      </BarChart>
    </ChartFrame>
  );
}
