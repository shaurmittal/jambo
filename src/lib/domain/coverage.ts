/**
 * Are enough people scheduled for how busy each hour is expected to be?
 *
 * For every hour the store is open, compare the people needed with the people
 * scheduled. Hours in a row that are short form a run, and a run of two hours
 * or more is a gap, which is what Jambo suggests a shift for.
 */
import { weekDays, weekdayOf } from "../time/calendar-day.ts";
import { hoursOfDay, utcToZoned, zonedTimeToUtc } from "../time/zoned.ts";
import type {
  ForecastHour,
  OpeningHours,
  ScheduleShift,
  StoreScheduleSettings,
  TimeRange,
} from "./schedule-types.ts";

/** The store settings that decide how many people an hour needs. */
type StaffingRule = Pick<
  StoreScheduleSettings,
  "minStaffOnFloor" | "transactionsPerStaffHour"
>;

/** One hour the store is open: people needed against people scheduled. */
export type CoverageHour = {
  start: Date;
  end: Date;
  /** What the store's clock shows at the start and the end, as "HH:MM". */
  time: string;
  endTime: string;
  /** `null` means there is no forecast for this hour. */
  expectedTransactions: number | null;
  needed: number;
  scheduled: number;
  /** How many people are missing. 0 when the hour is covered. */
  short: number;
};

/** Back-to-back hours that are all short of people. */
export type ShortfallRun = {
  start: Date;
  end: Date;
  startTime: string;
  endTime: string;
  /** How many hours the run lasts. */
  hours: number;
  /** The missing people added up over the hours. */
  missingStaffHours: number;
  /** The most people missing in any one hour. */
  peakShort: number;
};

export type DayCoverage = {
  day: string;
  hours: CoverageHour[];
  /** Every shortfall, one-hour ones included. The coverage chip shows these. */
  runs: ShortfallRun[];
  /** Only the runs long enough to suggest a shift for. */
  gaps: ShortfallRun[];
};

type CoverageInput = {
  settings: StaffingRule & Pick<StoreScheduleSettings, "timeZone">;
  openingHours: readonly OpeningHours[];
  forecastHours: readonly ForecastHour[];
  /**
   * Shifts of other days may be in the list too. They only count for the hours
   * they cover.
   */
  shifts: readonly ScheduleShift[];
};

/**
 * How many people an hour needs. Without a forecast (`null`) it is the fewest
 * the store wants on the floor.
 */
export function staffNeeded(
  expectedTransactions: number | null,
  settings: StaffingRule,
  isOpen: boolean,
): number {
  if (!isOpen) return 0;
  const people =
    (expectedTransactions ?? 0) / settings.transactionsPerStaffHour;
  // Computers store fractions slightly off, so an exact 3 can come out as
  // 3.0000000000000004 and round up to 4. Six decimals removes that.
  const forForecast = Math.ceil(Number(people.toFixed(6)));
  return Math.max(settings.minStaffOnFloor, forForecast);
}

/**
 * How many people are scheduled for the whole of an hour. Open shifts have
 * nobody in them yet, so they do not count. Breaks are ignored.
 */
export function staffScheduled(
  shifts: readonly ScheduleShift[],
  hour: TimeRange,
): number {
  return shifts.filter(
    ({ employeeId, startsAt, endsAt }) =>
      employeeId !== null && startsAt <= hour.start && endsAt >= hour.end,
  ).length;
}

/**
 * The opening and closing time of a day. `null` means the store is closed: it
 * is marked closed, or it has no hours for that weekday.
 */
export function openingTimesOn(
  day: string,
  openingHours: readonly OpeningHours[],
): { opensAt: string; closesAt: string } | null {
  const weekday = weekdayOf(day);
  const hours = openingHours.find((row) => row.weekday === weekday);
  if (!hours || hours.isClosed) return null;
  const { opensAt, closesAt } = hours;
  return opensAt && closesAt ? { opensAt, closesAt } : null;
}

/** The coverage of every hour the store is open that day, in order. */
export function coverageForDay({
  day,
  settings,
  openingHours,
  forecastHours,
  shifts,
}: CoverageInput & { day: string }): CoverageHour[] {
  const opening = openingTimesOn(day, openingHours);
  if (!opening) return [];
  const { opensAt, closesAt } = opening;
  const { timeZone } = settings;
  const opens = zonedTimeToUtc(day, opensAt, timeZone);
  const closes = zonedTimeToUtc(day, closesAt, timeZone);
  const expectedByStart = new Map(
    forecastHours.map((hour) => [
      hour.hourStart.getTime(),
      hour.expectedTransactions,
    ]),
  );

  return hoursOfDay(day, opensAt, closesAt, timeZone).map(
    ({ start, end, time }) => {
      const expectedTransactions = expectedByStart.get(start.getTime()) ?? null;
      const needed = staffNeeded(expectedTransactions, settings, true);
      // A store that opens at 9:30 needs nobody from 9:00 to 9:30, so only the
      // open part of the hour has to be covered.
      const scheduled = staffScheduled(shifts, {
        start: start < opens ? opens : start,
        end: end > closes ? closes : end,
      });
      return {
        start,
        end,
        time,
        endTime: utcToZoned(end, timeZone).time,
        expectedTransactions,
        needed,
        scheduled,
        short: Math.max(0, needed - scheduled),
      };
    },
  );
}

/** Groups the short hours that follow each other. Give the hours in order. */
export function shortfallRuns(hours: readonly CoverageHour[]): ShortfallRun[] {
  const runs: ShortfallRun[] = [];
  for (const { start, end, time, endTime, short } of hours) {
    if (short === 0) continue;
    const last = runs.at(-1);
    if (last && last.end.getTime() === start.getTime()) {
      last.end = end;
      last.endTime = endTime;
      last.hours += 1;
      last.missingStaffHours += short;
      last.peakShort = Math.max(last.peakShort, short);
    } else {
      runs.push({
        start,
        end,
        startTime: time,
        endTime,
        hours: 1,
        missingStaffHours: short,
        peakShort: short,
      });
    }
  }
  return runs;
}

/** The runs worth a suggestion: one short hour is not enough for a shift. */
export function findGaps(hours: readonly CoverageHour[]): ShortfallRun[] {
  return shortfallRuns(hours).filter((run) => run.hours >= 2);
}

/** The coverage of the seven days from `weekStart`. */
export function coverageForWeek({
  weekStart,
  ...input
}: CoverageInput & { weekStart: string }): DayCoverage[] {
  return weekDays(weekStart).map((day) => {
    const hours = coverageForDay({ ...input, day });
    return { day, hours, runs: shortfallRuns(hours), gaps: findGaps(hours) };
  });
}
