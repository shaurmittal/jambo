"use client";

import { PlusIcon } from "lucide-react";
import { useState, type ReactNode } from "react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Chip } from "@/components/ui/chip";
import type { TeamMember } from "@/lib/domain/schedule-types";
import type { ShiftView } from "@/lib/domain/schedule-view";
import { formatMoney } from "@/lib/money/format";
import { formatDayLong, formatHours } from "@/lib/time/format";
import { DayForecast } from "./day-forecast";
import { DayPicker } from "./day-picker";
import { InitialCircle } from "./initial-circle";
import type { ScheduleGridProps } from "./schedule-grid";
import { ShiftBlock } from "./shift-block";
import { TimeOffBlock } from "./time-off-block";

/** One day at a time, for screens under 768px, where seven columns do not fit. */
export function DayList({
  view,
  settings,
  currency,
  canManage,
  editing,
}: Omit<ScheduleGridProps, "weekStart">) {
  const { days, rows, openShifts } = view;
  // It opens on today, or on the first day in a week without today.
  const [selectedDay, setSelectedDay] = useState(
    () => (days.find(({ isToday }) => isToday) ?? days[0]).day,
  );
  const index = days.findIndex(({ day }) => day === selectedDay);
  const day = days[index];
  const open = openShifts[index].shifts;
  const people = rows
    .map((row) => ({ ...row, cell: row.cells[index] }))
    .filter(({ cell }) => cell.shifts.length > 0 || cell.isTimeOff);

  const blocks = (shifts: ShiftView[], person: TeamMember | null) =>
    shifts.map((shift) => (
      <ShiftBlock
        key={shift.shift.id}
        view={shift}
        person={person}
        day={selectedDay}
        settings={settings}
        showProblems={canManage}
        onEdit={editing?.onEdit}
      />
    ));

  return (
    <div className="flex flex-col gap-4">
      <DayPicker
        days={days}
        selectedDay={selectedDay}
        onSelect={setSelectedDay}
      />
      <Card className="gap-0 py-0">
        <div className="flex flex-col gap-3 border-b p-4">
          <div className="flex items-center gap-2">
            <h2 className="text-title">{formatDayLong(selectedDay)}</h2>
            {day.isToday && <Chip>Today</Chip>}
          </div>
          <DayForecast
            view={day}
            currency={currency}
            timeZone={settings.timeZone}
            layout="row"
          />
          {editing && (
            <Button
              data-add-shift
              variant="secondary"
              onClick={() => editing.onAdd(selectedDay)}
            >
              <PlusIcon aria-hidden />
              Add shift
            </Button>
          )}
        </div>
        <ul>
          {open.length > 0 && (
            <PersonItem
              heading={<p className="font-medium">Open shifts</p>}
              content={blocks(open, null)}
            />
          )}
          {people.map(({ employee, isDeactivated, cell }) => (
            <PersonItem
              key={employee.id}
              heading={
                <>
                  <InitialCircle
                    name={employee.fullName}
                    color={employee.color}
                  />
                  <div className="min-w-0">
                    <p className="font-medium">{employee.fullName}</p>
                    <p className="text-caption text-ink-muted">
                      {employee.roleTitle}
                    </p>
                    {isDeactivated && <Chip className="mt-1">Deactivated</Chip>}
                  </div>
                </>
              }
              content={
                <>
                  {cell.isTimeOff && <TimeOffBlock />}
                  {blocks(cell.shifts, employee)}
                </>
              }
            />
          ))}
          {open.length === 0 && people.length === 0 && (
            <li className="border-b p-4 text-ink-muted">
              {day.isClosed
                ? "The store is closed."
                : "Nobody is scheduled this day."}
            </li>
          )}
        </ul>
        <div className="flex items-baseline justify-between gap-4 p-4 tabular-nums">
          <p className="font-medium">Day total</p>
          <p>
            <span className="font-medium">
              {formatHours(day.paidMinutes)} h
            </span>
            {day.costCents !== null && (
              <span className="text-ink-muted">
                {" · "}
                {formatMoney(day.costCents, currency, { cents: "always" })}
              </span>
            )}
          </p>
        </div>
      </Card>
    </div>
  );
}

/** One person (or the open shifts) on the left, their shifts on the right. */
function PersonItem({
  heading,
  content,
}: {
  heading: ReactNode;
  content: ReactNode;
}) {
  return (
    <li className="grid grid-cols-[minmax(0,1fr)_9.5rem] items-start gap-3 border-b p-4">
      <div className="flex items-start gap-2.5">{heading}</div>
      <div className="flex flex-col gap-1.5">{content}</div>
    </li>
  );
}
