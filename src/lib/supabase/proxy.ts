import { createServerClient, type SetAllCookies } from "@supabase/ssr";
import { NextResponse, type NextRequest } from "next/server";
import type { Database } from "./database.types";
import { supabaseEnv } from "./env";

type CookieToSet = Parameters<SetAllCookies>[0][number];

/**
 * Finds out whether the request comes from a signed-in person, and renews
 * their session when it is about to run out.
 *
 * A session is a pair of cookies' worth of tokens: one that works for an hour,
 * and one that can be swapped, once, for a new pair. After a swap the browser
 * must receive the new pair or the person is signed out for no reason. So
 * whatever response the proxy sends has to go through `withSession`.
 */
export async function refreshSession(request: NextRequest) {
  const { url, publishableKey } = supabaseEnv();
  const newCookies: CookieToSet[] = [];
  const newHeaders = new Headers();

  const supabase = createServerClient<Database>(url, publishableKey, {
    cookies: {
      getAll: () => request.cookies.getAll(),
      setAll(cookiesToSet, headers) {
        for (const cookie of cookiesToSet) {
          // On the request, so the page being opened sees the new session too.
          request.cookies.set(cookie.name, cookie.value);
          newCookies.push(cookie);
        }
        // These tell caches never to store a response that carries a session.
        for (const [name, value] of Object.entries(headers)) {
          newHeaders.set(name, value);
        }
      },
    },
  });

  // Renews the session if needed, and checks its signature. Never use
  // getSession() here: it believes whatever the cookie says.
  const { data } = await supabase.auth.getClaims();

  function withSession(response: NextResponse) {
    for (const { name, value, options } of newCookies) {
      response.cookies.set(name, value, options);
    }
    newHeaders.forEach((value, name) => response.headers.set(name, value));
    return response;
  }

  return { isSignedIn: Boolean(data?.claims), withSession };
}
