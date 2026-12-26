import { CoverageChip } from "@/features/schedule/coverage-chip";
import { InitialCircle } from "@/features/schedule/initial-circle";
import { ShiftBlock } from "@/features/schedule/shift-block";
import { TimeOffBlock } from "@/features/schedule/time-off-block";
import { WeekStatusChip } from "@/features/schedule/week-status-chip";
import type { CoverageHour } from "@/lib/domain/coverage";
import type { PlannedShift, TeamMember } from "@/lib/domain/schedule-types";
import type { DayView, ShiftView } from "@/lib/domain/schedule-view";
import { hoursOfDay, zonedTimeToUtc } from "@/lib/time/zoned";
import { Row, Section } from "./section";

const DAY = "2026-12-26";
const TIME_ZONE = "America/New_York";
const POSTED_AT = new Date("2026-12-18T22:00:00Z");

const settings = {
  timeZone: TIME_ZONE,
  weekStartsOn: 1,
  minStaffOnFloor: 1,
  transactionsPerStaffHour: 4,
  overtimeWeeklyHours: 40,
  minRestHours: 10,
};

const sam: TeamMember = {
  id: "sam",
  fullName: "Sam Carter",
  roleTitle: "Sales associate, part-time",
  maxWeeklyHours: 24,
  color: "success",
  isActive: true,
};

/** A posted shift from 12 to 4 PM, unless the example says otherwise. */
function example(
  shift: Partial<PlannedShift>,
  problems: Partial<Pick<ShiftView, "errors" | "warnings">> = {},
): ShiftView {
  return {
    shift: {
      id: "example",
      employeeId: "sam",
      startsAt: zonedTimeToUtc(DAY, "12:00", TIME_ZONE),
      endsAt: zonedTimeToUtc(DAY, "16:00", TIME_ZONE),
      breakMinutes: 0,
      note: null,
      status: "published",
      source: "manual",
      publishedAt: POSTED_AT,
      ...shift,
    },
    paidMinutes: 240,
    errors: [],
    warnings: [],
    ...problems,
  };
}

const draft = { status: "draft", publishedAt: null } as const;
const open = { employeeId: null } as const;
const jambo = { source: "jambo" } as const;

const shifts: { label: string; view: ShiftView }[] = [
  { label: "Posted", view: example({}) },
  { label: "Draft", view: example(draft) },
  { label: "From Jambo, draft", view: example({ ...jambo, ...draft }) },
  { label: "From Jambo, posted", view: example(jambo) },
  { label: "Open, draft", view: example({ ...open, ...draft }) },
  { label: "Open, posted", view: example(open) },
  {
    label: "One warning",
    view: example({}, { warnings: ["outside_availability"] }),
  },
  {
    label: "Draft, two warnings",
    view: example(draft, { warnings: ["over_max_hours", "short_rest"] }),
  },
  {
    label: "Jambo with a warning",
    view: example({ ...jambo, ...draft }, { warnings: ["short_rest"] }),
  },
  { label: "Person has left", view: example({}, { errors: ["inactive"] }) },
  {
    label: "Time off added later",
    view: example(draft, { errors: ["time_off"], warnings: ["short_rest"] }),
  },
];

/** The demo Saturday: people needed and scheduled for each open hour. */
const needed = [2, 2, 4, 4, 4, 4, 3, 3, 2, 1];
const scheduled = [2, 2, 3, 3, 3, 3, 4, 4, 2, 2];
const hours: CoverageHour[] = hoursOfDay(DAY, "10:00", "20:00", TIME_ZONE).map(
  (hour, index) => ({
    ...hour,
    endTime: "",
    expectedTransactions: null,
    needed: needed[index],
    scheduled: scheduled[index],
    short: Math.max(0, needed[index] - scheduled[index]),
  }),
);
const shortfall = {
  start: hours[2].start,
  end: hours[5].end,
  startTime: "12:00",
  endTime: "16:00",
  hours: 4,
  missingStaffHours: 4,
  peakShort: 1,
};

const coverages: DayView["coverage"][] = [
  { kind: "covered" },
  { kind: "short", largest: shortfall, runs: [shortfall] },
];

const people = [
  { name: "Priya Shah", color: "brand" },
  { name: "Marcus Bell", color: "mustard" },
  { name: "Diego Ramirez", color: "lilac" },
  { name: "Sam Carter", color: "success" },
] as const;

/** The pieces of the Schedule page, with the ones the demo data never shows. */
export function ScheduleSection() {
  return (
    <Section title="Schedule">
      <div className="grid grid-cols-2 gap-4 rounded-card border bg-surface p-5 sm:grid-cols-3 md:grid-cols-4">
        {shifts.map(({ label, view }) => (
          <div key={label} className="flex max-w-32 flex-col gap-1.5">
            <p className="text-caption text-ink-muted">{label}</p>
            <ShiftBlock
              view={view}
              person={view.shift.employeeId === null ? null : sam}
              day={DAY}
              settings={settings}
              showProblems
            />
          </div>
        ))}
        {(["moving", "lifted"] as const).map((look) => (
          <div key={look} className="flex max-w-32 flex-col gap-1.5">
            <p className="text-caption text-ink-muted">
              {look === "moving" ? "Picked up from here" : "Being carried"}
            </p>
            <ShiftBlock
              view={example({})}
              person={sam}
              day={DAY}
              settings={settings}
              showProblems
              look={look}
            />
          </div>
        ))}
        <div className="flex max-w-32 flex-col gap-1.5">
          <p className="text-caption text-ink-muted">Time off</p>
          <TimeOffBlock />
        </div>
      </div>
      <Row label="Coverage">
        {coverages.map((coverage) => (
          <CoverageChip
            key={coverage.kind}
            view={{ day: DAY, coverage, coverageHours: hours }}
            timeZone={TIME_ZONE}
          />
        ))}
      </Row>
      <Row label="Week">
        <WeekStatusChip status={{ kind: "draft" }} />
        <WeekStatusChip status={{ kind: "posted" }} />
        <WeekStatusChip
          status={{ kind: "posted_with_changes", unpostedChanges: 1 }}
        />
      </Row>
      <Row label="People">
        {people.map(({ name, color }) => (
          <InitialCircle key={name} name={name} color={color} />
        ))}
      </Row>
    </Section>
  );
}
