import { NextResponse, type NextRequest } from "next/server";
import { z } from "zod";
import { LOGIN_PATH, SIGNED_IN_HOME } from "@/features/auth/route-guard";
import { createClient } from "@/lib/supabase/server";

// Our emails only ever contain sign-in links, so "email" is the only type.
const linkSchema = z.object({
  token_hash: z.string().min(1),
  type: z.literal("email"),
});

/**
 * Where the button in the sign-in email leads. It swaps the one-time token in
 * the link for a session, which the client saves as cookies.
 *
 * It only ever goes on to one of two fixed pages. Taking the next page from
 * the link would let someone send out a real Jambo link that ends on their
 * own site.
 */
export async function GET(request: NextRequest) {
  const link = linkSchema.safeParse(
    Object.fromEntries(request.nextUrl.searchParams),
  );
  if (!link.success) return goTo(`${LOGIN_PATH}?error=link`, request);

  const supabase = await createClient();
  const { error } = await supabase.auth.verifyOtp(link.data);
  return goTo(error ? `${LOGIN_PATH}?error=link` : SIGNED_IN_HOME, request);
}

function goTo(path: string, request: NextRequest) {
  const response = NextResponse.redirect(new URL(path, request.url));
  // This answer can carry a session, so nothing in between may store it.
  response.headers.set("Cache-Control", "private, no-store");
  return response;
}
