import { NextResponse, type NextRequest } from "next/server";
import { redirectFor } from "@/features/auth/route-guard";
import { refreshSession } from "@/lib/supabase/proxy";

/**
 * Runs before every page. It keeps the session fresh, sends signed-out people
 * to the login page and signed-in people past it.
 *
 * This is a convenience, not the lock on the door. What keeps one store's data
 * away from another is Row Level Security in the database.
 */
export async function proxy(request: NextRequest) {
  const { isSignedIn, withSession } = await refreshSession(request);

  const destination = redirectFor({
    pathname: request.nextUrl.pathname,
    method: request.method,
    isSignedIn,
  });

  return withSession(
    destination
      ? NextResponse.redirect(new URL(destination, request.url))
      : NextResponse.next({ request }),
  );
}

export const config = {
  // Everything except Next.js's own files, the brand images, and other images
  // and fonts. Those hold nothing private, and the login page needs them.
  matcher: [
    "/((?!_next/|brand/|.*\\.(?:svg|png|jpg|jpeg|gif|webp|avif|ico|woff|woff2|ttf|otf)$).*)",
  ],
};
