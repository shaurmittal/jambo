# Jambo

Jambo is the "unofficial manager" for independent shoe and apparel stores in the US and Canada. It connects to the store's POS, remembers every item, size and sale, captures the demand a POS never sees (what customers asked for and couldn't buy), and each morning gives the owner a short list of decisions with reasons for and against. Nothing happens until the owner approves.

The team is two founders. Shaurya builds the product with Claude Code and is new to parts of this stack and to machine learning, so explain decisions in plain language and say what you verified. The goal is a YC application in 2027 with real pilot stores.

## Current phase: Phase 1

Build the web app on a real database with seeded demo data. **Today** and **Schedule** are the two pages Phase 1 is about. The other six sidebar pages exist as first versions on demo data since Jan 2, 2027, at Shaurya's request (`docs/phases/first-pages.md`). The full spec, task order and acceptance criteria are in `docs/04-phase-1.md`. Read it before writing Phase 1 code.

Do not build features from later phases early. If a later phase seems to need a hook now (a column, an interface), add the smallest hook and note it in `docs/DECISIONS.md`.

The phases after this one were reordered on Dec 27, 2026 (`docs/05-roadmap.md`): store files and a founder-run inventory audit come next, then predictions in the product, then POS connectors. A store's data makes that store's predictions and does not train a model.

## Where the detail lives

Read the doc that matches the task before starting. Do not read all of them every session.

| When you are | Read |
| --- | --- |
| Starting any session | `docs/STATUS.md` (what is done, what is next) |
| Unsure what the product is or why | `docs/01-product.md` |
| Building or changing any UI | `docs/02-design-system.md` and the images in `docs/design/` |
| Touching the database, auth, folders or the AI layer | `docs/03-architecture.md` |
| Working on Phase 1 | `docs/04-phase-1.md` |
| Changing Stock, Missed demand, Purchasing, Suppliers, Profit or Ask | `docs/phases/first-pages.md` |
| Planning beyond Phase 1 | `docs/05-roadmap.md` (write each new phase's spec in `docs/phases/`) |
| Working in `ml/` | `docs/06-ml-plan.md` |
| About to make a choice the docs don't cover | `docs/DECISIONS.md` (check first, then add yours) |

Path-scoped rules in `.claude/rules/` load automatically for `src/`, `supabase/`, `scripts/` and `ml/`. `docs/00-start-here.md` is Shaurya's own guide to this folder.

## Stack

Install the latest stable version of each at setup time, then pin it in the lockfile. Several of these are newer than your training data, so read the current docs before using an API you are not sure of. Next.js publishes its docs index at `https://nextjs.org/docs/llms.txt`.

- **Web:** Next.js (App Router, 16.5 or newer; note `proxy.ts` replaced `middleware.ts` in Next 16), React, TypeScript in strict mode.
- **Styling:** Tailwind CSS v4 (CSS-first config with `@theme`), shadcn/ui components restyled to the Jambo tokens, `lucide-react` icons, Recharts for charts.
- **Data:** Supabase (Postgres, Auth, Row Level Security). Use `@supabase/supabase-js` and `@supabase/ssr`. SQL migrations live in `supabase/migrations/`. No ORM.
- **Forms and validation:** `react-hook-form` and `zod`. Every Server Action validates its input with zod.
- **Dates:** `date-fns` with `@date-fns/tz`. Drag and drop: `@dnd-kit`.
- **Tests:** Vitest for unit tests, Playwright for end-to-end tests.
- **ML (from the ML track):** Python managed with `uv`, in `ml/`. See `docs/06-ml-plan.md`.
- **Package manager:** pnpm. **Hosting:** Vercel for the web app, Supabase cloud for the database.

What Milestone 0 actually installed (reasons are in `docs/DECISIONS.md`):

- **Node 26 is pinned in `package.json`** (`devEngines.runtime`) and pnpm downloads it, so every `pnpm` command runs on it whatever Node the machine has. Inside this repo use `pnpm exec` and `pnpm dlx`, never `npm` or `npx`: those fail with `EBADDEVENGINES` on any other Node version. Bare `node` is the machine's Node, so use `pnpm exec node`.
- **TypeScript is pinned at 6.0.x.** The lint tooling does not support 7 yet. Do not upgrade it without checking `typescript-eslint`'s supported range.
- **shadcn/ui is on Base UI primitives** (style `base-nova`), not Radix.
- **Tailwind runs through `@tailwindcss/turbopack`** in `next.config.ts`. There is no PostCSS config.
- **Cache Components is on** (`cacheComponents: true`). Anything read per request (cookies, auth, the database) must sit inside `<Suspense>` or the build fails. Read the Next.js docs on it before writing the first page that reads data.
- **Vitest runs in the `node` environment by default.** A component test opts in by starting the file with `// @vitest-environment jsdom`.
- **`cn` comes from `@/lib/utils`, configured with the Jambo class names** (since M1). Never import it from `"cn"`. The details are in `.claude/rules/frontend.md`.
- **The Supabase CLI is a dev dependency** (run it as `pnpm exec supabase`). Its config is `supabase/config.jsonc`.

What Milestone 2 added (reasons are in `docs/DECISIONS.md`):

- **`src/proxy.ts` only redirects page loads.** Every page is private unless `src/features/auth/route-guard.ts` lists it as public. Forms always reach their Server Action, so every Server Action must start by checking `supabase.auth.getClaims()`.
- **Read as the signed-in user with `await createClient()` from `@/lib/supabase/server`**, inside `<Suspense>`. Call `await io()` from `next/cache` before `getClaims()` or anything else that looks at the clock, or `next dev` logs an error. `getShellData()` in `src/features/shell/queries.ts` shows the pattern.
- **`StoreGate` in the `(app)` layout hides pages but does not protect data.** A page that reads data must check the user in its own query.
- **Open the app at `http://localhost:3000`, not `127.0.0.1`.** The sign-in email links to `localhost`, and cookies do not cross between the two.
- **The local email inbox is `http://127.0.0.1:54324`** (Mailpit). `tests/e2e/mailbox.ts` reads it.
- **Demo users and their local-only password are in `src/lib/demo/accounts.ts`.** The seed (`scripts/seed-demo.ts`) is the only code that reads the secret key.

What Milestone 3 added (reasons are in `docs/DECISIONS.md`):

- **Pay is in `employee_pay`, not on `employees`.** Staff can read `employees` and get no rows from `employee_pay`. Never put something staff must not see in a table staff can read: RLS hides rows, not columns. Cost figures give pay away, so do not show them to staff.
- **Every conversion between store time and UTC goes through `src/lib/time/zoned.ts`** (`zonedTimeToUtc`, `utcToZoned`, `dayBounds`, `weekBounds`, `hoursOfDay`). Work out a shift's length by subtracting instants, never clock times. Move between days with `addDays`, never by adding 24 hours.
- **The schedule rules in `src/lib/domain/` take plain shapes (`schedule-types.ts`), not database rows.** A page's query maps rows to them. `docs/STATUS.md` lists the functions.
- **Files in `src/lib/time/`, `src/lib/domain/` and `src/lib/demo/` import each other with relative paths ending in `.ts`**, never `@/`. The seed loads them with plain Node. Their test files may use `@/`.
- **The demo schedule's dates come from `demoWeeks()` in `src/lib/demo/schedule.ts`.** "This week" is the week holding the first Saturday on or after the seed day, so on a Sunday it is the calendar's next week. Tests must ask `demoWeeks()` and never assume the current week.
- **`pnpm db:seed` resets the two demo stores' schedules** (it deletes and rewrites their rows). Do not run it while `pnpm test:db` is running.
- **No `date-fns` yet.** `src/lib/time/` is built on `Intl`.

What Milestone 4 added (reasons are in `docs/DECISIONS.md`):

- **"Who is signed in and which store" comes from `src/lib/auth/current-store.ts`.** A page's query calls `requireViewer()`. A Server Action calls `getViewer()`, which answers `null` instead of redirecting.
- **Every schedule Server Action goes through `asScheduler` in `src/features/schedule/actions/as-scheduler.ts`:** who is asking, owner or manager only, zod, the work, a plain-word answer, then `refresh()`. Copy that for new actions. Each action writes with one database call: a single statement, or a Postgres function called with `rpc` when several tables change together.
- **The Schedule page works everything out with `buildWeekView(input)` in `src/lib/domain/schedule-view.ts`**, in the browser, from the rows the query sends. Changes are shown at once with React's `useOptimistic` (`use-shift-editor.ts`), and every total follows because it comes from that one function. Do not add anything up in a component.
- **Pay is left out by role, before any number is worked out.** `queries.ts` does not ask for `employee_pay` or the team's time off unless `canManageSchedule(role)`, and `buildWeekView` answers `null` for every cost when it is given no rates. The printed week never shows cost to anyone.
- **Display formatting lives in `src/lib/time/format.ts` and `src/lib/money/format.ts`**, with the time zone or currency passed in. Typed money becomes cents in `src/lib/money/parse.ts`.
- **An edit to a posted shift sets `status` to draft and keeps `published_at`.** A database trigger counts a deleted shift only when `published_at` is set. A shift never moves to another week.
- **`save_employee` does not write `is_active`.** Switching a person off or on is its own update (`setEmployeeActive`).
- **Still not installed: `date-fns`.** Recharts is, for the charts in `src/components/charts/`. Drag and drop is `@dnd-kit/core` (the classic package). Forms are `react-hook-form` with zod.
- **CI runs the database tests and the browser tests** in a second job that starts Supabase in Docker on the runner (`.github/workflows/ci.yml`).

What Milestones 5 and 6 and the other pages added (reasons are in `docs/DECISIONS.md`):

- **Every page with store money or stock is for owners and managers only.** Its `queries.ts` checks the role before it reads anything and answers `not_allowed` for staff, who see `OwnersOnly` from `src/features/pages/`. The shared title, stat cards, skeleton and load error are there too.
- **Approve, Skip and Undo are in `src/features/recommendations/`.** What approving a kind does is one file in `apply/`. An applier decides and never writes: one Postgres function writes everything. `useDecisions` and `DecisionSlot` draw the buttons and the answer on every page that shows a suggestion.
- **Read a list that can grow with `everyRow` from `src/lib/supabase/every-row.ts`.** Supabase cuts an answer at 1,000 rows without an error, and a total is then quietly too low.
- **A price nobody knows is `null`, never 0** (`demand_requests.value_cents`).
- **Count missed demand from `demand_requests`** (`readDemand`, `countRequestsInto`), so every page agrees about a day.
- **Never add `bills` and `expenses`:** the same rent is in both. Goods sold are in neither (`cogs_cents`).
- **Ask Jambo has no language model.** A new question is an entry in `src/lib/domain/ask/questions.ts`, an answer in `answers/` and its reads in `src/features/ask/answer-question.ts`. Never log or store what an owner types.
- **The browser tests run in an order:** `chromium`, then `today`, then `suggestions`, because the last two approve a shift in the seeded week. If one fails, the later ones do not run.
- **A button's spoken name must hold the words on it.** `tests/e2e/accessibility.spec.ts` scans every sidebar page and fails otherwise.

What the ML track added (ML-0, reasons are in `docs/DECISIONS.md` under "ML track"):

- **"M5" means two things.** In `docs/06-ml-plan.md` and everything under `ml/` it is the Walmart forecasting dataset. In `docs/04-phase-1.md` and `docs/STATUS.md` it is Milestone 5 of the web app.
- **`ml/` is its own `uv` project.** Run its commands from inside `ml/`: `uv sync`, `uv run ruff check`, `uv run ruff format --check`, `uv run pytest`. `ml/README.md` explains the rest. `pnpm lint` and `pnpm format` skip the folder.
- **Every experiment goes through `run_and_record`** (`ml/src/jambo_ml/experiments/record.py`), which appends to `ml/results/leaderboard.csv`. Commit the code before an official run, or the row is marked `-dirty`.

## Commands

Keep this list correct when you add or rename scripts.

```bash
pnpm dev            # run the app at http://localhost:3000
pnpm lint           # eslint
pnpm typecheck      # next typegen, then tsc --noEmit
pnpm test           # vitest (unit tests)
pnpm test:watch     # vitest, re-running on save
pnpm test:db        # vitest against local Supabase: the RLS tests in tests/db/ (database must be running and seeded)
pnpm test:e2e       # playwright (starts the dev server itself; needs local Supabase running; re-seeds the demo data before and after)
pnpm format         # prettier --write (pnpm format:check only checks)
pnpm build          # production build
pnpm db:start       # supabase start (local Postgres and Auth in Docker)
pnpm db:stop        # supabase stop (keeps the data)
pnpm db:reset       # rebuild the local database from migrations, then seed it
pnpm db:seed        # build the demo data around today's date, resetting the demo stores' schedules (local database only; safe to re-run)
pnpm db:types       # regenerate src/lib/supabase/database.types.ts (database must be running)
```

Before you say a task is done, run `pnpm lint`, `pnpm typecheck` and the tests that cover what you changed. Report failures with their output. Do not claim something works if you did not run it.

## Repository layout

```
CLAUDE.md
docs/                  specs, roadmap, status, decisions, design references
src/app/               routes: (marketing), (auth), (app)/today, (app)/schedule, ...
src/features/          one folder per feature: today, schedule, recommendations, shell
src/components/ui/     shadcn/ui primitives, restyled (see them all at /dev/components while pnpm dev runs)
src/lib/domain/        pure business logic with unit tests (labor cost, coverage, shift rules)
src/lib/time/          store-time-zone helpers: every conversion between store time and UTC, and how days and times are shown
src/lib/money/         showing money, and reading money a person typed
src/lib/auth/          who is signed in and which store (for pages and Server Actions)
src/lib/demo/          the demo accounts and the pure builders of the demo schedule rows
src/lib/supabase/      client.ts, server.ts, proxy.ts, database.types.ts
supabase/              migrations/, config.jsonc
scripts/               seed-demo.ts and other one-off scripts
ml/                    Python forecasting work (separate from the web app)
public/brand/          bear logo and brand images
```

## Rules that apply everywhere

**Product rules**

- Jambo proposes, the owner decides. Every recommendation has Approve, Edit and Skip. Never carry out an action the owner has not approved.
- Never show an action as done unless it happened. If Jambo cannot carry something out yet (for example the POS is not connected), say so in the UI in plain words.
- Every recommendation shows its evidence and at least one reason against. If the data behind it is thin, say so.
- Every Approve, Edit and Skip is written to an append-only decision log. That log is the record of what the owner decided and what happened next, so never update or delete its rows. It does not train a model (decided Dec 27, 2026).
- Language models never do arithmetic or invent numbers. Numbers come from the database, the forecasting models or pure functions in `src/lib/domain/`. A language model may only explain numbers it was given.
- Demo and seeded data is always labelled as demo data in the UI.

**Engineering rules**

- Every table that holds store data has a `store_id` and a Row Level Security policy. Never ship a table without RLS. Never use the Supabase secret (service role) key in code that handles a user request.
- Money is stored as integer cents. Times are stored as `timestamptz` in UTC and shown in the store's own time zone, never the browser's.
- Business logic lives in pure functions in `src/lib/domain/` with unit tests. Components and Server Actions call those functions and stay thin.
- Server Components read data. Server Actions change data. Do not add API routes unless something outside the app needs to call in.
- TypeScript: no `any`, no `@ts-ignore`. Use the generated database types.
- Accessibility: every interactive element works with the keyboard, has a visible focus ring and an accessible name. Text contrast is at least 4.5 to 1. Color is never the only signal.
- Use the design tokens in `docs/02-design-system.md`. Do not invent colors, and do not use the mustard or lilac as text colors.
- Secrets go in `.env.local`, which is gitignored. Keep `.env.example` up to date with the variable names and no values.
- Do not add a dependency for something small. When you do add one, say why in the commit message.

**How to work**

- For any task bigger than a small fix, write a short plan first and wait for Shaurya's go-ahead if the plan changes the data model, adds a dependency or departs from a spec.
- Work in small steps. One milestone task per commit, with a message that says what changed and why. Commit only when asked, or at the end of a task Shaurya approved.
- If a spec is ambiguous or seems wrong, ask instead of guessing. If you must choose, choose the simpler option and record it in `docs/DECISIONS.md`.
- At the end of every session, update `docs/STATUS.md`: what was finished, what is in progress, what is next, and anything Shaurya needs to do.
- When Shaurya corrects you or you learn something non-obvious about this codebase, add it to this file or the matching rule file so the next session knows it.
- When you first write code that calls a language model, read the provider's current docs for model names and parameters. Do not rely on memory for those.
