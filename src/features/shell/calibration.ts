import type { Calibration } from "./types";

/** Calibration ends once the last day has passed. Day 7 of 7 still counts. */
export function isCalibrating({ day, totalDays }: Calibration): boolean {
  return day <= totalDays;
}

/** How full the progress bar is, from 0 to 100. */
export function calibrationPercent({ day, totalDays }: Calibration): number {
  return Math.min(Math.max((day / totalDays) * 100, 0), 100);
}
