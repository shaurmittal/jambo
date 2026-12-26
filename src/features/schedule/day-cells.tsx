import type { ReactNode, Ref } from "react";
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
        // Where the grid starts out when it has to scroll sideways. See
        // `useScrollToToday`, which does the same for older browsers.
        isToday && "scroll-mr-6 [scroll-initial-target:nearest]",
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

export type DayCellProps = {
  view: DayView;
  /** For cells with text in them: no stripes, even when the store is closed. */
  isPlain?: boolean;
  /** The button that fills the cell, behind its shifts. */
  addTarget?: ReactNode;
  /** A shift is held over it, and would land here. */
  isTarget?: boolean;
  ref?: Ref<HTMLTableCellElement>;
  className?: string;
  children: ReactNode;
};

/**
 * One cell of the grid. Today has a soft highlight, and stripes fill the days
 * the store is closed. The cell a shift is held over gets a strong outline.
 */
export function DayCell({
  view,
  isPlain = false,
  addTarget,
  isTarget = false,
  ref,
  className,
  children,
}: DayCellProps) {
  return (
    <td
      ref={ref}
      data-drop-target={isTarget || undefined}
      className={cn(
        "relative px-1.5 py-1.5 align-top",
        isTarget
          ? "bg-lilac-tint outline-2 -outline-offset-2 outline-ink"
          : view.isClosed && !isPlain
            ? "bg-hatch"
            : (view.isToday || view.isClosed) && "bg-surface-inset",
        className,
      )}
    >
      {addTarget}
      {/* This box lies over the button, so it lets clicks through. The shifts
          in it take their own. */}
      <div className="pointer-events-none relative flex flex-col gap-1.5 *:pointer-events-auto">
        {children}
      </div>
    </td>
  );
}
