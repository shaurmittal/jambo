"use server";

import {
  COPY_NEEDS_EMPTY_WEEK,
  planWeekCopy,
  withoutBlockedShifts,
} from "@/lib/domain/copy-week";
import { postBlockMessage, whyNotPost } from "@/lib/domain/post-week";
import { shiftsInWeek } from "@/lib/domain/shifts";
import { nextWeek, previousWeek } from "@/lib/domain/week-param";
import { addDays } from "@/lib/time/calendar-day";
import { mapPosting } from "../map-rows";
import {
  UNKNOWN_WEEK,
  weekSchema,
  type CopyWeekResult,
  type PostWeekResult,
  type WeekInput,
} from "../week-schema";
import { asScheduler, refuse } from "./as-scheduler";
import { loadTeamCheckRows } from "./check-rows";

/** Postgres's code for "an exclusion rule says no": here, a double booking. */
const EXCLUSION_VIOLATION = "23P01";
/** `post_schedule_week` raises these two. */
const NOT_ALLOWED = "42501";
const NOT_A_WEEK_START = "22023";

/** Fills an empty week with drafts of the shifts of the week before. */
export async function copyLastWeek(input: WeekInput): Promise<CopyWeekResult> {
  return asScheduler(
    "the schedule",
    ({ weekStartsOn }) => weekSchema(weekStartsOn),
    input,
    async ({ supabase, store }, { weekStart }) => {
      const sourceWeekStart = previousWeek(weekStart);
      // The day after is there for a copied night shift that runs into it. The
      // night before is the last one of the week being copied.
      const rows = await loadTeamCheckRows(
        supabase,
        store,
        sourceWeekStart,
        nextWeek(weekStart),
      );
      const { shifts, employees, timeOff, settings } = rows;
      if (shiftsInWeek(shifts, weekStart, store).length > 0) {
        return refuse(COPY_NEEDS_EMPTY_WEEK);
      }
      if (shiftsInWeek(shifts, sourceWeekStart, store).length === 0) {
        return refuse("The week before this one has no shifts to copy.");
      }

      const plan = planWeekCopy({
        sourceShifts: shifts,
        sourceWeekStart,
        targetWeekStart: weekStart,
        employees,
        timeOff,
        settings,
      });
      const { shifts: copies, skipped } = withoutBlockedShifts(plan, rows);
      if (copies.length > 0) {
        // One statement: either every shift is saved or none is.
        const { error } = await supabase.from("shifts").insert(
          copies.map((shift) => ({
            store_id: store.id,
            employee_id: shift.employeeId,
            starts_at: shift.startsAt.toISOString(),
            ends_at: shift.endsAt.toISOString(),
            break_minutes: shift.breakMinutes,
            status: "draft" as const,
            source: "copied" as const,
          })),
        );
        if (error?.code === EXCLUSION_VIOLATION) {
          return refuse(
            "Nothing was copied. Somebody just added a shift that one of these would overlap. Look at the week, then try again.",
          );
        }
        if (error) throw error;
      }
      return { ok: true, copied: copies.length, skipped };
    },
  );
}

/**
 * Marks the week as final. It does not tell the team anything: Jambo cannot
 * send messages yet, and the dialog says so.
 */
export async function postWeek(input: WeekInput): Promise<PostWeekResult> {
  return asScheduler(
    "the schedule",
    ({ weekStartsOn }) => weekSchema(weekStartsOn),
    input,
    async ({ supabase, store }, { weekStart }) => {
      const [rows, posting] = await Promise.all([
        // The same extra day on each side as the page.
        loadTeamCheckRows(
          supabase,
          store,
          addDays(weekStart, -1),
          nextWeek(weekStart),
        ),
        supabase
          .from("schedule_weeks")
          .select("published_at, removed_since_published")
          .eq("store_id", store.id)
          .eq("week_start_date", weekStart)
          .maybeSingle()
          .throwOnError(),
      ]);
      const block = whyNotPost({
        ...rows,
        weekStart,
        posting: mapPosting(posting.data),
      });
      if (block) return refuse(postBlockMessage(block));

      const { error } = await supabase.rpc("post_schedule_week", {
        target_store: store.id,
        week_start: weekStart,
      });
      if (error?.code === NOT_ALLOWED) {
        return refuse(
          "You can't post this week. Ask the store's owner to check your access.",
        );
      }
      if (error?.code === NOT_A_WEEK_START) return refuse(UNKNOWN_WEEK);
      if (error) throw error;
      return { ok: true };
    },
  );
}
