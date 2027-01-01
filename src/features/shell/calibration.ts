// By its own path, because the demo seed loads this file with plain Node, which
// cannot follow "@/".
import { daysBetween, todayInTimeZone } from "../../lib/time/calendar-day.ts";
import type { Calibration } from "./types";

/** How long Jambo watches a new store before its advice counts as settled. */
const CALIBRATION_DAYS = 7;

type CalibrationStart = {
  /** The calendar day calibration began, such as "2026-12-18", if it has. */
  startedOn: string | null;
  /** The store's own time zone. Its days are the ones that count. */
  timeZone: string;
  now?: Date;
};

/**
 * Which day of calibration a store is on. The start date is day 1. `null`
 * means it has not started. The count carries on after the last day, and
 * `isCalibrating` says when to stop showing it.
 */
export function calibrationFor({
  startedOn,
  timeZone,
  now,
}: CalibrationStart): Calibration | null {
  if (!startedOn) return null;

  const day = daysBetween(startedOn, todayInTimeZone(timeZone, now)) + 1;
  return day >= 1 ? { day, totalDays: CALIBRATION_DAYS } : null;
}

/** Calibration ends once the last day has passed. Day 7 of 7 still counts. */
export function isCalibrating({ day, totalDays }: Calibration): boolean {
  return day <= totalDays;
}

/** How full the progress bar is, from 0 to 100. */
export function calibrationPercent({ day, totalDays }: Calibration): number {
  return Math.min(Math.max((day / totalDays) * 100, 0), 100);
}
