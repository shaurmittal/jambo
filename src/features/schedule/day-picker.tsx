"use client";

import type { DayView } from "@/lib/domain/schedule-view";
import {
  formatDayLong,
  formatHours,
  formatWeekdayShort,
} from "@/lib/time/format";
import { cn } from "@/lib/utils";

type DayPickerProps = {
  days: readonly DayView[];
  selectedDay: string;
  onSelect: (day: string) => void;
};

/** The seven days across the top of the phone view, each with its hours. */
export function DayPicker({ days, selectedDay, onSelect }: DayPickerProps) {
  return (
    <div role="group" aria-label="Day" className="grid grid-cols-7 gap-1">
      {days.map(({ day, isToday, paidMinutes }) => {
        const isSelected = day === selectedDay;
        const hours = formatHours(paidMinutes);
        return (
          <button
            key={day}
            type="button"
            aria-pressed={isSelected}
            onClick={() => onSelect(day)}
            className={cn(
              "flex min-w-0 flex-col items-center rounded-control border py-2 text-caption tabular-nums transition-colors duration-150 ease-out",
              isSelected
                ? "border-ink bg-ink text-surface"
                : "bg-surface text-ink-muted hover:bg-surface-inset",
            )}
          >
            {/* Said in full, in place of the short forms that fit here. */}
            <span className="sr-only">
              {`${isToday ? "Today, " : ""}${formatDayLong(day)}, ${hours} hours`}
            </span>
            <span
              aria-hidden
              className={cn(isToday && "underline underline-offset-2")}
            >
              {formatWeekdayShort(day)}
            </span>
            <span
              aria-hidden
              className={cn(
                "text-title",
                isSelected ? "font-bold" : "font-medium text-ink",
              )}
            >
              {Number(day.slice(-2))}
            </span>
            <span aria-hidden>{hours} h</span>
            {/* The chosen day also has a bar under it, for people who cannot
                tell the dark one from the others. */}
            <span
              aria-hidden
              className={cn(
                "mt-1 h-0.5 w-5 rounded-full",
                isSelected && "bg-surface",
              )}
            />
          </button>
        );
      })}
    </div>
  );
}
