import { calibrationPercent, isCalibrating } from "./calibration";
import type { Calibration } from "./types";

/** Shown for a store's first days, while Jambo is still learning about it. */
export function CalibrationCard({ calibration }: { calibration: Calibration }) {
  if (!isCalibrating(calibration)) return null;

  const { day, totalDays } = calibration;

  return (
    <section
      aria-label="Calibration"
      className="rounded-panel border border-border bg-surface p-4 shadow-card"
    >
      <p className="text-small font-medium text-ink">
        Calibration, day {day} of {totalDays}
      </p>
      <p className="mt-1 text-chip font-normal text-ink-muted">
        Jambo is still learning your sizes and seasons.
      </p>
      <div
        role="progressbar"
        aria-label="Calibration progress"
        aria-valuemin={0}
        aria-valuemax={totalDays}
        aria-valuenow={day}
        aria-valuetext={`Day ${day} of ${totalDays}`}
        className="mt-3 h-1.5 overflow-hidden rounded-full bg-border"
      >
        <div
          className="h-full rounded-full bg-brand"
          style={{ width: `${calibrationPercent(calibration)}%` }}
        />
      </div>
    </section>
  );
}
