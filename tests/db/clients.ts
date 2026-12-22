import { createClient } from "@supabase/supabase-js";
import { DEMO_PASSWORD, demoAccounts } from "@/lib/demo/accounts";
import { isLocalSupabaseUrl } from "@/lib/demo/local-only";
import type { Database } from "@/lib/supabase/database.types";

/**
 * Clients for the database tests. They reach the local API the way a browser
 * does: with the publishable key, so every access rule applies to them. The
 * secret key skips those rules, so the tests must never use it.
 */

/** The code Postgres gives when a request is not allowed. */
export const NOT_ALLOWED = "42501";

/** Someone who is not signed in. */
export function visitor() {
  const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
  const key = process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY;
  if (!url || !isLocalSupabaseUrl(url)) {
    throw new Error(
      `The database tests only run against the local database. They refused this address: ${url || "(NEXT_PUBLIC_SUPABASE_URL is not set)"}`,
    );
  }
  if (!key) {
    throw new Error("NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY is not set.");
  }
  return createClient<Database>(url, key, {
    auth: { persistSession: false, autoRefreshToken: false },
  });
}

/** One of the demo users, signed in. */
export async function signIn(who: keyof typeof demoAccounts) {
  const { email } = demoAccounts[who];
  const db = visitor();
  const { data, error } = await db.auth.signInWithPassword({
    email,
    password: DEMO_PASSWORD,
  });
  if (error) {
    throw new Error(
      `Could not sign in as ${email} (${error.message}). Run \`pnpm db:reset\` first.`,
    );
  }
  return { db, userId: data.user.id };
}

export type Person = Awaited<ReturnType<typeof signIn>>;
