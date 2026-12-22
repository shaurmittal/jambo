import { isLocalSupabaseUrl } from "@/lib/demo/local-only";

/**
 * Whether "Sign in as demo owner" exists at all. Both must be true: the app is
 * running in development, and its database is the one on this computer. The
 * login page checks this before showing the button, and the Server Action
 * checks it again, because hiding a button does not stop anyone calling it.
 */
export function isDemoSignInAvailable(): boolean {
  return (
    process.env.NODE_ENV !== "production" &&
    isLocalSupabaseUrl(process.env.NEXT_PUBLIC_SUPABASE_URL)
  );
}
