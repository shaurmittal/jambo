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
 */
export function redirectFor({
  pathname,
  method,
  isSignedIn,
}: PageRequest): string | null {
  if (!isSignedIn) return isPublicPath(pathname) ? null : LOGIN_PATH;

  // Only when opening the page. A form sent from a login page that was still
  // open in another tab must reach its Server Action to get an answer.
  const isOpeningPage = method === "GET" || method === "HEAD";
  return pathname === LOGIN_PATH && isOpeningPage ? SIGNED_IN_HOME : null;
}

function isPublicPath(pathname: string): boolean {
  return (
    pathname === LOGIN_PATH ||
    pathname === "/auth/confirm" ||
    // Developer pages. They answer 404 in production.
    pathname.startsWith("/dev/")
  );
}
