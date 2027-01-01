"use server";

import { getViewer } from "@/lib/auth/current-store";
import { canManageSchedule } from "@/lib/domain/roles";
import { todayInTimeZone } from "@/lib/time/calendar-day";
import { ask } from "./reply";
import type { AskInput, AskResult } from "./types";

/**
 * Answers one question. It changes nothing, so unlike the other actions it does
 * not have the page read its data again.
 */
export async function askJambo(input: AskInput): Promise<AskResult> {
  const viewer = await getViewer();
  if (!viewer) {
    return { ok: false, error: "You're signed out. Sign in again to go on." };
  }
  const { supabase, membership } = viewer;
  if (!membership || !canManageSchedule(membership.role)) {
    return {
      ok: false,
      error: "Only an owner or a manager can ask about the store.",
    };
  }
  const { role, store } = membership;
  const now = new Date();
  const today = todayInTimeZone(store.timeZone, now);
  // What arrives here can be anything, whatever its type says.
  return ask(input?.text, { supabase, role, store, now, today });
}
