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
- A table that points at an employee uses a two-column foreign key, `(employee_id, store_id) references employees (id, store_id)`. The database ignores RLS when it checks a link, so a single-column key would let a row in one store point at another store's employee. Do the same for any later table that points at store-owned rows.
- RLS hides rows, not columns. Data that only some members may see goes in its own table with a stricter policy (`employee_pay` is the example), never in a column of a table everyone can read.
- Error codes the app will meet: `23P01` when a shift overlaps another of the same employee (`shifts_no_overlap`), `23514` for a broken check, `23503` for a link to a missing or other-store row. A shift whose end is not after its start is reported under `shifts_break_shorter_than_shift`, so check the times in the domain code first and never turn a constraint name straight into a message.
- Seed rows are built by pure functions in `src/lib/demo/` that take the seed day, and `scripts/seed/` only writes them. Date-relative rows are deleted and rewritten on every run for the two demo stores only, with ids derived from their content (`idFor` in `scripts/seed/schedule.ts`). The seed is not one transaction, so do not run it while tests are reading the database.
- One user action is one database call. If it changes more than one table, write a Postgres function and call it with `rpc` (`post_schedule_week` and `save_employee` in `20261226084812_schedule_actions.sql` are the pattern): `security invoker` so RLS still decides, `set search_path = ''`, execute revoked from `public` and `anon`. Raise `42501` when the row is not the caller's to change, because RLS hides it without an error.
- A trigger that must write a table its caller may not write (the counter of deleted posted shifts) is `security definer` and nobody may call it directly.
- A function's argument with a default must come last, and the generated types then mark it optional. Leave it out of the call instead of passing `null`.
- A Postgres `numeric` column accepts `NaN`, which passes `>= 0`. Add `and column <> 'NaN'` where a job writes the number.
