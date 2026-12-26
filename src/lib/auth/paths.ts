/**
 * Where a person lands after signing in, and where they are sent to do it.
 * Here, not in a feature folder, because the shared code in this folder needs
 * them too. `src/features/auth/route-guard.ts` passes them on.
 */
export const SIGNED_IN_HOME = "/today";
export const LOGIN_PATH = "/login";
