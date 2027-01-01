import { CheckIcon, TriangleAlertIcon } from "lucide-react";
import { chipVariants } from "@/components/ui/chip";
import { InfoPopover } from "@/components/ui/info-popover";
import type { CoverageHour } from "@/lib/domain/coverage";
import type { DayView } from "@/lib/domain/schedule-view";
import {
  formatDayLong,
  formatHourLabel,
  formatHourSpan,
  formatTimeRangeWords,
} from "@/lib/time/format";
import { cn } from "@/lib/utils";

type CoverageChipProps = {
  view: Pick<DayView, "day" | "coverage" | "coverageHours">;
  timeZone: string;
};

/**
 * Whether a day has enough people: "Covered" or "Short 12–4", for the largest
 * shortage. The hours behind it open on hover, keyboard focus or a tap. A
 * closed day has no chip.
 */
export function CoverageChip({ view, timeZone }: CoverageChipProps) {
  const { day, coverage, coverageHours } = view;
  if (coverage.kind === "closed") return null;

  const isShort = coverage.kind === "short";
  const text = isShort
    ? `Short ${formatHourSpan(coverage.largest.start, coverage.largest.end, timeZone)}`
    : "Covered";
  // The chip has no room for AM and PM, so its spoken name adds the full times.
  // It starts with the words on the chip, which is what somebody who works by
  // voice says to press it.
  const name = isShort
    ? `${text}, ${formatTimeRangeWords(coverage.largest.start, coverage.largest.end, timeZone)}`
    : text;

  return (
    <InfoPopover
      title={formatDayLong(day)}
      className="w-68"
      content={<HourTable hours={coverageHours} timeZone={timeZone} />}
      trigger={
        <button
          type="button"
          aria-label={name}
          className={cn(
            chipVariants({ variant: isShort ? "warning" : "success" }),
            // 24px tall, so it is easy enough to hit with a finger.
            "min-h-6 gap-1 px-2",
          )}
        />
      }
    >
      {isShort ? (
        <TriangleAlertIcon aria-hidden className="size-3.5 shrink-0" />
      ) : (
        <CheckIcon aria-hidden className="size-3.5 shrink-0" />
      )}
      {text}
    </InfoPopover>
  );
}

/** People needed against people scheduled, for every open hour. */
function HourTable({
  hours,
  timeZone,
}: {
  hours: readonly CoverageHour[];
  timeZone: string;
}) {
  return (
    <table className="w-full border-separate border-spacing-0 text-small tabular-nums">
      <thead>
        <tr className="text-caption text-ink-muted">
          <th scope="col" className="pb-1 pl-2 text-left font-normal">
            Hour
          </th>
          <th scope="col" className="pb-1 text-right font-normal">
            Needed
          </th>
          <th scope="col" className="pr-2 pb-1 text-right font-normal">
            Scheduled
          </th>
        </tr>
      </thead>
      <tbody>
        {hours.map(({ start, needed, scheduled, short }) => (
          <tr
            // The start is the one thing that is never the same twice, even on
            // the day the clocks go back.
            key={start.getTime()}
            className={cn(
              short > 0 ? "bg-mustard-tint font-semibold" : "font-normal",
            )}
          >
            <th
              scope="row"
              className="rounded-l-md py-0.5 pl-2 text-left font-[weight:inherit]"
            >
              {formatHourLabel(start, timeZone)}
            </th>
            <td className="py-0.5 text-right">{needed}</td>
            <td className="rounded-r-md py-0.5 pr-2">
              <span className="flex items-center justify-end gap-1.5">
                {short > 0 && (
                  <span className="inline-flex items-center gap-1 text-caption font-medium text-mustard-ink">
                    <TriangleAlertIcon aria-hidden className="size-3" />
                    {short} short
                  </span>
                )}
                {scheduled}
              </span>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
