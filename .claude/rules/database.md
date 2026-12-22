---
paths:
  - "supabase/**/*"
  - "scripts/**/*"
  - "src/lib/supabase/**/*"
---

# Database rules

- Schema changes are new SQL files in `supabase/migrations/`, created with `supabase migration new <name>`. Never edit a migration that has already been applied to the hosted database. Locally, `pnpm db:reset` rebuilds from scratch.
- Every table with store data has `store_id uuid not null references stores(id)`, an index on `store_id`, RLS enabled, and policies that use the `is_store_member(store_id)` helper. Add the policies in the same migration as the table.
- Write a test for each new table's RLS: a user from store A cannot read or write store B's rows.
- Primary keys are `uuid default gen_random_uuid()`. Every table has `created_at timestamptz not null default now()`. Tables that are edited also have `updated_at`, kept current by a trigger.
- Money columns are `integer` or `bigint` cents and end in `_cents`. Percentages are `numeric` and end in `_pct`, stored as 14.2 for 14.2%.
- Instants are `timestamptz`. A calendar day in the store's time zone is a `date` column ending in `_date` or `_on`. A time of day is `time`.
- Use Postgres enums or `check` constraints for status fields, and keep the matching zod enum in `src/lib/domain/` in sync.
- Append-only tables (`recommendation_decisions`, `activity_events`) have no update or delete policy.
- After any schema change, run `pnpm db:types` and commit the regenerated types.
- `scripts/seed-demo.ts` builds the demo store described in `docs/04-phase-1.md`. It is the only code allowed to use the secret key, and only against the local database or a demo store. Keep it working after every migration.
- Never put the Supabase secret key in client code or in any variable that starts with `NEXT_PUBLIC_`.
- Supabase gives the `anon` and `authenticated` roles every privilege on a new `public` table and function. In the same migration, `revoke all on table … from anon, authenticated`, then grant back only what the policies allow. For a helper function, revoke execute from `public` and `anon`. `supabase/migrations/20261222105450_tenancy.sql` is the pattern to copy.
- Add every new table to the RLS tests in `tests/db/` (run with `pnpm test:db`). Those tests sign in as the seeded users with the publishable key and never use the secret key. A blocked write shows up in two ways: a permission error (code `42501`) where the role has no privilege, or no error and zero rows where a policy hides the row, so check the row count.
- `psql` is not installed on the Mac. To run SQL by hand: `docker exec -i supabase_db_jambo psql -U postgres`. A change to `supabase/config.jsonc` or an email template needs `pnpm db:stop` then `pnpm db:start`.
- The seed must stay safe to re-run and must never delete users (people and tests may be signed in). Setting a password through the admin API signs that user out everywhere, so the seed only sets it when it is wrong.
