/**
 * Part 1 of the demo seed: the people who can sign in, the two businesses,
 * their stores and opening hours. The Northside numbers come from "The demo
 * store" in docs/04-phase-1.md.
 */
import type { SupabaseClient } from "@supabase/supabase-js";
import {
  DEMO_PASSWORD,
  demoAccounts,
  demoStores,
} from "../../src/lib/demo/accounts.ts";
import type {
  Database,
  TablesInsert,
} from "../../src/lib/supabase/database.types.ts";
import { addDays, todayInTimeZone } from "../../src/lib/time/calendar-day.ts";

type Db = SupabaseClient<Database>;
type StoreKey = keyof typeof demoStores;
type Account = (typeof demoAccounts)[keyof typeof demoAccounts];

type StoreSeed = {
  /** The seed day minus this many days, in the store's own time zone. */
  calibrationStartedDaysAgo: number;
  settings: Omit<
    TablesInsert<"stores">,
    "id" | "organization_id" | "name" | "calibration_started_on"
  >;
  weekdayHours: OpeningTimes;
  sundayHours: OpeningTimes;
};
type OpeningTimes = { opens_at: string; closes_at: string };

const storeSeeds: Record<StoreKey, StoreSeed> = {
  northside: {
    calibrationStartedDaysAgo: 4, // The app reads "day 5 of 7".
    settings: {
      label: "Store 1",
      timezone: "America/New_York", // Columbus, Ohio
      latitude: 39.9612,
      longitude: -82.9988,
      currency: "USD",
      week_starts_on: 1,
      labor_target_pct: 14,
      gross_margin_target_pct: 48,
      min_staff_on_floor: 1,
      transactions_per_staff_hour: 4,
      overtime_weekly_hours: 40,
      min_rest_hours: 10,
      is_demo: true,
    },
    weekdayHours: { opens_at: "10:00", closes_at: "20:00" },
    sundayHours: { opens_at: "11:00", closes_at: "18:00" },
  },
  // Only here so the tests can prove that stores cannot see each other.
  lakeshore: {
    calibrationStartedDaysAgo: 20, // Over, so its calibration card is hidden.
    settings: {
      label: "Store 1",
      timezone: "America/Chicago", // Chicago, Illinois
      latitude: 41.8781,
      longitude: -87.6298,
      currency: "USD",
      week_starts_on: 1,
      labor_target_pct: 16,
      gross_margin_target_pct: 50,
      min_staff_on_floor: 1,
      transactions_per_staff_hour: 5,
      overtime_weekly_hours: 40,
      min_rest_hours: 10,
      is_demo: true,
    },
    weekdayHours: { opens_at: "10:00", closes_at: "19:00" },
    sundayHours: { opens_at: "12:00", closes_at: "17:00" },
  },
};

/** Stops the seed with a readable message when a request failed. */
function mustWork(error: { message: string } | null, doing: string) {
  if (!error) return;
  throw new Error(
    `The seed stopped while ${doing}: ${error.message}\nIf local Supabase is not running, start it with: pnpm db:start`,
  );
}

async function findUserIdsByEmail(db: Db) {
  const idsByEmail = new Map<string, string>();
  let page: number | null = 1;
  while (page !== null) {
    const { data, error } = await db.auth.admin.listUsers({ page });
    mustWork(error, "looking up the demo users");
    for (const user of data.users) {
      if (user.email) idsByEmail.set(user.email, user.id);
    }
    page = "nextPage" in data ? data.nextPage : null;
  }
  return idsByEmail;
}

/**
 * Sets the demo password only if it is not already the right one, because
 * Supabase signs a user out everywhere whenever their password is set.
 */
async function ensurePassword(newClient: () => Db, email: string, id: string) {
  // A client of its own: signing in changes who a client acts as.
  const visitor = newClient();
  const { error } = await visitor.auth.signInWithPassword({
    email,
    password: DEMO_PASSWORD,
  });
  if (!error) {
    await visitor.auth.signOut({ scope: "local" });
    return;
  }
  if (error.code !== "invalid_credentials") {
    mustWork(error, `checking the password of ${email}`);
  }
  const update = await newClient().auth.admin.updateUserById(id, {
    password: DEMO_PASSWORD,
  });
  mustWork(update.error, `setting the password of ${email}`);
}

/** Creates or corrects one demo user and their profile, and returns the id. */
async function seedUser(
  newClient: () => Db,
  account: Account,
  existingId: string | undefined,
) {
  const db = newClient();
  const { email, fullName } = account;
  const details = {
    email_confirm: true,
    user_metadata: { full_name: fullName },
  };
  const { data, error } = existingId
    ? await db.auth.admin.updateUserById(existingId, details)
    : await db.auth.admin.createUser({
        email,
        password: DEMO_PASSWORD,
        ...details,
      });
  mustWork(error, `saving the user ${email}`);
  if (!data.user) throw new Error(`Supabase returned no user for ${email}`);
  const { id } = data.user;
  if (existingId) await ensurePassword(newClient, email, id);

  // A database trigger already added the profile row. ".single()" makes this
  // fail loudly if it did not.
  const profile = await db
    .from("profiles")
    .update({ full_name: fullName })
    .eq("id", id)
    .select("id")
    .single();
  mustWork(profile.error, `saving the profile of ${email}`);
  return id;
}

async function seedStore(db: Db, key: StoreKey) {
  const { organizationId, storeId, name } = demoStores[key];
  const seed = storeSeeds[key];

  const organization = await db
    .from("organizations")
    .upsert({ id: organizationId, name });
  mustWork(organization.error, `saving the organization ${name}`);

  const seedDay = todayInTimeZone(seed.settings.timezone);
  const store = await db.from("stores").upsert({
    ...seed.settings,
    id: storeId,
    organization_id: organizationId,
    name,
    calibration_started_on: addDays(seedDay, -seed.calibrationStartedDaysAgo),
  });
  mustWork(store.error, `saving the store ${name}`);

  // 0 is Sunday, 6 is Saturday.
  const hours = [0, 1, 2, 3, 4, 5, 6].map((weekday) => ({
    store_id: storeId,
    weekday,
    is_closed: false,
    ...(weekday === 0 ? seed.sundayHours : seed.weekdayHours),
  }));
  const saved = await db
    .from("store_hours")
    .upsert(hours, { onConflict: "store_id,weekday" });
  mustWork(saved.error, `saving the opening hours of ${name}`);
}

async function seedMembership(db: Db, account: Account, userId: string) {
  const { error } = await db.from("memberships").upsert(
    {
      user_id: userId,
      store_id: demoStores[account.store].storeId,
      role: account.role,
    },
    { onConflict: "user_id,store_id" },
  );
  mustWork(error, `adding ${account.email} to their store`);
}

/**
 * Runs part 1. Returns what now exists for the closing summary, and the user
 * ids of the demo accounts, by email, for part 2.
 */
export async function seedTenancy(newClient: () => Db) {
  const db = newClient();
  const storeKeys: StoreKey[] = ["northside", "lakeshore"];
  for (const key of storeKeys) await seedStore(db, key);

  const accounts: Account[] = Object.values(demoAccounts);
  const existingIds = await findUserIdsByEmail(db);
  const userIds = new Map<string, string>();
  for (const account of accounts) {
    const existingId = existingIds.get(account.email);
    const userId = await seedUser(newClient, account, existingId);
    await seedMembership(db, account, userId);
    userIds.set(account.email, userId);
  }

  const stores = storeKeys.map((key) => ({
    key,
    name: demoStores[key].name,
    label: storeSeeds[key].settings.label,
    people: accounts
      .filter((account) => account.store === key)
      .map((account) => `${account.fullName} (${account.role})`),
  }));
  return { stores, userIds };
}
