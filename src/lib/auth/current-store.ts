import "server-only";
import { isAuthRetryableFetchError } from "@supabase/supabase-js";
import { io } from "next/cache";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { cache } from "react";
import {
  CURRENT_STORE_COOKIE,
  currentMembership,
} from "@/lib/domain/current-store";
import type { StoreRole } from "@/lib/domain/roles";
import { createClient } from "@/lib/supabase/server";
import { LOGIN_PATH } from "./paths";

type ServerClient = Awaited<ReturnType<typeof createClient>>;

/** The store a person is looking at, with the settings pages plan around. */
export type CurrentStore = {
  id: string;
  name: string;
  /** The short name shown in the app, for example "Store 1". */
  label: string;
  /** An IANA name such as "America/New_York". */
  timeZone: string;
  /** For example "USD". */
  currency: string;
  /** 0 is Sunday, 6 is Saturday. */
  weekStartsOn: number;
  isDemo: boolean;
  /** A calendar day such as "2026-12-22". `null`: calibration has not begun. */
  calibrationStartedOn: string | null;
  /** 14 means 14%. */
  laborTargetPct: number;
  minStaffOnFloor: number;
  transactionsPerStaffHour: number;
  overtimeWeeklyHours: number;
  minRestHours: number;
};

/** Who is asking, and what they are in the store they are looking at. */
export type Viewer = {
  /**
   * Supabase acting as this person, so Row Level Security applies to
   * everything it reads and writes.
   */
  supabase: ServerClient;
  user: { id: string; email: string };
  /** `null` when the person is signed in but belongs to no store. */
  membership: { role: StoreRole; store: CurrentStore } | null;
};

/**
 * Who is signed in and which store they are looking at, or `null` when nobody
 * is signed in.
 *
 * React's `cache` gives everything in one request the same answer and forgets
 * it when the request is over, so one person's answer can never reach another.
 *
 * It reads cookies, so in a page call it only inside `<Suspense>`.
 */
const loadViewer = cache(async (): Promise<Viewer | null> => {
  // Next.js builds pages ahead of time where it can, for example when a link
  // comes into view. This says "stop here, the rest needs a real visit":
  // Supabase's session check looks at the clock. In a real request, and in a
  // Server Action, it does nothing.
  await io();

  const supabase = await createClient();
  const { data, error } = await supabase.auth.getClaims();
  // "Supabase did not answer" is not "nobody is signed in". Showing the error
  // page is honest. Sending the person to sign in again would not help them.
  if (isAuthRetryableFetchError(error)) throw error;
  if (!data) return null;

  // Everyone signs in by email, so the address is always there.
  const user = { id: data.claims.sub, email: data.claims.email ?? "" };

  // The filter repeats what Row Level Security already enforces. It also keeps
  // this right if a later policy lets a manager see their team's rows.
  const memberships = await supabase
    .from("memberships")
    .select(
      "store_id, role, created_at, store:stores(id, name, label, timezone, currency, week_starts_on, is_demo, calibration_started_on, labor_target_pct, min_staff_on_floor, transactions_per_staff_hour, overtime_weekly_hours, min_rest_hours)",
    )
    .eq("user_id", user.id)
    .throwOnError();

  // The cookie is a wish, never a permission: it only picks among the stores
  // this person really belongs to.
  const current = currentMembership(
    (await cookies()).get(CURRENT_STORE_COOKIE)?.value,
    memberships.data.map(({ store_id, role, created_at, store }) => ({
      storeId: store_id,
      createdAt: created_at,
      role,
      store,
    })),
  );

  return {
    supabase,
    user,
    membership: current && {
      role: current.role,
      store: {
        id: current.store.id,
        name: current.store.name,
        label: current.store.label,
        timeZone: current.store.timezone,
        currency: current.store.currency,
        weekStartsOn: current.store.week_starts_on,
        isDemo: current.store.is_demo,
        calibrationStartedOn: current.store.calibration_started_on,
        laborTargetPct: current.store.labor_target_pct,
        minStaffOnFloor: current.store.min_staff_on_floor,
        transactionsPerStaffHour: current.store.transactions_per_staff_hour,
        overtimeWeeklyHours: current.store.overtime_weekly_hours,
        minRestHours: current.store.min_rest_hours,
      },
    },
  };
});

/**
 * For pages and their queries: who is signed in, and their store. Sends anyone
 * who is not signed in to the login page. `src/proxy.ts` normally does that
 * first, but this check does not rely on it.
 *
 * A page that reads store data starts its query with this, then reads through
 * `viewer.supabase`. Call it only inside `<Suspense>`.
 */
export async function requireViewer(): Promise<Viewer> {
  return (await loadViewer()) ?? redirect(LOGIN_PATH);
}

/**
 * For Server Actions: the same answer, but `null` when nobody is signed in.
 * An action must answer the form that called it with a typed error. A redirect
 * from the middle of an action would leave the page waiting.
 */
export async function getViewer(): Promise<Viewer | null> {
  return loadViewer();
}
