import { cn } from "@/lib/utils";

type TargetBarProps = {
  /** The point in one sentence: "Gross margin 46%, below the target of 48%". */
  "aria-label": string;
  value: number;
  target: number;
  /** The right end of the bar. The left end is 0. */
  max?: number;
  /** Good news is green. Otherwise mustard, with a word or an icon nearby. */
  tone: "success" | "warning" | "neutral";
  className?: string;
};

const fills = {
  success: "bg-success",
  warning: "bg-mustard",
  neutral: "bg-brand",
} as const;

/** A value as a filled bar, with a thin mark where it should be. */
export function TargetBar({
  "aria-label": label,
  value,
  target,
  max = 100,
  tone,
  className,
}: TargetBarProps) {
  return (
    <div
      role="img"
      aria-label={label}
      data-slot="chart"
      className={cn("relative h-5 w-full min-w-0", className)}
    >
      <div className="absolute inset-x-0 top-1/2 h-2.5 -translate-y-1/2 overflow-hidden rounded-full bg-border">
        <div
          className={cn("h-full rounded-l-full", fills[tone])}
          style={{ width: share(value, max) }}
        />
      </div>
      {/* The pale edge keeps the mark apart from the bar when they meet. */}
      <div
        className="absolute inset-y-0 w-0.5 -translate-x-1/2 rounded-full bg-ink outline-2 outline-surface"
        style={{ left: share(target, max) }}
      />
    </div>
  );
}

/** A part of `max` as a width, kept between the two ends of the bar. */
function share(value: number, max: number): string {
  if (max <= 0) return "0%";
  return `${Math.min(Math.max(value / max, 0), 1) * 100}%`;
}
