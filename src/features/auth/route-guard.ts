/** Where a person lands after signing in, and where they are sent to do it. */
export const SIGNED_IN_HOME = "/today";
export const LOGIN_PATH = "/login";

type PageRequest = {
  /** The path only, without the "?..." part. */
  pathname: string;
  method: string;
  isSignedIn: boolean;
};

/**
 * Decides whether a request should be sent somewhere else. Returns the path to
 * send it to, or `null` to let it through.
 *
 * Every page needs a signed-in person unless it is listed in `isPublicPath`,
 * so a new page is private without anyone having to remember.
 *
 * This only guards opening pages (GET and HEAD). A form goes to its Server
 * Action even when the session has ended, because the browser is waiting for
 * that action's answer and breaks on a redirect to another page. So every
 * Server Action has to check for itself who is asking.
 */
export function redirectFor({
  pathname,
  method,
  isSignedIn,
}: PageRequest): string | null {
  const isOpeningPage = method === "GET" || method === "HEAD";
  if (!isOpeningPage) return null;

  if (!isSignedIn) return isPublicPath(pathname) ? null : LOGIN_PATH;
  return pathname === LOGIN_PATH ? SIGNED_IN_HOME : null;
}

function isPublicPath(pathname: string): boolean {
  return (
    pathname === LOGIN_PATH ||
    pathname === "/auth/confirm" ||
    // Developer pages. They answer 404 in production.
    pathname.startsWith("/dev/")
  );
}
