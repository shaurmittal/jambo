"use client";

import { useMemo, useRef, useState } from "react";
import { printableWeek } from "@/lib/domain/print-week";
import { buildWeekView } from "@/lib/domain/schedule-view";
import { CheckCoverageButton } from "./check-coverage-button";
import { CopyReport } from "./copy-report";
import { CopyWeekButton } from "./copy-week-button";
import { DayList } from "./day-list";
import { JamboSuggests } from "./jambo-suggests";
import { PostWeekButton } from "./post-week-button";
import { PrintButton } from "./print-button";
import { PrintWeek } from "./print-week";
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
import { useWeekCopy } from "./use-week-copy";
import { WarningsSheet } from "./warnings-sheet";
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
  suggestions,
}: ScheduleWeek) {
  const { input, editing, dialog } = useShiftEditor(serverInput);
  const boardRef = useRef<HTMLDivElement>(null);
  const view = useMemo(() => buildWeekView(input), [input]);
  const { notice, ...copying } = useWeekCopy(input);
  // For the phone view. It opens on today, or on the first day in a week
  // without today.
  const [selectedDay, setSelectedDay] = useState(
    () => (view.days.find(({ isToday }) => isToday) ?? view.days[0]).day,
  );
  const shared = {
    view,
    settings: input.settings,
    currency,
    canManage,
    editing: canManage ? editing : null,
  };

  const grid = <ScheduleGrid weekStart={input.weekStart} {...shared} />;

  return (
    <>
      <div ref={boardRef} className="flex flex-col gap-6 print:hidden">
        <ScheduleHeader>
          <ScheduleToolbar>
            <WeekPicker weekStart={input.weekStart} />
            <ScheduleActions>
              {teamTimeOff && (
                <TeamSheet
                  input={input}
                  timeOff={teamTimeOff}
                  currency={currency}
                />
              )}
              <PrintButton />
              {canManage && (
                <>
                  <CheckCoverageButton weekStart={input.weekStart} />
                  <CopyWeekButton
                    hasShifts={view.hasShifts}
                    isBusy={copying.isBusy}
                    onCopy={copying.copy}
                  />
                  <PostWeekButton
                    input={input}
                    view={view}
                    currency={currency}
                  />
                </>
              )}
            </ScheduleActions>
          </ScheduleToolbar>
          <WeekStatusChip status={view.status} />
        </ScheduleHeader>

        <CopyReport notice={notice} onDismiss={copying.dismiss} />

        {suggestions && (
          <JamboSuggests
            suggestions={suggestions}
            input={input}
            currency={currency}
          />
        )}

        {!view.hasShifts && (
          <p className="text-body text-ink-muted">
            There are no shifts this week yet.
            {canManage && " Add the first one below, or copy last week."}
          </p>
        )}

        {/* Both layouts are always there and the width of the screen picks one.
            The server does not know the width, so choosing in code would make the
            page jump. On a phone the day comes before the totals. */}
        <div className="md:hidden">
          <DayList
            {...shared}
            selectedDay={selectedDay}
            onSelectDay={setSelectedDay}
          />
        </div>
        <SummaryStrip
          summary={view.summary}
          currency={currency}
          canManage={canManage}
          warningsButton={
            canManage && (
              <WarningsSheet
                view={view}
                settings={input.settings}
                onShowDay={setSelectedDay}
                boardRef={boardRef}
              />
            )
          }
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

      {/* What comes out on paper instead of everything above. */}
      <PrintWeek
        week={printableWeek(view)}
        weekStart={input.weekStart}
        timeZone={input.settings.timeZone}
      />
    </>
  );
}
