/**
 * The rows of "Coming up" on the Today page. First what Jambo works out from
 * the store's own data, then the items somebody wrote down, five at most.
 */
import { addDays, daysBetween, startOfWeek } from "../time/calendar-day.ts";
import { formatMonthDay, formatWeekday } from "../time/format.ts";
import { businessDayOf } from "../time/zoned.ts";
import type { ForecastHour } from "./schedule-types.ts";

const MAX_ROWS = 5;
const DAYS_AHEAD = 7;
/** How far above a normal day is worth a line. */
const BUSY_FROM_PCT = 20;

export type ComingUpRow = {
  id: string;
  /** The bold start of the line: "Saturday". */
  lead: string;
  /** The rest of it. Can be empty. */
  text: string;
  /** The week of the schedule to go to, for the row about next week. */
  scheduleWeek: string | null;
};

export type AgendaItem = {
  id: string;
  title: string;
  detail: string | null;
  dueOn: string;
};

export type ComingUpInput = {
  /** The calendar day it is now in the store. */
  today: string;
  timeZone: string;
  weekStartsOn: number;
  /** At least the seven days after today. More does no harm. */
  forecastHours: readonly ForecastHour[];
  /** The reorders that wait for a decision. */
  pendingReorders: readonly {
    id: string;
    supplier: string;
    arrivesOn: string;
  }[];
  /** `null` when it could not be found out. Then nothing is claimed. */
  isNextWeekPosted: boolean | null;
  agenda: readonly AgendaItem[];
};

/** The first day of the store's week after the one holding `today`. */
export function nextWeekStart(today: string, weekStartsOn: number): string {
  return addDays(startOfWeek(today, weekStartsOn), 7);
}

/** The days "Coming up" looks at: tomorrow up to a week from today. */
export function comingUpDays(today: string): { from: string; to: string } {
  return { from: addDays(today, 1), to: addDays(today, DAYS_AHEAD) };
}

export function comingUp(input: ComingUpInput): ComingUpRow[] {
  const { today, weekStartsOn, pendingReorders, isNextWeekPosted, agenda } =
    input;
  const rows: ComingUpRow[] = [
    ...busyDays(input).map(({ day, abovePct }) => ({
      id: `busy ${day}`,
      // Seven days on is the weekday it is today, so "Saturday" alone could be
      // read as today.
      lead: `${daysBetween(today, day) === 7 ? "Next " : ""}${formatWeekday(day)}`,
      text: `forecast traffic is ${abovePct}% above normal.`,
      scheduleWeek: null,
    })),
    ...pendingReorders
      .toSorted((a, b) => (a.arrivesOn < b.arrivesOn ? -1 : 1))
      .map(({ id, supplier, arrivesOn }) => ({
        id: `reorder ${id}`,
        lead: formatMonthDay(arrivesOn),
        text: `the ${supplier} delivery arrives, if you approve today.`,
        scheduleWeek: null,
      })),
    ...(isNextWeekPosted === false
      ? [
          {
            id: "next week",
            lead: "Next week's schedule",
            text: "isn't posted yet.",
            scheduleWeek: nextWeekStart(today, weekStartsOn),
          },
        ]
      : []),
    ...agenda
      .filter(({ dueOn }) => dueOn >= today)
      .toSorted((a, b) => (a.dueOn < b.dueOn ? -1 : 1))
      .map(({ id, title, detail }) => ({
        id: `agenda ${id}`,
        lead: title,
        text: detail ?? "",
        scheduleWeek: null,
      })),
  ];
  return rows.slice(0, MAX_ROWS);
}

/**
 * The days ahead that are clearly busier than usual, in order, with how much
 * busier in whole percent.
 */
function busyDays({
  today,
  timeZone,
  forecastHours,
}: ComingUpInput): { day: string; abovePct: number }[] {
  const { from, to } = comingUpDays(today);
  const totals = new Map<string, { expected: number; baseline: number }>();
  for (const hour of forecastHours) {
    const day = businessDayOf(hour.hourStart, timeZone);
    if (day < from || day > to) continue;
    const total = totals.get(day) ?? { expected: 0, baseline: 0 };
    total.expected += hour.expectedTransactions;
    total.baseline += hour.baselineTransactions;
    totals.set(day, total);
  }
  return [...totals]
    .filter(([, { baseline }]) => baseline > 0)
    .map(([day, { expected, baseline }]) => ({
      day,
      abovePct: Math.round(((expected - baseline) * 100) / baseline),
    }))
    .filter(({ abovePct }) => abovePct >= BUSY_FROM_PCT)
    .toSorted((a, b) => (a.day < b.day ? -1 : 1));
}
