# Architecture

How Jambo is put together: the stack, the folders, the database, security, and where the AI sits. Phase 1 builds only part of this. Sections marked "later" describe where things are going so that Phase 1 does not paint us into a corner.

## The big picture

```
                         +---------------------------+
   Owner's browser  ---> |  Next.js web app (Vercel) |
   Staff phone (later)   |  pages, Server Actions    |
                         +-------------+-------------+
                                       |
                                       v
                         +---------------------------+
                         |  Supabase                 |
                         |  Postgres + Auth + RLS    |
                         +------+------------+-------+
                                ^            ^
            later               |            |               later
   +----------------------+     |            |     +--------------------------+
   | POS connectors       |-----+            +-----| ML service (Python)      |
   | Shopify, Lightspeed, |  write sales,          | nightly: train, forecast,|
   | Square, Clover       |  stock, products       | write forecasts          |
   +----------------------+                        +--------------------------+
                                                   +--------------------------+
                                                   | Night manager job        |
                                                   | reads forecasts, writes  |
                                                   | recommendations          |
                                                   +--------------------------+
```

The database is the meeting point. Connectors write facts in. The ML service reads facts and writes forecasts. The night manager reads forecasts and writes recommendations. The web app reads all of it and writes the owner's decisions. Each part can be built and replaced on its own, which is why Phase 1 can ship real pages with seeded data before any connector or model exists.

## Stack and why

| Choice | Why |
| --- | --- |
| Next.js App Router on Vercel | One codebase for pages and server logic. Server Components keep data fetching simple and fast. |
| TypeScript, strict | Catches mistakes early, and Claude Code works best with types to lean on. |
| Supabase (Postgres, Auth, RLS) | Managed Postgres with login and row-level security built in. Plain SQL, so nothing is locked in. |
| No ORM | Supabase's generated types plus `supabase-js` are enough, and RLS is applied on every query automatically. Fewer moving parts. |
| Tailwind v4 and shadcn/ui | Fast to build a custom look. shadcn components are copied into the repo, so they can be restyled freely. |
| Recharts | Simple React charts that cover sparklines, bars and lines. |
| dnd-kit | Accessible drag and drop for the schedule grid. |
| Vitest and Playwright | Fast unit tests for business logic, and browser tests for the flows that matter. |
| Python with uv for ML | The forecasting ecosystem (LightGBM, pandas, statsforecast) is in Python. Kept in `ml/`, separate from the web app. |

Versions: use the latest stable of each at setup and pin them. Verified in December 2026: Next.js 16.5 is current, and in Next.js 16 the file that runs before requests is `proxy.ts`, not `middleware.ts`. Check the docs for anything you are unsure about, because these tools changed after most training data was written.

## Folder layout

```
jambo/
  CLAUDE.md
  .claude/rules/              path-scoped rules for Claude Code
  docs/
  public/brand/
  src/
    app/
      (marketing)/page.tsx          landing page (last milestone of Phase 1)
      (auth)/login/page.tsx
      (auth)/auth/confirm/route.ts  magic-link callback
      (app)/layout.tsx              app shell: top bar and sidebar
      (app)/today/page.tsx
      (app)/schedule/page.tsx
      (app)/stock, /missed-demand, /purchasing, /suppliers, /profit-and-loss, /ask
      globals.css                   design tokens
    features/
      shell/                        TopBar, Sidebar, CalibrationCard, ComingSoon
      today/                        components, queries.ts
      recommendations/              RecommendationCard, actions.ts, apply/
      schedule/                     grid, dialogs, queries.ts, actions.ts
    components/ui/                  shadcn primitives
    lib/
      domain/                       pure logic and its tests
      supabase/                     client.ts, server.ts, proxy.ts, database.types.ts
      time/                         store-time-zone helpers
      money/                        formatMoney and friends
      weather/                      WeatherProvider interface and Open-Meteo adapter
    proxy.ts                        refreshes the auth session, guards (app) routes
  supabase/
    migrations/
    config.jsonc
  scripts/
    seed-demo.ts                    builds the demo store (local database only)
    create-demo-user.ts             makes a user with their own demo store
  ml/                               added when the ML track starts
  tests/e2e/                        Playwright
```

A feature folder holds its components, a `queries.ts` (reads, server only), an `actions.ts` (Server Actions) and a `schema.ts` (zod). Features do not import from each other's internals. Shared logic moves to `src/lib/`.

## Data flow in the web app

- **Reads:** a Server Component calls a function in the feature's `queries.ts`, which uses the server Supabase client. RLS limits the rows to the user's stores. Fetch in parallel with `Promise.all`, and wrap slow sections in `<Suspense>` with a skeleton.
- **Writes:** a Client Component calls a Server Action. The action (1) checks the user with `supabase.auth.getClaims()`, (2) parses input with zod, (3) runs domain checks from `src/lib/domain/`, (4) writes to the database, (5) calls `revalidatePath`, and (6) returns `{ ok: true, data }` or `{ ok: false, error: { code, message } }`. Actions never throw for expected failures.
- **Optimistic UI:** used for dragging shifts and for Approve and Skip, with rollback and a toast if the action fails.
- **Current store:** a user may belong to several stores. The current store id is kept in a cookie and checked against the user's memberships on every request. Phase 1 has one store per user but must not assume it. The cookie is `jambo_store`. Nothing writes it until a store switcher exists: without it, the user's oldest membership is used (`src/lib/domain/current-store.ts`).

## Authentication

Supabase Auth with email magic links (no passwords to manage). Follow the current Supabase guide for Next.js server-side auth:

- Packages: `@supabase/supabase-js` and `@supabase/ssr`.
- Environment: `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY`.
- Files: `src/lib/supabase/client.ts` (browser), `server.ts` (server, cookie-based) and `proxy.ts` (session refresh), called from `src/proxy.ts`.
- Protect pages on the server with `supabase.auth.getClaims()`. Do not trust `getSession()` in server code.
- Signed-out users who open an `(app)` route are sent to `/login`. Signed-in users who open `/login` are sent to `/today`. The proxy does this for page loads only and treats every page as private unless `src/features/auth/route-guard.ts` lists it. Forms always reach their Server Action, which checks the user itself.
- For local development and Playwright, the seed script creates a demo owner, and a dev-only "Sign in as demo owner" button appears on `/login` when `NODE_ENV` is not production.

## Security model

Every store's data is private to that store's members.

- Each store-data table has a `store_id`. RLS is on for all of them.
- One helper decides access:

```sql
create or replace function public.is_store_member(target_store uuid)
returns boolean
language sql stable security definer set search_path = ''
as $$
  select exists (
    select 1 from public.memberships m
    where m.store_id = target_store and m.user_id = (select auth.uid())
  );
$$;
```

- New tables also take all privileges away from the `anon` and `authenticated` roles and grant back only what their policies allow.
- Typical policies: members can `select`. Owners and managers can `insert`, `update` and `delete` (checked with a second helper, `has_store_role(store_id, array['owner','manager'])`). Staff get read-only access to the schedule, and no access to pay (`employee_pay`).
- The secret (service role) key bypasses RLS. It is used only by offline jobs and scripts (the seed script, later the night manager and connectors), never in a request from a browser.
- Decision and activity logs are append-only: no update or delete policy exists.
- Customer personal data (later: phone numbers for "text me when it's back") lives in its own table with tighter policies and never goes to ML training or to a language model.

## Data model

Phase 1 creates the tables below. Later phases add the catalog, sales, stock and money tables listed at the end. Conventions are in `.claude/rules/database.md`.

### Tenancy

| Table | Key columns | Notes |
| --- | --- | --- |
| `organizations` | `id`, `name` | One per business. |
| `stores` | `id`, `organization_id`, `name`, `label`, `timezone` (IANA), `currency`, `week_starts_on` (0 Sunday to 6 Saturday), `latitude`, `longitude`, `labor_target_pct`, `gross_margin_target_pct`, `min_staff_on_floor`, `transactions_per_staff_hour`, `overtime_weekly_hours`, `min_rest_hours`, `calibration_started_on`, `is_demo` | `label` is "Store 1". The targets and thresholds are per-store settings. |
| `profiles` | `id` = `auth.users.id`, `full_name`, `avatar_url` | Created by a trigger on signup. |
| `memberships` | `id`, `user_id`, `store_id`, `role` (`owner`, `manager`, `staff`) | Unique on user and store. No write policy: nobody can add or change a membership through the API. |
| `store_hours` | `store_id`, `weekday`, `opens_at`, `closes_at`, `is_closed` | One row per weekday. |

### Team and schedule

| Table | Key columns | Notes |
| --- | --- | --- |
| `employees` | `id`, `store_id`, `full_name`, `role_title`, `max_weekly_hours`, `color` (a design-token name: `brand`, `mustard`, `lilac`, `success`), `is_active`, `user_id` (nullable) | An employee is not necessarily an app user. Never deleted, only switched off. Pay is not here, because staff can read this table. |
| `employee_pay` | `employee_id`, `store_id`, `hourly_rate_cents` | One row per employee. Only owners and managers can read or write it. RLS hides rows, not columns, which is why pay has its own table. |
| `employee_availability` | `employee_id`, `store_id`, `weekday`, `available_from`, `available_to` | Several rows per day allowed. No row means unavailable that day. All day is 00:00 to 24:00. |
| `time_off` | `employee_id`, `store_id`, `starts_on`, `ends_on`, `reason` | Whole days. |
| `shifts` | `id`, `store_id`, `employee_id` (nullable = open shift), `starts_at`, `ends_at`, `break_minutes`, `note`, `status` (`draft`, `published`), `source` (`manual`, `jambo`, `copied`), `published_at` (nullable) | See constraints below. `published_at` is when the shift was last posted. `recommendation_id` (nullable) is added in M5, with the table it points at. |
| `schedule_weeks` | `store_id`, `week_start_date`, `published_at`, `published_by`, `removed_since_published` | One row per store and week once it has been posted. "N unposted changes" is the week's draft shifts plus `removed_since_published` (posted shifts deleted since the last posting). |

Every table that points at an employee uses both `employee_id` and `store_id`, so a row in one store cannot point at another store's employee (the database ignores RLS when it checks such a link).

Shift constraints: `ends_at > starts_at`, length at most 16 hours, a break shorter than the shift, and no overlapping shifts for the same employee, enforced in the database:

```sql
create extension if not exists btree_gist;
alter table shifts add constraint shifts_no_overlap
  exclude using gist (employee_id with =, tstzrange(starts_at, ends_at) with &&)
  where (employee_id is not null);
```

### Signals

| Table | Key columns | Notes |
| --- | --- | --- |
| `demand_forecast_hourly` | `store_id`, `hour_start`, `expected_transactions`, `expected_sales_cents`, `baseline_transactions`, `source` (`seed`, `rules`, `model`), `model_version` | In Phase 1 the seed fills this. Later the ML service writes it. The schedule page only ever reads this table: nobody can write it through the API. `hour_start` need not be a whole UTC hour (Newfoundland is half an hour off). |
| `daily_store_metrics` | `store_id`, `business_date`, `sales_cents`, `cogs_cents`, `transactions`, `units`, `missed_demand_cents`, `missed_demand_requests`, `labor_cost_cents` | In Phase 1 the seed fills this. Later it is computed from POS data. |
| `cash_outlook` | `store_id`, `as_of_date`, `horizon_days`, `cash_after_bills_cents`, `daily_points` (jsonb) | Seeded in Phase 1. Replaced by real bills and balances in the money phase. |
| `weather_daily` | `store_id`, `forecast_date`, `condition`, `temp_now_f`, `temp_high_f`, `temp_low_f`, `fetched_at` | A cache, so the page never waits on a weather API. |

### Recommendations

| Table | Key columns | Notes |
| --- | --- | --- |
| `recommendations` | `id`, `store_id`, `kind` (`reorder`, `markdown`, `add_shift`, later more), `category` (`inventory`, `pricing`, `staffing`), `title`, `summary`, `metrics` (jsonb), `reasons_for` (jsonb array), `reasons_against` (jsonb array), `evidence` (jsonb), `payload` (jsonb), `impact_cents`, `confidence` (`early`, `medium`, `high`), `status` (`pending`, `approved`, `edited`, `skipped`, `expired`), `for_date`, `expires_at`, `dedupe_key`, `generated_by`, `generator_version` | `payload` is the exact action to carry out, validated by a zod schema per `kind`. |
| `recommendation_decisions` | `id`, `recommendation_id`, `store_id`, `user_id`, `decision` (`approved`, `edited`, `skipped`, `undone`), `original_payload`, `final_payload`, `skip_reason`, `decided_at` | Append-only. The record of what the owner decided, used to track what happened next. It does not train a model (decided Dec 27, 2026). |
| `actions` | `id`, `recommendation_id`, `store_id`, `kind`, `status` (`pending`, `done`, `failed`, `needs_connection`, `undone`), `result` (jsonb), `executed_at` | What Jambo did, or could not yet do, after an approval. |
| `activity_events` | `id`, `store_id`, `occurred_at`, `actor_name`, `verb`, `summary`, `kind` | Feeds "On the floor now". Seeded in Phase 1. |
| `agenda_items` | `id`, `store_id`, `title`, `detail`, `due_on`, `kind` | Feeds "Coming up". Seeded in Phase 1. |

### Catalog and money (added Jan 2, 2027 for the first versions of the other pages)

Owners and managers can read all of these, and staff none. The app writes only new `demand_requests`. The seed fills the rest.

| Table | Key columns | Notes |
| --- | --- | --- |
| `suppliers` | `store_id`, `name`, `lead_time_days`, `payment_terms_days`, `minimum_order_cents`, `order_email`, `notes` | The usual terms. How long orders really took follows from `purchase_orders`. |
| `styles` | `store_id`, `supplier_id`, `name`, `category`, `price_cents`, `unit_cost_cents`, `first_stocked_on`, `last_sold_on` | One product, whatever its size. |
| `variants` | `style_id`, `size`, `sort_order`, `on_hand`, `sold_last_28_days` | One size. What is there now: it does not say since when a size is out. |
| `style_weekly_sales` | `style_id`, `week_start_date`, `units`, `sales_cents` | 12 blocks of seven days counted back from yesterday, not the store's own weeks. |
| `demand_requests` | `requested_at`, `style_id` (nullable), `style_name`, `size`, `outcome`, `bought_instead`, `value_cents` (nullable), `logged_by_name` | What a customer asked for and the store could not sell. Rows are only added. The database sets the moment and the name itself when a signed-in person adds one. An empty value means nobody knows the price. |
| `purchase_orders`, `purchase_order_lines` | `supplier_id`, `number`, `status`, `ordered_on`, `expected_on`, `received_on`, and per size `quantity`, `received_quantity`, `unit_cost_cents` | `received_on` is set only when all of it is here. |
| `bills` | `payee`, `kind`, `amount_cents`, `due_on`, `paid_on` | When cash leaves. |
| `expenses` | `category`, `spent_on`, `amount_cents`, `note` | What running the store cost, on the day it belongs to. Never add bills and expenses: the same rent is in both. |

### Later tables (do not create in Phase 1)

- **Connections:** `pos_connections`, `sync_runs`, `raw_events` (every payload from a POS, kept for replay).
- **Catalog:** `brands`, `locations`, and on `variants` the color, SKU, barcode, cost and price.
- **Facts:** `sales`, `sale_lines`, `returns`, `inventory_levels`, `inventory_snapshots_daily` (needed to know when an item was out of stock), `price_history`, `receipts`.
- **Missed demand:** `stock_lookups`, `substitutions`, `notify_requests`.
- **Forecasts:** `demand_forecast_daily` (per variant and day, with quantiles and `model_version`), `forecast_runs`.
- **Money:** `bank_balances`.

## How recommendations work

A recommendation is data, not code. The generator (seed in Phase 1, rules in Phase 1 for staffing, the night manager later) writes a row with a typed `payload`. The UI renders it by `kind`. When the owner approves:

1. A `recommendation_decisions` row is written, with the final payload if the owner edited it.
2. The recommendation's status changes.
3. An **applier** for that `kind` runs. Appliers live in `src/features/recommendations/apply/` and share one interface: `apply(payload, context)` returns `done`, `needs_connection` or `failed`, plus an `undo` where possible.
4. An `actions` row records the outcome.

In Phase 1 only the `add_shift` applier does real work (it creates a draft shift). The `reorder` and `markdown` appliers return `needs_connection`, and the UI says that nothing was sent or changed and what the owner does now (the exact words are in `docs/04-phase-1.md`). This keeps the product honest and means later phases only have to add appliers.

## The AI layer

Three kinds of intelligence, with strict roles. The founders' position is that Jambo's own models are the moat, and that Jambo must not be a thin wrapper around a general chat model.

| Layer | What it does | What it is |
| --- | --- | --- |
| **Jambo's own ML models** | Every number: demand forecasts, size curves, substitution, traffic, markdown response. | Simple baselines and open pretrained models first, then Jambo's own models trained on simulated data. Each reads a store's history at prediction time, and none is trained on it. The product reads forecasts from the database, so one model can replace another without a page changing. See `docs/06-ml-plan.md`. |
| **Optimization** | Turns forecasts into decisions: how many to order, which sizes, which price step, how many staff per hour. | Rules first, then solvers (for example OR-Tools) with the store's constraints. |
| **Language models** | The interface: explaining a recommendation in plain words, parsing a spoken stock intake, answering questions in Ask Jambo by calling tools. | A frontier model through an API. A tuned open-weight model only if a high-volume task needs one, trained on examples written for the purpose and never on store logs. |

Rules for the language layer:

- It never does arithmetic and never invents a number. It calls tools that query the database or the models, and it explains what came back.
- All calls go through one module, `src/lib/llm/`, with a provider interface, so the model can be swapped without touching features.
- Every prompt, tool call and response is logged with the store id (without customer personal data) so there is a record and an evaluation set. Logs are not used to fine-tune a model.
- Nothing the language layer proposes is carried out without the owner's approval.
- When this layer is first built (Phase 5 for explanations, Phase 7 for chat), read the provider's current documentation for model names and parameters, and build a small evaluation set before writing the feature.

No language model is needed in Phase 1.

## Jobs and integrations (later)

- **Connectors** pull history and listen for webhooks, write raw payloads to `raw_events`, then normalize into the catalog and fact tables. One adapter per POS behind a shared interface. Start with Shopify POS, then Lightspeed, then Square and Clover.
- **Scheduled jobs** (nightly forecast, night manager, weather refresh) run outside the request path. Start with scheduled functions on the host (Vercel Cron or Supabase scheduled functions). Move to a job queue only when needed.
- **The ML service** runs as scheduled Python jobs that read from Postgres and write forecasts back. It needs no public API at first.

## Environments

- **Local:** Supabase running in Docker through the Supabase CLI, with the seed data. `.env.local` points at it.
- **Preview:** each pull request gets a Vercel preview. Point previews at a separate Supabase project, never at production.
- **Production:** one Vercel project and one Supabase project. Migrations are applied with `supabase db push` from CI after review.

## Testing

- **Unit (Vitest):** everything in `src/lib/domain/`, the zod schemas, the formatters, and the appliers. These are the bulk of the tests.
- **Database:** RLS tests that sign in as two different users and check isolation.
- **End-to-end (Playwright):** the flows listed as acceptance criteria in each phase spec, run against local Supabase with the seed.
- **CI (GitHub Actions):** lint, typecheck, unit tests and end-to-end tests on every pull request.
