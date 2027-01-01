import "server-only";
import { requireViewer } from "@/lib/auth/current-store";
import { allWordings, openingWordings } from "@/lib/domain/ask/wordings";
import { canManageSchedule } from "@/lib/domain/roles";
import { todayInTimeZone } from "@/lib/time/calendar-day";
import { readStyleNames } from "./read-stock";
import { ask, readExampleStyle } from "./reply";
import type { AskResult } from "./types";

export type AskData = {
  /** The four buttons under the empty box. */
  opening: string[];
  /** Everything that can be asked. */
  all: string[];
  /** The question in the address, already answered. */
  first: { question: string; result: AskResult } | null;
};

export type AskPageResult =
  | ({ kind: "ask" } & AskData)
  /** Staff. Nothing was read. */
  | { kind: "not_allowed" }
  /** Signed in, but in no store. `StoreGate` already explains that. */
  | { kind: "no_store" };

/**
 * What the page starts with. `q` is the question in the address, exactly as
 * Next gives it, so that another page can link to an answer.
 *
 * It finds out who is asking by itself and reads cookies, so call it only
 * inside `<Suspense>`.
 */
export async function getAsk(
  q: string | string[] | undefined,
): Promise<AskPageResult> {
  const { supabase, membership } = await requireViewer();
  if (!membership) return { kind: "no_store" };
  const { role, store } = membership;
  if (!canManageSchedule(role)) return { kind: "not_allowed" };

  const now = new Date();
  const today = todayInTimeZone(store.timeZone, now);
  const reader = { supabase, role, store, now, today };
  const question = typeof q === "string" ? q.trim() : "";
  const [style, result] = await Promise.all([
    readStyleNames(reader).then((styles) => readExampleStyle(reader, styles)),
    question ? ask(question, reader) : null,
  ]);
  return {
    kind: "ask",
    opening: openingWordings(today, style),
    all: allWordings(style),
    first: result && { question, result },
  };
}
