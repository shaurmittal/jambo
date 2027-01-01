import "server-only";
import { requireViewer } from "@/lib/auth/current-store";
import { canManageSchedule } from "@/lib/domain/roles";
import type { WeekViewInput } from "@/lib/domain/schedule-view";
import type { SavedTimeOff } from "@/lib/domain/time-off";
import { resolveWeekParam } from "@/lib/domain/week-param";
import { todayInTimeZone } from "@/lib/time/calendar-day";
import { readShiftSuggestions } from "../recommendations/read-pending";
import type { PendingShiftSuggestion } from "../recommendations/map-rows";
import { mapTeamTimeOff } from "./map-rows";
import { readWeekInput } from "./read-week";

export type ScheduleWeek = {
  /** For example "USD". */
  currency: string;
  /** May this person change the schedule and see pay? */
  canManage: boolean;
  /** Everything `buildWeekView` needs to work out the page. */
  input: WeekViewInput;
  /**
   * Everybody's current and upcoming time off, whatever week is shown, for the
   * team sheet. `null` for staff: they have no team sheet, and it holds the
   * reasons.
   */
  teamTimeOff: SavedTimeOff[] | null;
  /**
   * What Jambo suggests for this week and nobody has decided yet. `null` for
   * staff: a suggestion says what a shift costs, which gives pay away.
   */
  suggestions: PendingShiftSuggestion[] | null;
};

export type ScheduleWeekResult =
  | ({ kind: "week" } & ScheduleWeek)
  /** Go to this week's address. `null` is the page without `?week=`. */
  | { kind: "redirect"; weekStart: string | null }
  /** Signed in, but in no store. `StoreGate` already explains that. */
  | { kind: "no_store" };

/**
 * Everything the Schedule page needs for one week. `weekParam` is the `week`
 * in the address, exactly as Next gives it.
 *
 * It finds out who is asking by itself and reads as that person, so Row Level
 * Security applies to every row. It reads cookies, so call it only inside
 * `<Suspense>`.
 */
export async function getScheduleWeek(
  weekParam: string | string[] | undefined,
): Promise<ScheduleWeekResult> {
  const { supabase, membership } = await requireViewer();
  if (!membership) return { kind: "no_store" };

  const { role, store } = membership;
  const today = todayInTimeZone(store.timeZone);
  const week = resolveWeekParam(weekParam, today, store.weekStartsOn);
  if (week.kind === "redirect") return week;

  const { weekStart } = week;
  const canManage = canManageSchedule(role);

  const [input, teamTimeOff, suggestions] = await Promise.all([
    readWeekInput({ supabase, role, store }, weekStart, today),
    // For the team sheet, with the reasons. Like pay, it is not even asked for
    // when staff are looking.
    canManage
      ? supabase
          .from("time_off")
          .select("id, employee_id, starts_on, ends_on, reason")
          .eq("store_id", store.id)
          .gte("ends_on", today)
          .order("starts_on")
          .throwOnError()
      : null,
    canManage ? readShiftSuggestions({ supabase, store }, weekStart) : null,
  ]);

  return {
    kind: "week",
    currency: store.currency,
    canManage,
    teamTimeOff: teamTimeOff && mapTeamTimeOff(teamTimeOff.data),
    suggestions,
    input,
  };
}
