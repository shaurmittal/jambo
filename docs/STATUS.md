# Status

Claude Code updates this file at the end of every session. Keep it short: newest entry at the top of the log, and the three lists below always current.

## Now

- **Phase:** 1 (web app: Today and Schedule)
- **Milestone:** M2, database, auth and tenancy. Done. M3 (schedule data and rules) is next and not started.
- **ML track:** ML-0 not started.

## Done

- Dec 22, 2026: M2, database, auth and tenancy. The first five tables exist with Row Level Security. Sign-in works by emailed link for existing users only, with a development-only "Sign in as demo owner" button. The seed builds two demo stores and three people. The shell shows the signed-in person and their store from the database, and the name in the top bar is a menu with Sign out. Today and Schedule are still stand-in pages.
- Dec 22, 2026: M1, design tokens and the app shell. The Jambo colors, type sizes and Inter are in place, the ten primitives exist, and the top bar, sidebar, calibration card, mobile drawer and six coming-soon pages work. The sidebar has no count badges (Shaurya's decision, see `docs/DECISIONS.md`). Store and user names are typed in. Today and Schedule are stand-in pages.
- Dec 22, 2026: M0, project setup. The Next.js app, tooling, local Supabase, README and CI workflow exist. The app is one placeholder page. No tables, no sign-in, no demo data yet.
- Dec 22, 2026: project brief written (this folder's `CLAUDE.md` and `docs/`).

## Next

1. M3: schedule data and rules.
2. M4: schedule page.

## Waiting on the founders

- **Try signing in.** Run `pnpm db:start`, `pnpm db:reset` and `pnpm dev`, open http://localhost:3000, and follow "Signing in locally" in the README. Say if any wording on the sign-in page or in the email should change.
- **Push to GitHub.** The commits are local only. Create the empty private `jambo` repository, then run `git remote add origin <address>` and `git push -u origin main`. The CI workflow has never run, so check the Actions tab after the first push.
- **Optional: install Node 26 on your Mac.** The project already uses its own Node 26 through pnpm, so nothing is blocked. Installing it only makes `npm` and `npx` work inside the folder too.
- Final bear logo and mascot art (a placeholder SVG is in `public/brand/`).
- The open questions at the end of `docs/04-phase-1.md`.

## Notes for later milestones

- **M3 and M5 (new tables):** copy the pattern in `supabase/migrations/20261222105450_tenancy.sql`: RLS on, policies that call `is_store_member` or `has_store_role`, `revoke all … from anon, authenticated`, then grant back only what the policies allow. Add each new table to the tests in `tests/db/`. Seed parts 2 and 3 go in `scripts/seed/`, called from the marked place in `scripts/seed-demo.ts`.
- **M3:** `src/lib/time/calendar-day.ts` already has "today in the store's time zone" and day arithmetic, built on `Intl`. Extend that folder. Add `date-fns` and `@date-fns/tz` only if the schedule needs them.
- **M4 and M6 (pages that read data):** `StoreGate` in the `(app)` layout decides what people see, but it does not protect data: Next still renders the page behind it. Every page must read through a `queries.ts` function that checks the user, with RLS behind it. `getShellData()` in `src/features/shell/queries.ts` shows the pattern (`io()`, `getClaims()`, then the reads), but it returns only what the shell shows. The pages will need the current store's id and settings, so move the "who is signed in and which store" part somewhere shared (for example `src/lib/auth/`) when the first page needs it.
- **M4 and M5 (Server Actions):** the proxy lets every form through, so each action must start with `getClaims()` and return a typed error when nobody is signed in.
- **M4:** the browser tests and `pnpm test:db` need Supabase in CI. Add both to the workflow together.
- **M4 and M6:** `/today` and `/schedule` are stand-in pages. The sidebar link is "current" only on an exact address match (`src/features/shell/nav-link.tsx`), so change that if a page gains sub-routes. A dynamic route without `generateStaticParams` needs `<Suspense>` around the two components that call `usePathname` (`NavLink`, `MobileDrawer`).
- **M4 and M6:** after Undo is pressed in a toast with the keyboard, focus can land on the page body (this comes from sonner). Put focus back on something sensible where it matters. A toast shown while a dialog or sheet is open has not been tested.
- **Any milestone:** the ghost button's hover is faint on the cream page background, because `--surface-inset` is close to `--bg`. It is clear on cards and the top bar. A ghost button placed straight on the page needs another hover.
- **Any milestone:** in `next dev`, a signed-in user with no store makes Next log "Could not validate that a segment in your UI has instant navigation". It is harmless: the layout leaves the page out on purpose.
- **M7 (hosted Supabase):** set sign-up off, the site URL, the redirect list and the magic-link email template to match `supabase/config.jsonc`. `scripts/create-demo-user.ts` must not give its user a password. Decide whether `/auth/confirm` needs a "press to continue" step: some company mail scanners open every link in an email, which would use up a one-time link.
- **M7:** if Supabase does not answer, the proxy probably treats the visitor as signed out and sends them to `/login` before the shell's error page can show. Not tested, because it means stopping the database.
- **M7:** check that Vercel accepts the pinned Node in `package.json` (`devEngines.runtime`). It has not been tested there.
- **Later phase (notifications):** the sidebar has no count badges. Shaurya decided the mock-up's numbers are notification counts, so they wait until notifications exist.
- **Later phase (store settings):** `stores` cannot be changed through the API. A settings page needs an update policy limited to the columns an owner may change (never `is_demo` or `organization_id`).

## Log

_Add one entry per session: date, what changed, what was verified, what is next._

### Dec 22, 2026: M2, database, auth and tenancy

**Changed.** One migration adds `organizations`, `stores`, `profiles`, `memberships` and `store_hours`, the `store_role` enum, the two access helpers, the `updated_at` trigger and a trigger that gives every new login a profile. All five tables have RLS, and only `store_hours` can be changed through the API. Sign-in is by emailed link for existing users (`/login`, `/auth/confirm`, `src/proxy.ts`), with public sign-up off and a development-only demo button. `scripts/seed-demo.ts` builds Northside Shoes with Maya, and Lakeshore Outfitters with Noor and Theo, and refuses any database that is not local. The shell reads the real store, user and calibration day, and the user's name is a menu with Sign out. Three new dependencies: `@supabase/supabase-js`, `@supabase/ssr` and `zod`. New command: `pnpm test:db`. Choices the docs did not cover are in `docs/DECISIONS.md`.

**Verified on this Mac.** After `pnpm db:reset` from scratch and `pnpm db:types` (the types file did not change): `pnpm lint`, `pnpm typecheck`, `pnpm test` (151 tests), `pnpm format:check`, `pnpm test:db` (24 tests) and `pnpm test:e2e` (39 tests) pass, and `pnpm build` succeeds with every app page partially prerendered. A separate walkthrough in headless Chromium confirmed: signed-out `/today` lands on `/login`; the demo button opens Today showing Northside Shoes and Maya Okonkwo; a link read from the local inbox signs in; an unknown address gets the same message, no email and no access; Sign out works by mouse and keyboard at 1440px and 390px; Noor sees only Lakeshore and no calibration card. The seed refused a hosted address without making a network call. The calibration card was checked on day 7 (shown) and day 8 (hidden), and the no-store screen was checked by removing a membership, then restoring it with the seed. Screenshots of `/login` and the shell at 1440px and 390px were compared with the design system.

**Not verified.** Safari, Firefox, a real phone and a real screen reader (everything ran in headless Chromium). A hosted Supabase project and real email (none exists yet). What the app shows when Supabase is stopped. The hourly email limit, which only has a unit test. The CI workflow has still not run on GitHub.

**Next.** M3, in a fresh conversation.

### Dec 22, 2026: M1, design tokens and the app shell

**Changed.** `globals.css` now holds the Jambo palette, type sizes, radii, shadows, a global focus ring and a reduced-motion rule, and Inter replaced Geist. Added the primitives in `src/components/ui/` (Button, Chip, Card, CategoryTag, SegmentedControl, Dialog, Sheet, Popover, Toast, EmptyState) and a development-only page at `/dev/components` that shows them all. Added the shell in `src/features/shell/` (TopBar, Sidebar, CalibrationCard, mobile drawer, ComingSoon, skip link), the `(app)` layout, six coming-soon pages and stand-in pages for Today and Schedule. One new dependency: `sonner` 2.0.8, for toasts. Choices the docs did not cover are in `docs/DECISIONS.md`.

**Verified on this Mac.** `pnpm lint`, `pnpm typecheck`, `pnpm test` (62 tests, including the contrast test over the token pairs), `pnpm format:check`, `pnpm test:e2e` (20 tests: the eight nav links, the current-page marker, the coming-soon pages, the drawer at 390px, Tab order and focus rings, no sideways scroll) and `pnpm build` all pass. Served the production build: `/` redirects to `/today`, the pages return 200, and `/dev/components` returns 404. Compared a 1440px screenshot with the reference's top bar and sidebar, and checked 390px with the drawer closed and open. Tabbed through the shell at both widths in headless Chromium: every stop has a 2px focus ring and a name.

**Not verified.** Safari, Firefox, a real phone and a real screen reader (everything ran in headless Chromium). No automated accessibility scan yet: axe arrives in M7. The CI workflow has still not run on GitHub.

**Next.** M2, in a fresh conversation.

### Dec 22, 2026: M0, project setup

**Changed.** Scaffolded Next.js 16.5.3 (App Router, `src/`, TypeScript 6.0.3 strict, Tailwind 4.3.5, ESLint 10) at the repo root. Added Prettier, shadcn/ui on Base UI, Vitest with two sample tests, Playwright with one smoke test, the Supabase CLI 3.7.0 with `supabase init`, the `db:*` scripts, `.env.example`, `.gitignore`, `README.md` and a GitHub Actions workflow (lint, typecheck, unit tests). Node 26.15.1 is pinned through pnpm. Choices that differ from the brief are in `docs/DECISIONS.md`.

**Verified on this Mac.** `pnpm lint`, `pnpm typecheck`, `pnpm test` (2 tests), `pnpm format:check`, `pnpm test:e2e` (1 test, which starts `pnpm dev` and loads the page) and `pnpm build` all pass. `pnpm db:start`, `pnpm db:reset`, `pnpm db:types` and `pnpm db:stop` all work against Docker. Install, lint, typecheck and unit tests also pass from a clean copy of the repo with no `node_modules`.

**Not verified.** The CI workflow has not run on GitHub (nothing is pushed), and nothing was tested on Linux or Vercel.

**Next.** M1, in a fresh conversation.
