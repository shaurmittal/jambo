/**
 * The seeded demo users and stores. LOCAL DEVELOPMENT ONLY.
 *
 * `scripts/seed-demo.ts` creates these, the "Sign in as demo owner" button
 * signs in as the first one, and the database and browser tests sign in as
 * all three. The seed refuses to run against anything but the local database,
 * so no hosted user ever has this password. Real users sign in by magic link
 * and have no password at all.
 *
 * This file must not import anything: the seed script loads it with plain
 * Node, which does not know the "@/" alias.
 *
 * The people are fictional. The addresses use example.com, a domain reserved
 * for examples, so no mail can reach a real person.
 */
export const DEMO_PASSWORD = "jambo-local-demo-only";

/** Fixed ids, so the demo rows keep the same ids every time the seed runs. */
export const demoStores = {
  /** The demo store from docs/04-phase-1.md. */
  northside: {
    organizationId: "11111111-1111-4111-8111-111111111111",
    storeId: "11111111-1111-4111-8111-1111111111aa",
    name: "Northside Shoes",
  },
  /**
   * A second, tiny store. It exists so the tests can prove that one store's
   * people cannot see or change another store's rows.
   */
  lakeshore: {
    organizationId: "22222222-2222-4222-8222-222222222222",
    storeId: "22222222-2222-4222-8222-2222222222aa",
    name: "Lakeshore Outfitters",
  },
} as const;

export const demoAccounts = {
  /** Owner of Northside Shoes. The demo button signs in as her. */
  northsideOwner: {
    email: "maya.okonkwo@example.com",
    fullName: "Maya Okonkwo",
    role: "owner",
    store: "northside",
  },
  /** Owner of the second store. */
  lakeshoreOwner: {
    email: "noor.haddad@example.com",
    fullName: "Noor Haddad",
    role: "owner",
    store: "lakeshore",
  },
  /** A staff member of the second store, for testing what staff cannot do. */
  lakeshoreStaff: {
    email: "theo.park@example.com",
    fullName: "Theo Park",
    role: "staff",
    store: "lakeshore",
  },
} as const;
