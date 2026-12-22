import "server-only";
import { isAuthRetryableFetchError } from "@supabase/supabase-js";
import { io } from "next/cache";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { cache } from "react";
import { LOGIN_PATH } from "@/features/auth/route-guard";
import {
  CURRENT_STORE_COOKIE,
  currentMembership,
} from "@/lib/domain/current-store";
import { initials } from "@/lib/domain/initials";
import { createClient } from "@/lib/supabase/server";
import { calibrationFor } from "./calibration";
import type { ShellData } from "./types";

type ServerClient = Awaited<ReturnType<typeof createClient>>;

/**
 * Who is signed in and which store they are looking at. Sends anyone who is
 * not signed in to the login page. `src/proxy.ts` normally does that first,
 * but this check does not rely on it.
 *
 * The top bar, sidebar, drawer and page area all call this. React's `cache`
 * makes them share one answer, and it forgets it when the request is over, so
 * one person's answer can never reach another.
 *
 * It reads cookies, so call it only inside `<Suspense>`.
 */
export const getShellData = cache(async (): Promise<ShellData> => {
  // Next.js builds pages ahead of time where it can, for example when a link
  // comes into view. This says "stop here, the rest needs a real visit": both
  // Supabase's session check and the calibration day look at the clock.
  await io();

  const supabase = await createClient();
  const user = await requireUser(supabase);

  // The filters repeat what Row Level Security already enforces. They also
  // keep this right if a later policy lets a manager see their team's rows.
  const [profile, memberships] = await Promise.all([
    supabase
      .from("profiles")
      .select("full_name")
      .eq("id", user.id)
      .maybeSingle()
      .throwOnError(),
    supabase
      .from("memberships")
      .select(
        "store_id, created_at, store:stores(name, label, timezone, is_demo, calibration_started_on)",
      )
      .eq("user_id", user.id)
      .throwOnError(),
  ]);

  const current = currentMembership(
    (await cookies()).get(CURRENT_STORE_COOKIE)?.value,
    memberships.data.map(({ store_id, created_at, store }) => ({
      storeId: store_id,
      createdAt: created_at,
      store,
    })),
  );

  const name = profile.data?.full_name?.trim() || user.email;
  return {
    user: { name, email: user.email, initials: initials(name) },
    store: current && {
      name: current.store.name,
      label: current.store.label,
      isDemo: current.store.is_demo,
      calibration: calibrationFor({
        startedOn: current.store.calibration_started_on,
        timeZone: current.store.timezone,
      }),
    },
  };
});

async function requireUser(supabase: ServerClient) {
  const { data, error } = await supabase.auth.getClaims();
  // "Supabase did not answer" is not "nobody is signed in". Showing the error
  // page is honest. Sending the person to sign in again would not help them.
  if (isAuthRetryableFetchError(error)) throw error;
  if (!data) redirect(LOGIN_PATH);

  // Everyone signs in by email, so the address is always there.
  return { id: data.claims.sub, email: data.claims.email ?? "" };
}
