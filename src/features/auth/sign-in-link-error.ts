type AuthErrorLike = { code?: string; message: string };

/**
 * Whether an error from asking for a sign-in link must look like success.
 *
 * Two errors depend on whether the address has an account, so showing them
 * would tell a stranger who uses Jambo:
 *
 * - "otp_disabled": nobody has this address, and Supabase may not create an
 *   account for it.
 * - The short wait between two links to one address. Only an address with an
 *   account can hit it, so pressing the button twice would give it away. "A
 *   link is on its way" is still true: one was sent moments ago.
 *
 * Supabase uses the same code for that wait and for its hourly email limit,
 * and only the words differ. If the words ever change, the wait shows as an
 * ordinary error again. The hourly limit is a real failure, so it stays one.
 */
export function mustLookLikeSuccess({ code, message }: AuthErrorLike): boolean {
  if (code === "otp_disabled") return true;
  return (
    code === "over_email_send_rate_limit" &&
    message.includes("you can only request this after")
  );
}
