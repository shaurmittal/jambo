"use client";

import { useMemo } from "react";
import { buildWeekView } from "@/lib/domain/schedule-view";
import { DayList } from "./day-list";
import type { ScheduleWeek } from "./queries";
import { ScheduleGrid } from "./schedule-grid";
import { ScheduleHeader } from "./schedule-header";
import { SummaryStrip } from "./summary-strip";
import { WeekPicker } from "./week-picker";
import { WeekStatusChip } from "./week-status-chip";

/**
 * The whole Schedule page for one week.
 *
 * It gets the week's facts and works out every number itself, with the same
 * function the server would use. That is for the next steps of this page: when
 * a shift is dragged, the list of shifts changes here in the browser, and every
 * total, chip and warning follows at once without waiting for the server.
 *
 * No component below this one adds anything up. They show what `buildWeekView`
 * answered.
 */
export function ScheduleBoard({ input, currency, canManage }: ScheduleWeek) {
  const view = useMemo(() => buildWeekView(input), [input]);
  const shared = { view, settings: input.settings, currency, canManage };

  return (
    <div className="flex flex-col gap-6">
      <ScheduleHeader>
        <WeekPicker weekStart={input.weekStart} />
        <WeekStatusChip status={view.status} />
      </ScheduleHeader>

      <SummaryStrip
        summary={view.summary}
        currency={currency}
        canManage={canManage}
      />

      {!view.hasShifts && (
        <p className="text-body text-ink-muted">
          There are no shifts this week yet.
        </p>
      )}

      {/* Both layouts are always there and the width of the screen picks one.
          The server does not know the width, so choosing in code would make the
          page jump. */}
      <div className="max-md:hidden">
        <ScheduleGrid weekStart={input.weekStart} {...shared} />
      </div>
      <div className="md:hidden">
        <DayList {...shared} />
      </div>
    </div>
  );
}
