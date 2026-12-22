/**
 * True only when the address points at Supabase running on this computer.
 *
 * The seed script and the "Sign in as demo owner" button both check this
 * before doing anything, so neither can ever touch a hosted project.
 */
export function isLocalSupabaseUrl(url: string | undefined): boolean {
  if (!url) return false;
  let parsed: URL;
  try {
    parsed = new URL(url);
  } catch {
    return false;
  }
  const localHosts = ["127.0.0.1", "localhost", "[::1]"];
  return parsed.protocol === "http:" && localHosts.includes(parsed.hostname);
}
