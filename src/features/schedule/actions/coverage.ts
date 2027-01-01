"use server";

import { parsePayload } from "@/lib/domain/recommendation-payloads";
import { suggestShifts } from "@/lib/domain/suggest-shifts";
import { todayInTimeZone } from "@/lib/time/calendar-day";
import { formatTime } from "@/lib/time/format";
import { weekBounds } from "@/lib/time/zoned";
import { calibrationFor, isCalibrating } from "../../shell/calibration";
import { readWeekInput } from "../read-week";
import {
  weekSchema,
  type CheckCoverageResult,
  type WeekInput,
} from "../week-schema";
import { asScheduler, type Scheduler } from "./as-scheduler";

/**
 * Runs the staffing rule on one week and saves what it found. It adds no shift:
 * a suggestion waits for the owner. Pressing it twice adds nothing new.
 */
export async function checkCoverage(
  input: WeekInput,
): Promise<CheckCoverageResult> {
  return asScheduler(
    "the schedule",
    ({ weekStartsOn }) => weekSchema(weekStartsOn),
    input,
    async (scheduler, { weekStart }) => {
      const { supabase, store } = scheduler;
      const now = new Date();
      const [week, existing] = await Promise.all([
        readWeekInput(
          scheduler,
          weekStart,
          todayInTimeZone(store.timeZone, now),
        ),
        readExisting(scheduler, weekStart),
      ]);

      const calibration = calibrationFor({
        startedOn: store.calibrationStartedOn,
        timeZone: store.timeZone,
        now,
      });
      const { suggestions, filledIds, hasGaps, shortUntil } = suggestShifts({
        week,
        now,
        currency: store.currency,
        isDemo: store.isDemo,
        // A store that has not begun is one Jambo knows even less about.
        isCalibrating: !calibration || isCalibrating(calibration),
        existing,
      });

      const { data: added } = await supabase
        .rpc("save_staffing_suggestions", {
          target_store: store.id,
          new_suggestions: suggestions,
          filled_suggestions: filledIds,
        })
        .throwOnError();

      const stillWaiting =
        existing.filter(({ isPending }) => isPending).length - filledIds.length;
      return {
        ok: true,
        // What was really added. Somebody else may have pressed it just before.
        added: added.length,
        waiting: stillWaiting + added.length,
        hasGaps,
        hasForecast: week.forecastHours.length > 0,
        shortUntil: shortUntil && formatTime(shortUntil, store.timeZone),
      };
    },
  );
}

/**
 * The week's staffing suggestions so far. A suggestion runs out when its shift
 * starts, so `expires_at` says which week it is for.
 */
async function readExisting({ supabase, store }: Scheduler, weekStart: string) {
  const { start, end } = weekBounds(weekStart, store.timeZone);
  const { data } = await supabase
    .from("recommendations")
    .select("id, status, payload")
    .eq("store_id", store.id)
    .eq("kind", "add_shift")
    .neq("status", "expired")
    .gte("expires_at", start.toISOString())
    .lt("expires_at", end.toISOString())
    .throwOnError();
  return data.flatMap(({ id, status, payload }) => {
    const parsed = parsePayload("add_shift", payload);
    return parsed.success
      ? [{ id, isPending: status === "pending", payload: parsed.data }]
      : [];
  });
}
