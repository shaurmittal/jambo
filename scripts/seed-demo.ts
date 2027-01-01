/**
 * Builds the demo stores in the LOCAL database. Run it with `pnpm db:seed`.
 *
 * This is the only code in the repo that may use the Supabase secret key,
 * which skips every access rule. So the first thing it does is refuse any
 * address that is not this computer.
 *
 * It is safe to run again at any time: it creates what is missing and corrects
 * what is there. The demo stores' employees, schedules and recommendations are
 * put back to how they started, so changes and decisions made in the app are
 * lost. It never deletes a user, so people who are signed in stay signed in.
 *
 * Plain Node runs this file, so imports need the ".ts" ending and cannot use
 * the "@/" alias.
 */
import { createClient } from "@supabase/supabase-js";
import { demoAccounts } from "../src/lib/demo/accounts.ts";
import { isLocalSupabaseUrl } from "../src/lib/demo/local-only.ts";
import type { Database } from "../src/lib/supabase/database.types.ts";
import { seedCatalog } from "./seed/catalog.ts";
import { seedSchedule } from "./seed/schedule.ts";
import { seedTenancy } from "./seed/tenancy.ts";
import { seedToday } from "./seed/today.ts";

/** Checks the settings, and stops before any network call if they are wrong. */
function readLocalSettings() {
  const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
  if (!url) {
    throw new Error(
      "The demo seed only runs against the local database, and NEXT_PUBLIC_SUPABASE_URL is not set. Copy .env.example to .env.local and fill it in (README.md, First-time setup).",
    );
  }
  if (!isLocalSupabaseUrl(url)) {
    throw new Error(
      `The demo seed only runs against the local database. It refused this address: ${url}`,
    );
  }
  const secretKey = process.env.SUPABASE_SECRET_KEY;
  if (!secretKey) {
    throw new Error(
      "SUPABASE_SECRET_KEY is not set. Add it to .env.local (README.md, First-time setup).",
    );
  }
  return { url, secretKey };
}

async function main() {
  const { url, secretKey } = readLocalSettings();
  const newClient = () =>
    createClient<Database>(url, secretKey, {
      auth: { persistSession: false, autoRefreshToken: false },
    });

  // Part 1 (M2): users, businesses, stores, opening hours.
  const { stores, userIds } = await seedTenancy(newClient);
  // Part 2 (M3): employees, shifts, posted weeks, the hourly forecast.
  const schedules = await seedSchedule(newClient(), userIds);
  // Part 3 (M5): the daily numbers, recommendations, activity. It must come
  // after part 2, which removes the shifts that point at recommendations.
  const now = new Date();
  const todays = await seedToday(newClient(), now);
  // Part 4: the catalogue, requests, orders, bills and expenses. Same moment as
  // part 3, because Priya's request is also an event on Today.
  const catalogs = await seedCatalog(newClient(), now);

  console.log("Demo data is ready. It is for local development only.");
  for (const store of stores) {
    console.log(`  ${store.name} (${store.label}): ${store.people.join(", ")}`);
    console.log(`    ${schedules[store.key]}`);
    console.log(`    ${todays[store.key]}`);
    console.log(`    ${catalogs[store.key]}`);
  }
  console.log(`Demo owner: ${demoAccounts.northsideOwner.email}`);
}

try {
  await main();
} catch (error) {
  console.error(error instanceof Error ? error.message : error);
  process.exitCode = 1;
}
