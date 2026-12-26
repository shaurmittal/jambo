import "server-only";
import { cache } from "react";
import { requireViewer } from "@/lib/auth/current-store";
import { initials } from "@/lib/domain/initials";
import { calibrationFor } from "./calibration";
import type { ShellData } from "./types";

/**
 * What the top bar, sidebar, drawer and page area show about the signed-in
 * person and their store. Sends anyone who is not signed in to the login page.
 *
 * "Who is signed in and which store" comes from `requireViewer` in
 * `src/lib/auth/current-store.ts`, which the pages share. This adds the
 * person's name and the calibration day.
 *
 * It reads cookies, so call it only inside `<Suspense>`.
 */
export const getShellData = cache(async (): Promise<ShellData> => {
  const { supabase, user, membership } = await requireViewer();

  // The filter repeats what Row Level Security already enforces.
  const profile = await supabase
    .from("profiles")
    .select("full_name")
    .eq("id", user.id)
    .maybeSingle()
    .throwOnError();

  const name = profile.data?.full_name?.trim() || user.email;
  const store = membership?.store;
  return {
    user: { name, email: user.email, initials: initials(name) },
    store: store
      ? {
          name: store.name,
          label: store.label,
          isDemo: store.isDemo,
          calibration: calibrationFor({
            startedOn: store.calibrationStartedOn,
            timeZone: store.timeZone,
          }),
        }
      : null,
  };
});
