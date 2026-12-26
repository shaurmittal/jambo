"use client";

import { useRef } from "react";
import { Card } from "@/components/ui/card";
import type { WeekView, WeekViewInput } from "@/lib/domain/schedule-view";
import { formatMoney } from "@/lib/money/format";
import { formatHours, formatWeekRangeLong } from "@/lib/time/format";
import { cn } from "@/lib/utils";
import { DayCell, DayHeading } from "./day-cells";
import { DayForecast } from "./day-forecast";
import { EmployeeHeading } from "./employee-heading";
import { ShiftCell } from "./shift-cell";
import type { ShiftEditing } from "./shift-editing";
import { useScrollToToday } from "./use-scroll-to-today";

export type ScheduleGridProps = {
  view: WeekView;
  weekStart: string;
  settings: WeekViewInput["settings"];
  currency: string;
  /** Whether to point out problems. */
  canManage: boolean;
  /** `null` for people who may only look. */
  editing: ShiftEditing | null;
};

// The first column stays put while the days scroll sideways under it, so it
// needs a background of its own.
const rowHeading =
  "sticky left-0 z-10 border-r bg-surface px-3 py-3 text-left align-top font-normal min-[1400px]:px-4";

/**
 * The week as a table: a column for each day, a row for each person. For
 * screens of 768px and wider. Narrower ones get `DayList`.
 */
export function ScheduleGrid({
  view,
  weekStart,
  settings,
  currency,
  canManage,
  editing,
}: ScheduleGridProps) {
  const { days, openShifts, rows } = view;
  const { timeZone } = settings;
  const scrollerRef = useRef<HTMLDivElement>(null);
  useScrollToToday(scrollerRef);

  const shared = { settings, showProblems: canManage, editing };

  return (
    <Card className="gap-0 py-0">
      {/* When the table is wider than the card, the card scrolls and the page
          does not. A tab stop lets the arrow keys scroll it. "relative" keeps
          the hidden texts inside, or they would widen the page. The scroll
          padding is as wide as the first column, so that a shift the keyboard
          goes to never ends up underneath it. */}
      <div
        ref={scrollerRef}
        role="region"
        aria-label="Week schedule"
        tabIndex={0}
        className="relative scroll-pl-40 overflow-x-auto rounded-card min-[1400px]:scroll-pl-46"
      >
        <table className="w-full min-w-240 table-fixed border-separate border-spacing-0 text-small [&_tbody>tr>*]:border-b [&_thead>tr>*]:border-b">
          <caption className="sr-only">
            Shifts for {formatWeekRangeLong(weekStart)}, by person and day
          </caption>
          <colgroup>
            <col className="w-40 min-[1400px]:w-46" />
            <col span={7} />
          </colgroup>
          <thead>
            <tr>
              <td className="sticky left-0 z-10 border-r bg-surface" />
              {days.map((day) => (
                <DayHeading key={day.day} view={day} />
              ))}
            </tr>
          </thead>
          <tbody>
            <tr>
              <th scope="row" className={rowHeading}>
                <span className="font-medium">Forecast</span>
                <span className="block text-caption text-ink-muted">
                  Expected sales and cover
                </span>
              </th>
              {days.map((day) => (
                <DayCell key={day.day} view={day} isPlain className="py-3">
                  <DayForecast
                    view={day}
                    currency={currency}
                    timeZone={timeZone}
                    layout="column"
                  />
                </DayCell>
              ))}
            </tr>
            <tr>
              <th scope="row" className={cn(rowHeading, "font-medium")}>
                Open shifts
              </th>
              {openShifts.map(({ day, shifts }, index) => (
                <ShiftCell
                  key={day}
                  view={days[index]}
                  person={null}
                  shifts={shifts}
                  {...shared}
                />
              ))}
            </tr>
            {rows.map((row) => (
              <tr key={row.employee.id}>
                <th scope="row" className={rowHeading}>
                  <EmployeeHeading row={row} />
                </th>
                {row.cells.map(({ day, shifts, isTimeOff }, index) => (
                  <ShiftCell
                    key={day}
                    view={days[index]}
                    person={row.employee}
                    shifts={shifts}
                    isTimeOff={isTimeOff}
                    // Nobody new is planned on a day off or after they left.
                    canAdd={!isTimeOff && !row.isDeactivated}
                    {...shared}
                  />
                ))}
              </tr>
            ))}
          </tbody>
          <tfoot>
            <tr>
              <th scope="row" className={cn(rowHeading, "font-medium")}>
                Day total
              </th>
              {days.map((day) => (
                <DayCell
                  key={day.day}
                  view={day}
                  isPlain
                  className="py-3 tabular-nums"
                >
                  <p className="font-medium">
                    {formatHours(day.paidMinutes)} h
                  </p>
                  {day.costCents !== null && (
                    <p className="text-caption text-ink-muted">
                      {formatMoney(day.costCents, currency, {
                        cents: "always",
                      })}
                    </p>
                  )}
                </DayCell>
              ))}
            </tr>
          </tfoot>
        </table>
      </div>
    </Card>
  );
}
