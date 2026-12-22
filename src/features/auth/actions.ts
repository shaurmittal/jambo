"use server";

import { createClient as createPlainClient } from "@supabase/supabase-js";
import { refresh } from "next/cache";
import { redirect } from "next/navigation";
import { demoAccounts, DEMO_PASSWORD } from "@/lib/demo/accounts";
import { supabaseEnv } from "@/lib/supabase/env";
import { createClient } from "@/lib/supabase/server";
import { isDemoSignInAvailable } from "./demo-sign-in";
import { LOGIN_PATH, SIGNED_IN_HOME } from "./route-guard";
import { signInLinkSchema } from "./schema";
import { mustLookLikeSuccess } from "./sign-in-link-error";
import type { DemoSignInFailure, SignInLinkResult } from "./types";

/**
 * Emails a sign-in link to an existing user.
 *
 * An address without an account gets exactly the same answer as one with an
 * account. Otherwise anyone could use this form to find out who uses Jambo.
 */
export async function requestSignInLink(
  formData: FormData,
): Promise<SignInLinkResult> {
  const parsed = signInLinkSchema.safeParse({ email: formData.get("email") });
  if (!parsed.success) {
    return {
      ok: false,
      error: { code: "invalid_email", message: parsed.error.issues[0].message },
    };
  }
  const { email } = parsed.data;

  // Not our usual cookie-based client. That one leaves a cookie behind for an
  // address with an account and clears it for one without, which would give the
  // answer away. Asking for an email needs no session, so this uses no cookies.
  const { url, publishableKey } = supabaseEnv();
  const supabase = createPlainClient(url, publishableKey, {
    auth: { persistSession: false, autoRefreshToken: false },
  });
  const { error } = await supabase.auth.signInWithOtp({
    email,
    options: { shouldCreateUser: false },
  });

  if (error && !mustLookLikeSuccess(error)) {
    // Not the address: it is personal, and logs are kept.
    console.error("Sending a sign-in link failed:", error.code, error.message);
    return {
      ok: false,
      error: {
        code: "send_failed",
        message: "We couldn't send the link just now. Try again in a minute.",
      },
    };
  }
  return { ok: true, data: { email } };
}

/**
 * Development only: signs in as the seeded demo owner without an email. It
 * goes through the normal client, so she can see what any owner could see of
 * her own store and nothing more.
 */
export async function signInAsDemoOwner(): Promise<DemoSignInFailure> {
  if (!isDemoSignInAvailable()) {
    return {
      ok: false,
      error: {
        code: "not_available",
        message: "Demo sign-in only works in local development.",
      },
    };
  }

  const supabase = await createClient();
  const { error } = await supabase.auth.signInWithPassword({
    email: demoAccounts.northsideOwner.email,
    password: DEMO_PASSWORD,
  });

  if (error?.code === "invalid_credentials") {
    return {
      ok: false,
      error: {
        code: "demo_owner_missing",
        message: "The demo owner doesn't exist yet. Run pnpm db:reset.",
      },
    };
  }
  if (error) {
    return {
      ok: false,
      error: {
        code: "sign_in_failed",
        message: `Supabase refused the sign-in: ${error.message}. Is it running? Try pnpm db:start.`,
      },
    };
  }
  redirect(SIGNED_IN_HOME);
}

/**
 * Signs out on this device only, so an owner signing out of the shop computer
 * stays signed in on their phone. Ready to use as `<form action={signOut}>`.
 *
 * There is no failure to report: Supabase removes the session cookies first,
 * and only then tells its server, so this device is signed out either way.
 */
export async function signOut(): Promise<void> {
  const supabase = await createClient();
  await supabase.auth.signOut({ scope: "local" });
  // The browser keeps recent pages in memory for the Back button. Forget them,
  // so nobody can press Back into this person's store. Removing the cookies
  // does that too, but there are none left if the session had already ended.
  refresh();
  redirect(LOGIN_PATH);
}
