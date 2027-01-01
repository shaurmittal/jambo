import "server-only";
import type { CurrentStore, Viewer } from "@/lib/auth/current-store";
import { shiftWeekStart } from "@/lib/domain/shifts";
import { todayInTimeZone } from "@/lib/time/calendar-day";
import {
  isShiftSuggestion,
  mapPendingRows,
  PENDING_COLUMNS,
  type PendingShiftSuggestion,
} from "./map-rows";
import type { PendingRecommendation } from "./types";

type Reader = { supabase: Viewer["supabase"]; store: CurrentStore };

/**
 * What is waiting for a decision and has not run out, most money first. Call it
 * only for an owner or a manager: it holds costs, and so pay.
 */
export async function readPending({
  supabase,
  store,
}: Reader): Promise<PendingRecommendation[]> {
  const { data } = await supabase
    .from("recommendations")
    .select(PENDING_COLUMNS)
    // `store_id` repeats what Row Level Security enforces. It also keeps two
    // stores apart for somebody who belongs to both.
    .eq("store_id", store.id)
    .eq("status", "pending")
    .or(`expires_at.is.null,expires_at.gt.${new Date().toISOString()}`)
    .order("impact_cents", { ascending: false })
    // The ids settle a tie, so two cards never swap places between visits.
    .order("id")
    .throwOnError();
  return mapPendingRows(data, todayInTimeZone(store.timeZone));
}

/** The first day of the schedule week a suggested shift belongs to. */
export function weekOfSuggestion(
  { payload }: PendingShiftSuggestion,
  store: CurrentStore,
): string {
  return shiftWeekStart({ startsAt: new Date(payload.startsAt) }, store);
}

/** The staffing suggestions for one week, for the strip on the Schedule page. */
export async function readShiftSuggestions(
  reader: Reader,
  weekStart: string,
): Promise<PendingShiftSuggestion[]> {
  const pending = await readPending(reader);
  return pending
    .filter(isShiftSuggestion)
    .filter((one) => weekOfSuggestion(one, reader.store) === weekStart);
}
