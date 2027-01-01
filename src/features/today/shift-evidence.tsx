import { UserPlusIcon } from "lucide-react";
import { tickLabel, trafficPoints } from "@/components/charts/traffic-points";
import { TrafficLine } from "@/components/charts/traffic-line";
import { InitialCircle } from "@/features/schedule/initial-circle";
import type {
  AddShiftEvidence,
  AddShiftMetrics,
  AddShiftPayload,
} from "@/lib/domain/recommendation-payloads";
import type { EmployeeColor } from "@/lib/domain/schedule-enums";
import { firstName } from "@/lib/domain/shift-messages";
import { shiftMinutes } from "@/lib/domain/shifts";
import {
  formatTimeRange,
  formatWeekday,
  formatWeekdayShort,
} from "@/lib/time/format";
import { minutesOfTime, utcToZoned } from "@/lib/time/zoned";
import { cn } from "@/lib/utils";
import { EvidencePanel } from "./evidence-panel";

type ShiftEvidenceProps = {
  payload: AddShiftPayload;
  metrics: AddShiftMetrics;
  evidence: AddShiftEvidence;
  /** The person's color on the schedule, when it is known. */
  color: EmployeeColor | null;
  timeZone: string;
};

/** When the shift is, whose it is, and how busy that day is expected to be. */
export function ShiftEvidence({
  payload: { startsAt, endsAt },
  metrics: { employeeName },
  evidence,
  color,
  timeZone,
}: ShiftEvidenceProps) {
  const { day, aboveNormalPct } = evidence;
  const isBusier = aboveNormalPct !== null && aboveNormalPct > 0;
  const hours = evidence.hours.map(({ time, expectedTransactions }) => ({
    time,
    value: expectedTransactions,
  }));
  return (
    <EvidencePanel className="flex flex-1 flex-col gap-3 px-4 pt-3.5 pb-2">
      <p className="font-semibold">
        {formatWeekdayShort(day)}{" "}
        {formatTimeRange(new Date(startsAt), new Date(endsAt), timeZone)}
      </p>
      <OpeningHoursBar
        hours={evidence.hours}
        start={utcToZoned(new Date(startsAt), timeZone).minutes}
        // A shift can end at midnight, which is 0 on the clock of the next day.
        minutes={shiftMinutes({
          startsAt: new Date(startsAt),
          endsAt: new Date(endsAt),
        })}
      />
      <div className="flex items-center gap-2.5">
        {employeeName ? (
          <InitialCircle name={employeeName} color={color ?? "lilac"} />
        ) : (
          <span
            aria-hidden
            className="flex size-8 shrink-0 items-center justify-center rounded-full border border-dashed border-border-strong text-ink-muted"
          >
            <UserPlusIcon className="size-4" />
          </span>
        )}
        <span>{employeeName ? firstName(employeeName) : "Open shift"}</span>
      </div>
      <div className="mt-auto flex flex-col gap-1 border-t pt-3">
        <p className="text-small font-semibold">
          {isBusier
            ? `+${aboveNormalPct}% traffic surge`
            : "Expected traffic that day"}
        </p>
        <TrafficLine
          aria-label={trafficSentence(evidence)}
          hours={hours}
          height={98}
        />
      </div>
    </EvidencePanel>
  );
}

/**
 * The store's open hours as a row of pills, with the shift's hours in brown.
 * The line above it says the same in words.
 */
function OpeningHoursBar({
  hours,
  start,
  minutes,
}: {
  hours: AddShiftEvidence["hours"];
  /** When the shift starts, in minutes since midnight, and how long it is. */
  start: number;
  minutes: number;
}) {
  return (
    <div aria-hidden className="flex gap-0.5">
      {hours.map(({ time }) => {
        const minute = minutesOfTime(time);
        return (
          <span
            key={time}
            className={cn(
              "h-2.5 flex-1 rounded-full",
              minute >= start && minute < start + minutes
                ? "bg-brand"
                : "bg-border",
            )}
          />
        );
      })}
    </div>
  );
}

/** "Saturday traffic peaks at 1pm, 38% above a normal Saturday." */
function trafficSentence({
  day,
  hours,
  aboveNormalPct,
}: AddShiftEvidence): string {
  const weekday = formatWeekday(day);
  const { peak } = trafficPoints(
    hours.map(({ time, expectedTransactions }) => ({
      time,
      value: expectedTransactions,
    })),
  );
  if (!peak) return `There is no forecast for ${weekday}.`;
  const change =
    aboveNormalPct === null || aboveNormalPct === 0
      ? ""
      : `, ${Math.abs(aboveNormalPct)}% ${aboveNormalPct > 0 ? "above" : "below"} a normal ${weekday}`;
  return `${weekday} traffic peaks at ${tickLabel(peak.minute - 30)}${change}.`;
}
