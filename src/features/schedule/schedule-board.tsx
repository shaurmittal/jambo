"use client";

import { useMemo, useRef } from "react";
import { buildWeekView } from "@/lib/domain/schedule-view";
import { DayList } from "./day-list";
import type { ScheduleWeek } from "./queries";
import { ScheduleGrid } from "./schedule-grid";
import {
  ScheduleActions,
  ScheduleHeader,
  ScheduleToolbar,
} from "./schedule-header";
import { ShiftDialog } from "./shift-dialog";
import { ShiftMover } from "./shift-mover";
import { SummaryStrip } from "./summary-strip";
import { TeamSheet } from "./team-sheet";
import { useShiftEditor } from "./use-shift-editor";
import { WeekPicker } from "./week-picker";
import { WeekStatusChip } from "./week-status-chip";

/**
 * The whole Schedule page for one week.
 *
 * It gets the week's facts and works out every number itself, with the same
 * function the server would use. When a shift is added, changed or deleted, the
 * list of shifts changes here in the browser first, and every total, chip and
 * warning follows at once without waiting for the server.
 *
 * No component below this one adds anything up. They show what `buildWeekView`
 * answered.
 */
export function ScheduleBoard({
  input: serverInput,
  currency,
  canManage,
  teamTimeOff,
}: ScheduleWeek) {
  const { input, editing, dialog } = useShiftEditor(serverInput);
  const boardRef = useRef<HTMLDivElement>(null);
  const view = useMemo(() => buildWeekView(input), [input]);
  const shared = {
    view,
    settings: input.settings,
    currency,
    canManage,
    editing: canManage ? editing : null,
  };

  const grid = <ScheduleGrid weekStart={input.weekStart} {...shared} />;

  return (
    <div ref={boardRef} className="flex flex-col gap-6">
      <ScheduleHeader>
        <ScheduleToolbar>
          <WeekPicker weekStart={input.weekStart} />
          {canManage && (
            <ScheduleActions>
              {teamTimeOff && (
                <TeamSheet
                  input={input}
                  timeOff={teamTimeOff}
                  currency={currency}
                />
              )}
            </ScheduleActions>
          )}
        </ScheduleToolbar>
        <WeekStatusChip status={view.status} />
      </ScheduleHeader>

      {!view.hasShifts && (
        <p className="text-body text-ink-muted">
          There are no shifts this week yet.
          {canManage && " Add the first one below."}
        </p>
      )}

      {/* Both layouts are always there and the width of the screen picks one.
          The server does not know the width, so choosing in code would make the
          page jump. On a phone the day comes before the totals. */}
      <div className="md:hidden">
        <DayList {...shared} />
      </div>
      <SummaryStrip
        summary={view.summary}
        currency={currency}
        canManage={canManage}
      />
      <div className="max-md:hidden">
        {canManage ? (
          <ShiftMover view={view} input={input} onMove={editing.onMove}>
            {grid}
          </ShiftMover>
        ) : (
          grid
        )}
      </div>

      {canManage && (
        <ShiftDialog
          {...dialog}
          input={input}
          people={view.rows.map(({ employee }) => employee)}
          boardRef={boardRef}
        />
      )}
    </div>
  );
}
