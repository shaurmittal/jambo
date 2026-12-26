/**
 * The plain shapes the schedule rules work on.
 *
 * The functions in this folder never see a database row. A page's query turns
 * rows into these shapes first, which keeps the rules easy to test.
 *
 * Three kinds of time appear here, and they must not be mixed up:
 * - An instant is a `Date`: one moment, the same everywhere in the world.
 * - A calendar day is text such as "2026-12-26", in the store's time zone.
 * - A time of day is text such as "10:00" or "10:00:00" (24-hour), in the
 *   store's time zone. "24:00" means midnight at the end of the day.
 *
 * Weekdays are numbers: 0 is Sunday, 6 is Saturday.
 */

import type {
  EmployeeColor,
  ShiftSource,
  ShiftStatus,
} from "./schedule-enums.ts";

/** The store settings the schedule rules need (from the `stores` table). */
export type StoreScheduleSettings = {
  /** An IANA name such as "America/New_York". */
  timeZone: string;
  weekStartsOn: number;
  minStaffOnFloor: number;
  /** How many sales one person can handle in an hour. */
  transactionsPerStaffHour: number;
  overtimeWeeklyHours: number;
  /** The shortest allowed gap between two shifts of the same person. */
  minRestHours: number;
};

/** One weekday's opening hours (from `store_hours`). */
export type OpeningHours = {
  weekday: number;
  opensAt: string | null;
  closesAt: string | null;
  isClosed: boolean;
};

/** One shift (from `shifts`). No employee means it is an open shift. */
export type ScheduleShift = {
  id: string;
  employeeId: string | null;
  startsAt: Date;
  endsAt: Date;
  breakMinutes: number;
};

/** What the rules need to know about a person (from `employees`). */
export type ScheduleEmployee = {
  id: string;
  isActive: boolean;
  maxWeeklyHours: number;
};

/**
 * Hourly pay in cents, by employee id (from `employee_pay`). Only owners and
 * managers can read pay, so for anyone else this is empty and no cost can be
 * worked out.
 */
export type HourlyRates = Readonly<Record<string, number>>;

/** A stretch of one weekday when a person can work. No window: unavailable. */
export type AvailabilityWindow = {
  employeeId: string;
  weekday: number;
  from: string;
  to: string;
};

/** Whole days off, first and last day included. */
export type TimeOffRange = {
  employeeId: string;
  startsOn: string;
  endsOn: string;
};

/** The forecast for one hour (from `demand_forecast_hourly`). */
export type ForecastHour = {
  hourStart: Date;
  expectedTransactions: number;
  expectedSalesCents: number;
  baselineTransactions: number;
};

/**
 * A stretch of time between two instants. The start is part of it and the end
 * is not, so 9:00 to 14:00 and 14:00 to 18:00 touch but do not overlap.
 */
export type TimeRange = { start: Date; end: Date };

/**
 * A shift as the Schedule page shows it: what the rules need, plus the note
 * and where the shift stands with the team.
 *
 * `publishedAt` is when the shift was last posted, or `null` if it never was.
 * A draft with a `publishedAt` was posted and then edited.
 */
export type PlannedShift = ScheduleShift & {
  note: string | null;
  status: ShiftStatus;
  source: ShiftSource;
  publishedAt: Date | null;
};

/** A person as the Schedule page shows them. Pay is never part of this. */
export type TeamMember = ScheduleEmployee & {
  fullName: string;
  /** The job, for example "Sales associate". */
  roleTitle: string;
  color: EmployeeColor;
};

/**
 * The record of a week having been posted to the team (from
 * `schedule_weeks`). A week that was never posted has none.
 */
export type WeekPosting = {
  publishedAt: Date;
  /** Posted shifts deleted since the week was last posted. */
  removedSincePublished: number;
};
