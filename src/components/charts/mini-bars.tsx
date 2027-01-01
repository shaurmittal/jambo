"use client";

import { Bar, BarChart, Rectangle, YAxis } from "recharts";
import { ChartFrame, type ChartProps } from "./chart-frame";

type MiniBarsProps = ChartProps & {
  /** Oldest first. `null` is a day without a number, and gets no bar. */
  values: readonly (number | null)[];
  /** Which bar to pick out, for example the highest day. */
  highlightIndex?: number | null;
  /**
   * "tint" is pale bars, so that a highlighted one stands out. "solid" is for
   * bars that carry the message themselves.
   */
  tone?: "tint" | "solid";
};

/**
 * Small bars for one series. They start at zero. A zero is drawn as a thin
 * stub: a day with nothing is still a day.
 */
export function MiniBars({
  values,
  highlightIndex = null,
  tone = "tint",
  height = 56,
  ...frame
}: MiniBarsProps) {
  const plain = tone === "solid" ? "var(--brand)" : "var(--brand-tint)";

  return (
    <ChartFrame height={height} {...frame}>
      <BarChart
        data={values.map((value) => ({ value }))}
        margin={{ top: 0, right: 0, bottom: 0, left: 0 }}
        barCategoryGap="18%"
        accessibilityLayer={false}
      >
        {/* The 1 keeps a row of only zeros flat. */}
        <YAxis hide domain={[0, (max: number) => Math.max(max, 1)]} />
        <Bar
          dataKey="value"
          minPointSize={2}
          isAnimationActive={false}
          shape={({ x, y, width, height: barHeight, index }) => (
            <Rectangle
              x={x}
              y={y}
              width={width}
              height={barHeight}
              radius={[2, 2, 0, 0]}
              isAnimationActive={false}
              fill={
                index === highlightIndex
                  ? "var(--brand)"
                  : values[index] === 0
                    ? "var(--border)"
                    : plain
              }
            />
          )}
        />
      </BarChart>
    </ChartFrame>
  );
}
