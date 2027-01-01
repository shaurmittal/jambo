import "server-only";
import { requireViewer } from "@/lib/auth/current-store";
import { canManageSchedule } from "@/lib/domain/roles";
import { todayInTimeZone } from "@/lib/time/calendar-day";
import { readWeekInput } from "../schedule/read-week";
import { isShiftSuggestion } from "./map-rows";
import { readPending, weekOfSuggestion } from "./read-pending";
import type { PendingRecommendations } from "./types";

const NOTHING: PendingRecommendations = { recommendations: [], weeks: {} };

/**
 * The suggestions waiting for a decision, in the order of the cards, with the
 * schedule week of each staffing one.
 *
 * Only for owners and managers. Anyone else gets an empty answer and the
 * database is not asked. It finds out who is asking by itself and reads
 * cookies, so call it only inside `<Suspense>`.
 */
export async function getPendingRecommendations(): Promise<PendingRecommendations> {
  const { supabase, membership } = await requireViewer();
  if (!membership || !canManageSchedule(membership.role)) return NOTHING;

  const { role, store } = membership;
  const recommendations = await readPending({ supabase, store });
  const weekStarts = new Set(
    recommendations
      .filter(isShiftSuggestion)
      .map((suggestion) => weekOfSuggestion(suggestion, store)),
  );
  const today = todayInTimeZone(store.timeZone);
  const weeks = await Promise.all(
    [...weekStarts].map(
      async (weekStart) =>
        [
          weekStart,
          await readWeekInput({ supabase, role, store }, weekStart, today),
        ] as const,
    ),
  );
  return { recommendations, weeks: Object.fromEntries(weeks) };
}
