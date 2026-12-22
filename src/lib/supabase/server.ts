import { createServerClient } from "@supabase/ssr";
import { cookies } from "next/headers";
import type { Database } from "./database.types";
import { supabaseEnv } from "./env";

/**
 * Supabase for Server Components, Server Actions and Route Handlers. It acts
 * as the signed-in person, whose session is in the request's cookies, so Row
 * Level Security applies to everything it reads and writes.
 *
 * Make a new one for every request and never keep it in a shared variable, or
 * one person could end up using another person's session.
 *
 * It reads cookies, so a component that calls it must sit inside `<Suspense>`.
 * To find out who is signed in, use `supabase.auth.getClaims()`, which checks
 * the session's signature. `getSession()` does not check it.
 */
export async function createClient() {
  const { url, publishableKey } = supabaseEnv();
  const cookieStore = await cookies();

  return createServerClient<Database>(url, publishableKey, {
    cookies: {
      getAll: () => cookieStore.getAll(),
      setAll(cookiesToSet) {
        try {
          for (const { name, value, options } of cookiesToSet) {
            cookieStore.set(name, value, options);
          }
        } catch {
          // Next.js does not let a Server Component set cookies. That is fine:
          // src/proxy.ts already saved the refreshed session for this request.
        }
      },
    },
  });
}
