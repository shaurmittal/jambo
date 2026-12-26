import type { ReactNode } from "react";
import type { DayView } from "@/lib/domain/schedule-view";
import { formatDayLong, formatDayShort } from "@/lib/time/format";
import { cn } from "@/lib/utils";

/** The top of a column: "Sat 26", with the full date for screen readers. */
export function DayHeading({
  view: { day, isToday, isClosed },
}: {
  view: DayView;
}) {
  return (
    <th
      scope="col"
      aria-current={isToday ? "date" : undefined}
      className={cn(
        "px-1.5 py-3 text-left font-medium whitespace-nowrap tabular-nums",
        (isToday || isClosed) && "bg-surface-inset",
      )}
    >
      <span className="sr-only">
        {isToday && "Today, "}
        {formatDayLong(day)}
        {isClosed && ", closed"}
      </span>
      <span aria-hidden className="flex items-center gap-1.5">
        {formatDayShort(day)}
        {isToday && (
          <span className="rounded-full bg-ink px-1.5 text-caption text-surface">
            Today
          </span>
        )}
      </span>
    </th>
  );
}

/**
 * One cell of the grid. Today has a soft highlight, and stripes fill the days
 * the store is closed.
 */
export function DayCell({
  view,
  isPlain = false,
  className,
  children,
}: {
  view: DayView;
  /** For cells with text in them: no stripes, even when the store is closed. */
  isPlain?: boolean;
  className?: string;
  children: ReactNode;
}) {
  return (
    <td
      className={cn(
        "px-1.5 py-1.5 align-top",
        view.isClosed && !isPlain
          ? "bg-hatch"
          : (view.isToday || view.isClosed) && "bg-surface-inset",
        className,
      )}
    >
      <div className="flex flex-col gap-1.5">{children}</div>
    </td>
  );
}
