import { formatTimeOfDay } from "@/lib/time/format";
import { minutesOfTime, timeOfMinutes } from "@/lib/time/zoned";

type Hour = { time: string; value: number | null };
type Peak = { minute: number; value: number };

/**
 * The hours placed on a line of minutes since midnight, each in the middle of
 * its hour. The first of several equally busy hours is the peak.
 */
export function trafficPoints(hours: readonly Hour[]) {
  const points = hours.map(({ time, value }) => ({
    minute: minutesOfTime(time) + 30,
    value,
  }));
  const peak = points.reduce<Peak | null>(
    (best, { minute, value }) =>
      value !== null && value > (best?.value ?? 0) ? { minute, value } : best,
    null,
  );
  return {
    points,
    peak,
    opens: points.length > 0 ? points[0].minute - 30 : 0,
    closes: points.length > 0 ? points[points.length - 1].minute + 30 : 60,
  };
}

/** Every second hour from opening. Every hour in a day of 5 hours or less. */
export function hourTicks(opens: number, closes: number): number[] {
  const step = closes - opens > 5 * 60 ? 120 : 60;
  const count = Math.floor((closes - opens) / step) + 1;
  return Array.from({ length: count }, (_, index) => opens + index * step);
}

/** 840 is "2pm". */
export function tickLabel(minute: number): string {
  return formatTimeOfDay(timeOfMinutes(minute)).replace(" ", "").toLowerCase();
}
