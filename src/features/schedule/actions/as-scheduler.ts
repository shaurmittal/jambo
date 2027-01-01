import { refresh } from "next/cache";
import type { z } from "zod";
import {
  getViewer,
  type CurrentStore,
  type Viewer,
} from "@/lib/auth/current-store";
import { canManageSchedule, type StoreRole } from "@/lib/domain/roles";

/** Somebody who may change the schedule, and the store they are doing it in. */
export type Scheduler = {
  supabase: Viewer["supabase"];
  user: Viewer["user"];
  role: StoreRole;
  store: CurrentStore;
};

export type Refusal = { ok: false; error: string };

/** What an action changes, as the refusal and the log say it. */
type Subject =
  | "the schedule"
  | "the team"
  | "Jambo's suggestions"
  | "what customers asked for";

/**
 * What every action on this page, every decision on a suggestion and logging a
 * request have in common: find out who is asking, stop anyone but owners and
 * managers, check the input, do the work, and have the page read its data again.
 *
 * The page is refreshed after a refusal too. "Sam already has a shift then"
 * usually means the page was out of date, and now it shows that shift. It is
 * not refreshed when something broke, because then the page might not load, and
 * the owner would lose what they typed.
 *
 * `schema` can be a function, for rules that depend on the store, such as what
 * day it is there.
 */
export async function asScheduler<
  Schema extends z.ZodType,
  Result extends { ok: true } | Refusal,
>(
  subject: Subject,
  schema: Schema | ((store: CurrentStore) => Schema),
  input: unknown,
  work: (scheduler: Scheduler, values: z.output<Schema>) => Promise<Result>,
): Promise<Result | Refusal> {
  try {
    const viewer = await getViewer();
    if (!viewer) return refuse("You're signed out. Sign in again to go on.");
    const { supabase, user, membership } = viewer;
    if (!membership || !canManageSchedule(membership.role)) {
      return refuse(`Only an owner or a manager can change ${subject}.`);
    }

    const { role, store } = membership;
    const rules = typeof schema === "function" ? schema(store) : schema;
    const parsed = rules.safeParse(input);
    if (!parsed.success) return refuse(parsed.error.issues[0].message);

    const result = await work({ supabase, user, role, store }, parsed.data);
    refresh();
    return result;
  } catch (error) {
    // Only the code and the message. A database error's details can quote the
    // whole row, and logs are kept.
    const { code, message } = error as { code?: string; message?: string };
    console.error(`Changing ${subject} failed:`, code, message);
    return refuse("Jambo couldn't save that change. Try again in a minute.");
  }
}

export function refuse(error: string): Refusal {
  return { ok: false, error };
}
