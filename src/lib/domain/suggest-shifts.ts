/**
 * Jambo's staffing rule, version 0: where the week is short of people, suggest
 * one shift, and the person it suits best.
 *
 * "Staffing suggestions (rules, version 0)" in docs/04-phase-1.md has the
 * rule. It runs when the owner presses Check coverage, and in the demo seed.
 *
 * It decides nothing about coverage or about who may work when. Those answers
 * come from `coverageForWeek` and `checkShift`, the same ones the Schedule page
 * uses, so a suggestion never disagrees with the page. Every sentence comes
 * from a template filled with numbers worked out here.
 *
 * The seed script loads this file with plain Node, so imports are relative and
 * end in ".ts".
 */
import { formatMoney } from "../money/format.ts";
import {
  formatDayMedium,
  formatTimeRange,
  formatTimeRangeWords,
  formatWeekday,
  formatWeekdayShort,
} from "../time/format.ts";
import {
  businessDayOf,
  minutesOfTime,
  timeOfMinutes,
  utcToZoned,
} from "../time/zoned.ts";
import {
  coverageForWeek,
  openingTimesOn,
  staffNeeded,
  type DayCoverage,
  type ShortfallRun,
} from "./coverage.ts";
import {
  averageHourlyRateCents,
  shiftCostCents,
  weeklyPaidMinutes,
} from "./labor.ts";
import type {
  AddShiftEvidence,
  AddShiftPayload,
  RecommendationChip,
  StaffingSuggestion,
} from "./recommendation-payloads.ts";
import type {
  PlannedShift,
  ScheduleShift,
  TeamMember,
} from "./schedule-types.ts";
import type { WeekViewInput } from "./schedule-view.ts";
import { checkShiftInWeek } from "./shift-edit.ts";
import { firstName } from "./shift-messages.ts";
import {
  defaultBreakMinutes,
  paidMinutes,
  shiftMinutes,
  shiftsOnDay,
} from "./shifts.ts";

const GENERATOR_VERSION = "rules-0";
const MAX_SUGGESTIONS = 3;
const MIN_SHIFT_HOURS = 3;
const MAX_SHIFT_HOURS = 8;
/** From here up a day counts as busy. "Coming up" on Today uses the same 20%. */
const BUSY_DAY_PCT = 20;
const HOUR_MS = 60 * 60 * 1000;

/** A staffing suggestion for this week that is in the database already. */
export type ExistingSuggestion = {
  id: string;
  /** `false`: the owner approved or skipped it. */
  isPending: boolean;
  /** What Jambo proposed, not what the owner made of it. */
  payload: AddShiftPayload;
};

export type SuggestShiftsInput = {
  week: WeekViewInput;
  now: Date;
  /** For example "USD". */
  currency: string;
  /** The forecast is made up, and the suggestion has to say so. */
  isDemo: boolean;
  /** Jambo is still learning this store. */
  isCalibrating: boolean;
  /** Leave out the expired ones: a gap that opens again may be asked again. */
  existing: readonly ExistingSuggestion[];
};

export type SuggestShiftsResult = {
  /** New ones only, the largest gap first. */
  suggestions: StaffingSuggestion[];
  /** Pending ones that are no longer needed, or can no longer be worked. */
  filledIds: string[];
  /** Whether any gap still to come is left, decided or not. */
  hasGaps: boolean;
  /**
   * When a gap that is going on right now ends. Nobody can work a shift that
   * has begun, so it gets no suggestion, but it must not be passed over either.
   */
  shortUntil: Date | null;
};

/** A gap with the shift that would cover it. Nobody has it yet. */
type Proposal = {
  day: DayCoverage;
  gap: ShortfallRun;
  shift: ScheduleShift;
  key: string;
};

export function suggestShifts(input: SuggestShiftsInput): SuggestShiftsResult {
  const { week, now, existing } = input;
  const { timeZone } = week.settings;

  const coverage = coverageForWeek(week);
  const running = coverage
    .flatMap(({ gaps }) => gaps)
    .find(({ start, end }) => start <= now && end > now);
  const proposals = coverage
    .flatMap((day) => day.gaps.map((gap) => propose(day, gap, timeZone)))
    // Nobody can work a shift that has already begun.
    .filter(({ gap, shift }) => gap.start > now && shift.startsAt > now)
    // Sorting keeps the order of equals, so the earlier gap wins a tie.
    .toSorted((a, b) => b.gap.missingStaffHours - a.gap.missingStaffHours);

  const byKey = new Map(proposals.map((one) => [one.key, one]));
  const keyOf = ({ payload }: ExistingSuggestion) =>
    keyFor(
      { start: new Date(payload.startsAt), end: new Date(payload.endsAt) },
      timeZone,
    );
  const isStillGood = (one: ExistingSuggestion) => {
    const proposal = byKey.get(keyOf(one));
    return proposal !== undefined && stillFits(one, proposal, week);
  };

  const pending = existing.filter(({ isPending }) => isPending);
  const kept = pending.filter(isStillGood);
  // An owner who already said yes or no is not asked the same thing again.
  const settled = new Set(
    [...kept, ...existing.filter(({ isPending }) => !isPending)].map(keyOf),
  );

  // The week as it would be if everything suggested so far were approved. It
  // stops the rule from asking one person for more hours than they can give.
  let planned: WeekViewInput = {
    ...week,
    shifts: [...week.shifts, ...kept.map(asPlannedShift)],
  };
  const suggestions: StaffingSuggestion[] = [];
  for (const proposal of proposals) {
    if (kept.length + suggestions.length >= MAX_SUGGESTIONS) break;
    if (settled.has(proposal.key)) continue;

    const person = bestPerson(proposal.shift, planned);
    if (!person && hasOpenShiftFor(proposal.shift, week)) continue;
    const suggestion = describe(proposal, person, input);
    suggestions.push(suggestion);
    planned = {
      ...planned,
      shifts: [
        ...planned.shifts,
        asPlannedShift({ id: proposal.key, payload: suggestion.payload }),
      ],
    };
  }

  return {
    suggestions,
    filledIds: pending.filter((one) => !kept.includes(one)).map(({ id }) => id),
    hasGaps: proposals.length > 0,
    shortUntil: running?.end ?? null,
  };
}

/**
 * Whether the hours of a suggested shift are still short of people. A shift the
 * owner added since may have filled them, and nobody has run the rule again.
 */
export function isStillShort(
  { startsAt, endsAt }: Pick<AddShiftPayload, "startsAt" | "endsAt">,
  week: WeekViewInput,
): boolean {
  const from = new Date(startsAt);
  const to = new Date(endsAt);
  return coverageForWeek(week).some(({ hours }) =>
    hours.some((hour) => hour.short > 0 && hour.start < to && hour.end > from),
  );
}

// ---------------------------------------------------------------------------
// The shift
// ---------------------------------------------------------------------------

/**
 * One shift for a gap: from its start, for as long as the gap lasts, within 3
 * to 8 hours. Gaps are made of whole clock hours, so the shift is too.
 *
 * A gap that is too short for a shift gets its extra hour after it, or before
 * it when the store closes first.
 */
function propose(
  day: DayCoverage,
  gap: ShortfallRun,
  timeZone: string,
): Proposal {
  const hours = Math.min(Math.max(gap.hours, MIN_SHIFT_HOURS), MAX_SHIFT_HOURS);
  const length = hours * HOUR_MS;
  const opens = day.hours[0].start.getTime();
  const closes = day.hours[day.hours.length - 1].end.getTime();
  const latestStart = Math.max(opens, closes - length);
  const startsAt = new Date(Math.min(gap.start.getTime(), latestStart));
  const endsAt = new Date(startsAt.getTime() + length);
  const key = keyFor({ start: startsAt, end: endsAt }, timeZone);
  return {
    day,
    gap,
    key,
    shift: {
      id: key,
      employeeId: null,
      startsAt,
      endsAt,
      breakMinutes: defaultBreakMinutes(hours * 60),
    },
  };
}

/**
 * What a suggestion is about: the kind, the day and the times. The store is not
 * in it, because the database keeps each store's keys apart.
 */
function keyFor(
  { start, end }: { start: Date; end: Date },
  timeZone: string,
): string {
  const from = utcToZoned(start, timeZone);
  return `add_shift:${from.day}:${from.time}-${utcToZoned(end, timeZone).time}`;
}

const asPlannedShift = ({
  id,
  payload,
}: Pick<ExistingSuggestion, "id" | "payload">): PlannedShift => ({
  id,
  employeeId: payload.employeeId,
  startsAt: new Date(payload.startsAt),
  endsAt: new Date(payload.endsAt),
  breakMinutes: payload.breakMinutes,
  note: null,
  status: "draft",
  source: "jambo",
  publishedAt: null,
});

// ---------------------------------------------------------------------------
// The person
// ---------------------------------------------------------------------------

/**
 * Who could take the shift without a single error or warning, and does not work
 * that day yet.
 */
function peopleFor(shift: ScheduleShift, week: WeekViewInput): TeamMember[] {
  const { timeZone } = week.settings;
  const day = businessDayOf(shift.startsAt, timeZone);
  const working = new Set(
    shiftsOnDay(week.shifts, day, timeZone).map(({ employeeId }) => employeeId),
  );
  return week.employees.filter((person) => {
    if (!person.isActive || working.has(person.id)) return false;
    const { errors, warnings } = checkShiftInWeek(
      { ...shift, employeeId: person.id },
      week,
    );
    return errors.length === 0 && warnings.length === 0;
  });
}

/** The fewest hours that week, then the lower rate, then the name. */
function bestPerson(
  shift: ScheduleShift,
  week: WeekViewInput,
): TeamMember | null {
  const minutes = weeklyPaidMinutes(week.shifts, week.weekStart, week.settings);
  const hoursOf = ({ id }: TeamMember) => minutes[id] ?? 0;
  // Somebody whose pay is not known goes last, and two of them are equal.
  const rateOf = ({ id }: TeamMember) =>
    week.rates?.[id] ?? Number.MAX_SAFE_INTEGER;
  const [best] = peopleFor(shift, week).toSorted(
    (a, b) =>
      hoursOf(a) - hoursOf(b) ||
      rateOf(a) - rateOf(b) ||
      a.fullName.localeCompare(b.fullName, "en"),
  );
  return best ?? null;
}

/** Whether a pending suggestion is still the right thing to ask. */
function stillFits(
  { payload }: ExistingSuggestion,
  { shift }: Proposal,
  week: WeekViewInput,
): boolean {
  const able = peopleFor(shift, week);
  if (payload.employeeId === null) {
    return able.length === 0 && !hasOpenShiftFor(shift, week);
  }
  return able.some(({ id }) => id === payload.employeeId);
}

/** An open shift does not count as covered, but asking for it twice is no help. */
function hasOpenShiftFor(shift: ScheduleShift, week: WeekViewInput): boolean {
  return week.shifts.some(
    ({ employeeId, startsAt, endsAt }) =>
      employeeId === null &&
      startsAt <= shift.startsAt &&
      endsAt >= shift.endsAt,
  );
}

// ---------------------------------------------------------------------------
// The words
// ---------------------------------------------------------------------------

const plural = (count: number, one: string, many: string) =>
  `${count} ${count === 1 ? one : many}`;
const people = (count: number) => plural(count, "person", "people");
const hoursLong = (count: number) => plural(count, "hour", "hours");
const sales = (count: number) => plural(count, "sale", "sales");

function describe(
  proposal: Proposal,
  person: TeamMember | null,
  { week, now, currency, isDemo, isCalibrating }: SuggestShiftsInput,
): StaffingSuggestion {
  const { day, gap, shift, key } = proposal;
  const { timeZone } = week.settings;
  const name = person && firstName(person.fullName);
  const when = formatTimeRangeWords(shift.startsAt, shift.endsAt, timeZone);
  const date = formatDayMedium(day.day);

  const evidence = evidenceOf(proposal, week);
  const costCents = costOf(shift, person, week);
  const weekMinutes = weeklyPaidMinutes(
    week.shifts,
    week.weekStart,
    week.settings,
  );

  return {
    title: `Add ${name ?? "an open shift"} on ${formatWeekday(day.day)}, ${when}`,
    summary: name
      ? `Adds a draft shift for ${name} on ${date}, from ${when}.`
      : `Adds an open draft shift on ${date}, from ${when}, for somebody to take.`,
    metrics: {
      chip: chipOf(proposal, evidence.aboveNormalPct, timeZone),
      costCents,
      employeeName: person?.fullName ?? null,
      weekPaidMinutesAfter:
        person && (weekMinutes[person.id] ?? 0) + paidMinutes(shift),
      maxWeeklyHours: person?.maxWeeklyHours ?? null,
    },
    reasonsFor: reasonsFor(day, gap, evidence.aboveNormalPct, week),
    reasonsAgainst: reasonsAgainst(proposal, {
      person,
      cost: costCents === null ? null : formatMoney(costCents, currency),
      isDemo,
      evidence,
      week,
    }),
    evidence,
    payload: {
      employeeId: person?.id ?? null,
      startsAt: shift.startsAt.toISOString(),
      endsAt: shift.endsAt.toISOString(),
      breakMinutes: shift.breakMinutes,
    },
    impactCents: costCents ?? 0,
    // The rule of thumb is the same for every store, so it is never "high".
    confidence: isCalibrating ? "early" : "medium",
    forDate: businessDayOf(now, timeZone),
    expiresAt: shift.startsAt.toISOString(),
    dedupeKey: key,
    generatorVersion: GENERATOR_VERSION,
  };
}

function costOf(
  shift: ScheduleShift,
  person: TeamMember | null,
  { employees, rates }: WeekViewInput,
): number | null {
  if (!rates) return null;
  const rate = person
    ? rates[person.id]
    : averageHourlyRateCents(employees, rates);
  return rate == null ? null : shiftCostCents(paidMinutes(shift), rate);
}

function chipOf(
  { day, shift }: Proposal,
  aboveNormalPct: number | null,
  timeZone: string,
): RecommendationChip {
  const range = formatTimeRange(shift.startsAt, shift.endsAt, timeZone);
  const when = `${formatWeekdayShort(day.day)} ${range.replace(" – ", "–")}`;
  return (aboveNormalPct ?? 0) >= BUSY_DAY_PCT
    ? { text: `Peak traffic · ${when}`, tone: "lilac" }
    : { text: `Short of staff · ${when}`, tone: "warning" };
}

function evidenceOf(
  { day, gap }: Proposal,
  week: WeekViewInput,
): AddShiftEvidence {
  const baselines = new Map(
    week.forecastHours.map((hour) => [
      hour.hourStart.getTime(),
      hour.baselineTransactions,
    ]),
  );
  const hours = day.hours.map((hour) => ({
    time: hour.time,
    expectedTransactions: hour.expectedTransactions,
    baselineTransactions: baselines.get(hour.start.getTime()) ?? null,
    needed: hour.needed,
    scheduled: hour.scheduled,
  }));
  const opening = openingTimesOn(day.day, week.openingHours);
  // "10:00:00", as the database writes it, becomes "10:00".
  const clock = (time: string) => timeOfMinutes(minutesOfTime(time));
  return {
    day: day.day,
    opensAt: clock(opening?.opensAt ?? day.hours[0].time),
    closesAt: clock(
      opening?.closesAt ?? day.hours[day.hours.length - 1].endTime,
    ),
    hours,
    gap: { startTime: gap.startTime, endTime: gap.endTime },
    aboveNormalPct: aboveNormal(hours),
  };
}

function aboveNormal(hours: AddShiftEvidence["hours"]): number | null {
  let expected = 0;
  let normal = 0;
  for (const { expectedTransactions, baselineTransactions } of hours) {
    if (expectedTransactions === null || baselineTransactions === null) {
      continue;
    }
    expected += expectedTransactions;
    normal += baselineTransactions;
  }
  if (normal === 0) return null;
  return Math.round(((expected - normal) * 100) / normal);
}

function reasonsFor(
  { day, hours }: DayCoverage,
  gap: ShortfallRun,
  aboveNormalPct: number | null,
  { settings }: WeekViewInput,
): string[] {
  const weekday = formatWeekday(day);
  const inGap = hours.filter(
    (hour) => hour.start >= gap.start && hour.end <= gap.end,
  );
  const when = formatTimeRangeWords(gap.start, gap.end, settings.timeZone);
  const scheduled = inGap.map((hour) => hour.scheduled);
  const fewest = Math.min(...scheduled);
  const most = Math.max(...scheduled);
  const have =
    most === 0
      ? "nobody"
      : fewest === most
        ? people(most)
        : `${fewest} to ${people(most)}`;

  // Two things can make an hour short: more sales than the people can handle,
  // or fewer people than the owner always wants there. Say the one it is.
  const expected = inGap.flatMap((hour) => hour.expectedTransactions ?? []);
  const isAboutSales = inGap.some(
    (hour) =>
      staffNeeded(
        hour.expectedTransactions,
        { ...settings, minStaffOnFloor: 0 },
        true,
      ) > hour.scheduled,
  );
  const perHour = Math.round(
    expected.reduce((sum, count) => sum + count, 0) / (expected.length || 1),
  );
  return [
    ...(aboveNormalPct !== null && aboveNormalPct > 0
      ? [
          `${weekday}'s forecast is ${aboveNormalPct}% above a normal ${weekday}.`,
        ]
      : []),
    isAboutSales
      ? `From ${when} you have ${have} for about ${sales(perHour)} an hour. Jambo's rule of thumb is ${sales(settings.transactionsPerStaffHour)} per person per hour.`
      : `You want at least ${people(settings.minStaffOnFloor)} on the floor, and from ${when} you have ${have}.`,
  ];
}

function reasonsAgainst(
  proposal: Proposal,
  {
    person,
    cost,
    isDemo,
    evidence,
    week,
  }: {
    person: TeamMember | null;
    cost: string | null;
    isDemo: boolean;
    evidence: AddShiftEvidence;
    week: WeekViewInput;
  },
): string[] {
  const { gap, shift } = proposal;
  const reasons: string[] = [];

  if (!person) {
    reasons.push(
      "Nobody on your team can take it within their availability, hours and rest, so you'd have to find someone.",
    );
  }

  const adds =
    cost === null
      ? `Adds ${hoursLong(shiftMinutes(shift) / 60)} of labor, and Jambo has no pay rate to work out the cost.`
      : person
        ? `Adds ${cost} in labor.`
        : `Adds about ${cost} in labor, at your team's average pay.`;
  reasons.push(
    [adds, ...ifTrafficIsNormal(proposal, evidence, week)].join(" "),
  );

  if (gap.peakShort > 1) {
    reasons.push(
      `One person isn't enough: you're up to ${people(gap.peakShort)} short, and this adds 1.`,
    );
  }
  if (gap.end > shift.endsAt) {
    const rest = formatTimeRangeWords(
      shift.endsAt,
      gap.end,
      week.settings.timeZone,
    );
    reasons.push(`It doesn't cover the whole gap: ${rest} stays short.`);
  }
  if (gap.hours < MIN_SHIFT_HOURS) {
    reasons.push(
      `The gap is ${hoursLong(gap.hours)} long, and Jambo suggests shifts of at least ${MIN_SHIFT_HOURS}.`,
    );
  }

  const hasForecast = evidence.hours.some(
    ({ expectedTransactions }) => expectedTransactions !== null,
  );
  if (!hasForecast) {
    reasons.push(
      "Jambo has no forecast for this day, so it only goes by the fewest people you want on the floor.",
    );
  } else if (isDemo) {
    reasons.push("The forecast is from seeded demo data.");
  }
  return reasons;
}

/**
 * What happens if the extra customers do not come. Empty when the forecast does
 * not say what a normal day is like, or when the shift would be needed anyway.
 */
function ifTrafficIsNormal(
  { day, shift }: Proposal,
  evidence: AddShiftEvidence,
  { settings }: WeekViewInput,
): string[] {
  const spare: number[] = [];
  // The evidence has one entry for each open hour, in the same order.
  for (const [index, hour] of day.hours.entries()) {
    if (hour.start < shift.startsAt || hour.end > shift.endsAt) continue;
    const normal = evidence.hours[index].baselineTransactions;
    if (normal === null) return [];
    const count = hour.scheduled + 1 - staffNeeded(normal, settings, true);
    if (count > 0) spare.push(count);
  }
  if (spare.length === 0) return [];
  const extra = Math.max(...spare) === 1 ? "one more person" : "more people";
  return [
    `If traffic turns out normal, you'll have ${extra} than you need for ${hoursLong(spare.length)}.`,
  ];
}
