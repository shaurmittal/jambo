/**
 * The cookie that remembers which store a person with several is looking at.
 * It holds a store id.
 *
 * Nothing writes it yet: Phase 1 has no store switcher. The app only reads it,
 * and checks it on every request with `currentMembership`. A cookie sits in
 * the person's own browser, where they can type anything into it, so it is a
 * wish and never a permission.
 */
export const CURRENT_STORE_COOKIE = "jambo_store";

type MembershipLike = {
  storeId: string;
  /** When the person joined the store, as the database writes it. */
  createdAt: string;
};

/**
 * Which of the user's stores to show: the one in the cookie if they really
 * belong to it, otherwise the one they joined first. `null` means they belong
 * to no store at all.
 *
 * The answer always comes from `memberships`, so a forged cookie can never
 * select somebody else's store.
 */
export function currentMembership<Membership extends MembershipLike>(
  cookieValue: string | undefined,
  memberships: readonly Membership[],
): Membership | null {
  const wanted = memberships.find(({ storeId }) => storeId === cookieValue);
  return wanted ?? [...memberships].sort(byAge)[0] ?? null;
}

/** Oldest first. The id settles a tie, so the answer never changes by chance. */
function byAge(a: MembershipLike, b: MembershipLike): number {
  const difference = Date.parse(a.createdAt) - Date.parse(b.createdAt);
  return difference || (a.storeId < b.storeId ? -1 : 1);
}
