/**
 * The two settings every Supabase client needs. Both are safe to show in a
 * browser: Row Level Security in the database decides what they can reach.
 *
 * Each name is written out in full on purpose. Next.js replaces
 * `process.env.NEXT_PUBLIC_...` when it builds the app, and it only finds
 * names that are spelled out.
 */
export function supabaseEnv() {
  return {
    url: required(
      "NEXT_PUBLIC_SUPABASE_URL",
      process.env.NEXT_PUBLIC_SUPABASE_URL,
    ),
    publishableKey: required(
      "NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY",
      process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY,
    ),
  };
}

function required(name: string, value: string | undefined): string {
  if (!value) {
    throw new Error(
      `${name} is not set. Add it to .env.local (see README.md, "First-time setup").`,
    );
  }
  return value;
}
