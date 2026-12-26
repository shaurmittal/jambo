# Status

Claude Code updates this file at the end of every session. Keep it short: newest entry at the top of the log, and the three lists below always current.

## Now

- **Phase:** 1 (web app: Today and Schedule)
- **Milestone:** M4, the Schedule page. Done. M5 (Today data and the recommendation engine) is next and not started.
- **ML track:** ML-0 not started.

## Done

- Dec 26, 2026: M4, the Schedule page. `/schedule` is a real page. An owner or manager can build a week by hand: add, edit and delete shifts in a dialog, move them by dragging or with the keyboard alone, manage the team (people, pay, availability, time off, deactivate), copy last week, post the week and print it. Hours, labor cost, the labor percentage, coverage and warnings update at once. Posting marks the week as final and says plainly that nothing is sent to the team yet. Staff see the schedule with no pay and nothing to change. Jambo's own suggestions are not on the page yet (M5 and M6), and `/today` is still a stand-in.
- Dec 22, 2026: M3, schedule data and rules. Seven schedule tables exist with Row Level Security, and pay is in its own table that staff cannot read. The time-zone helpers and the rules for hours, labor cost, coverage and shift warnings are tested pure functions. The seed builds two posted weeks of shifts and an hourly forecast around today's date, with one planned shortage: Saturday 12 to 4 PM, one person short. No page uses any of it yet: `/schedule` is still a stand-in.
- Dec 22, 2026: M2, database, auth and tenancy. The first five tables exist with Row Level Security. Sign-in works by emailed link for existing users only, with a development-only "Sign in as demo owner" button. The seed builds two demo stores and three people. The shell shows the signed-in person and their store from the database, and the name in the top bar is a menu with Sign out. Today and Schedule are still stand-in pages.
- Dec 22, 2026: M1, design tokens and the app shell. The Jambo colors, type sizes and Inter are in place, the ten primitives exist, and the top bar, sidebar, calibration card, mobile drawer and six coming-soon pages work. The sidebar has no count badges (Shaurya's decision, see `docs/DECISIONS.md`). Store and user names are typed in. Today and Schedule are stand-in pages.
- Dec 22, 2026: M0, project setup. The Next.js app, tooling, local Supabase, README and CI workflow exist. The app is one placeholder page. No tables, no sign-in, no demo data yet.
- Dec 22, 2026: project brief written (this folder's `CLAUDE.md` and `docs/`).

## Next

1. M5: Today data and the recommendation engine.
2. M6: Today page, then the "Jambo suggests" strip and Check coverage on the Schedule page.

## Waiting on the founders

- **M4 is committed on this Mac only (13 commits).** It is not pushed until Shaurya says so. The new CI job (database and browser tests, with Supabase started on the runner) has never run: the first push is its first test, and it may need a fix.
- **Look at the Schedule header.** It became two lines after the checkpoint (title and status, then the week picker and four buttons), because the status chip no longer fitted beside the buttons. Say if you want it changed.
- **Read the Dec 26 entries in `docs/DECISIONS.md`.** The ones most worth an opinion: a week cannot be posted while a shift needs fixing; the printed week never shows cost; labor cost shows cents; a changed pay rate changes past weeks' cost too.
- **Your idea for Today (same-day suggestions, and suggestions to reassign or remove a shift)** is recorded in `docs/DECISIONS.md`. It goes beyond the Phase 1 spec, so decide when M5 is planned whether it joins Phase 1 or a later phase.
- **The 80 million rows of data for the forecasting model.** Still needed before the ML track can start: where the two folders are, where the data came from, and whether you may use it commercially. Not needed for M5 or M6.
- **Optional: install Node 26 on your Mac.** The project already uses its own Node 26 through pnpm, so nothing is blocked. Installing it only makes `npm` and `npx` work inside the folder too.
- Final bear logo and mascot art (a placeholder SVG is in `public/brand/`).
- The open questions at the end of `docs/04-phase-1.md`.

## Notes for later milestones

- **M5 (new tables):** copy the pattern in `supabase/migrations/20261222105450_tenancy.sql` and `20261222123312_schedule.sql`: RLS on, policies that call `is_store_member` or `has_store_role`, `revoke all … from anon, authenticated`, then grant back only what the policies allow. Add each new table to the tests in `tests/db/`. Seed part 3 goes in `scripts/seed/`, called from the marked place in `scripts/seed-demo.ts`, with its rows built by pure functions in `src/lib/demo/` as part 2 does.
- **The schedule rules (from M3).** Everything below is pure and tested. A page's `queries.ts` maps database rows to the shapes in `src/lib/domain/schedule-types.ts` (instants as `Date`, days as "2026-12-26", times as "10:00" or "10:00:00").
  - `src/lib/time/zoned.ts`: `zonedTimeToUtc(day, time, zone)` gives a `Date`. `utcToZoned(instant, zone)` gives `{ day, time, minutes }`. `businessDayOf(instant, zone)` gives the day. `dayBounds(day, zone)` and `weekBounds(weekStart, zone)` give `{ start, end }`. `hoursOfDay(day, from, to, zone)` gives `{ start, end, time }[]`. `snapToQuarterHour(instant)`, `minutesOfTime(time)` and `timeOfMinutes(minutes)`. In `calendar-day.ts`: `weekdayOf`, `startOfWeek(day, weekStartsOn)`, `weekDays(weekStart)`, `addDays`, `daysBetween`, `todayInTimeZone`, `isCalendarDay`.
  - `src/lib/domain/shifts.ts`: `shiftMinutes`, `paidMinutes`, `defaultBreakMinutes`, `shiftsOverlap`, `shiftDay`, `shiftWeekStart`, `shiftsOnDay`, `shiftsInWeek`, `shiftsStartingIn`.
  - `src/lib/domain/labor.ts`: `shiftCostCents(paidMinutes, rateCents)`, `averageHourlyRateCents(employees, rates)`, `weeklyPaidMinutes(shifts, weekStart, settings)` (a person with no shifts is absent, so use `?? 0`), and `summarizeLabor({ shifts, employees, rates, forecastHours, period })`. `laborPct` is unrounded, and `null` means "No forecast yet".
  - `src/lib/domain/coverage.ts`: `coverageForDay(...)` gives one `{ start, end, time, endTime, expectedTransactions, needed, scheduled, short }` per open hour. `shortfallRuns(hours)` gives every run of short hours (the chip's "Short 12–4"). `findGaps(hours)` gives the runs of 2 hours or more, which is what `suggestShifts` starts from. `coverageForWeek(...)` gives `{ day, hours, runs, gaps }` for seven days.
  - `src/lib/domain/shift-checks.ts`: `checkShift(candidate, context)` and `checkAllShifts({ shifts, employees, availability, timeOff, settings, openingHours })` give `{ errors, warnings }` with the spec's codes.
- **What M4 left ready for M5 and M6.**
  - **Reading.** `getScheduleWeek(weekParam)` in `src/features/schedule/queries.ts` reads one week as the signed-in user and returns `{ input, currency, canManage, teamTimeOff }`. `input` is a `WeekViewInput`, and `buildWeekView(input)` in `src/lib/domain/schedule-view.ts` turns it into everything the page shows (days with coverage, rows, cells, issues, summary, status). Today's staffing figures should come from the same two functions, not a second copy of the arithmetic.
  - **Who is asking.** `requireViewer()` for pages and `getViewer()` for Server Actions, in `src/lib/auth/current-store.ts`. They give the Supabase client, the role and the current store with its settings (time zone, week start, labor target, minimum staff, transactions per staff hour).
  - **Server Actions.** `createShift`, `updateShift`, `deleteShift` (`actions/shifts.ts`), `saveEmployee`, `setEmployeeActive`, `addTimeOff`, `removeTimeOff` (`actions/team.ts`), `copyLastWeek`, `postWeek` (`actions/week.ts`). All go through `asScheduler` in `actions/as-scheduler.ts` and answer `{ ok: true, ... }` or `{ ok: false, error }`. `loadCheckRows` and `loadTeamCheckRows` in `actions/check-rows.ts` load what the shift checks need.
  - **The `add_shift` applier (M5).** Approving a suggestion should do what `createShift` does with `source: 'jambo'`: build the shift, load the person's rows with `loadCheckRows`, run `checkShiftInWeek` (`src/lib/domain/shift-edit.ts`), then one insert. A blocking error means nothing is saved and the card stays, with the sentence from `shiftErrorMessage`. Undo is `deleteShift`: a draft that was never posted has no `published_at`, so the trigger does not count it as an unposted change. If approve must write the shift, the decision and the recommendation's status together, that is three tables, so make it one Postgres function called with `rpc`, like `post_schedule_week`.
  - **A Jambo shift on the grid.** `ShiftBlock` already draws `source: 'jambo'` in mustard with the bear mark (see it on `/dev/components`). Nothing creates one yet. Keep suggested times on quarter hours: the edit dialog and a drag refuse other times.
  - **Where the "Jambo suggests" strip goes (M6).** In `ScheduleBoard` (`src/features/schedule/schedule-board.tsx`), between `<CopyReport>` and the grid, fed by a new field next to `input` in the query's result (pending `add_shift` recommendations for the week, managers only, like `teamTimeOff`). After Approve, call `refresh()` as the other actions do: the new shift arrives in `input`, and the coverage chip, the totals and "Posted · 1 unposted change" follow by themselves. The Check coverage button goes in `<ScheduleActions>` in the same file, beside Copy last week.
  - **Primitives.** Select, Textarea, Field, FormError, SwatchPicker, Notice, InfoPopover and ExplainedButton are in `src/components/ui/` and on `/dev/components`. Money and time formatting are in `src/lib/money/format.ts` and `src/lib/time/format.ts`.
  - **Browser tests.** `tests/e2e/weeks.ts` gives each writing test a far-future week of its own, and `tests/e2e/schedule-page.ts` has the helpers. The suite seeds before and after. M5's decision log may never be deleted, so decide what the seed does with it before the Today tests write decisions.
- **M4 leftovers, none blocking.**
  - The manager role is covered by unit and database tests only: no demo user is a manager.
  - Not tried: Safari, Firefox, a real phone or tablet, a real printer, a real screen reader. No automated accessibility scan yet (axe arrives in M7). Every empty grid cell is its own Tab stop, so crossing the grid by keyboard takes many presses: consider arrow-key movement in M7.
  - Two managers working at the same moment: a week of only open shifts could be copied twice, and time off added between the server's check and the post could slip into a posted week. Both need a change to the database functions.
  - If the answer to "Add person" is lost and the owner presses again, the person is added twice. Fix by letting the browser choose the id when `save_employee` is next changed.
  - In `next dev` only, a click in the first instant after the page loads can open the shift dialog and see it close again (React's development double-run of effects). Not seen in normal use, and not checked on a production build.
  - A shift whose times are not on a quarter hour cannot be moved or edited without changing its times. Nothing creates such shifts today.
  - `@page` landscape applies to the whole app. Give Today its own print rules if it needs them.
  - `pnpm db:seed` resets whatever was clicked in the demo stores, and `pnpm test:e2e` runs it twice.
- **M5.** `shifts.recommendation_id` is added there, with the `recommendations` table. `suggestShifts` must skip people who would get a warning: for the Saturday shift, Aisha and Lena are ruled out only by warnings (`short_rest`, `outside_availability`), not errors. `src/lib/demo/seeded-week.test.ts` already proves Sam is the only clean pick. Decide what a seed re-run does with the decision log, which may never be deleted, and whether a suggestion for a time already past should be made (on a Saturday afternoon the shortage is partly over).
- **Before staff logins ship.** Staff who can sign in can read draft shifts, shift notes and time-off reasons. Decide whether to hide them.
- **M6 (pages that read data):** `StoreGate` in the `(app)` layout decides what people see, but it does not protect data: Next still renders the page behind it. Every page must read through a `queries.ts` function that checks the user, with RLS behind it. `getShellData()` in `src/features/shell/queries.ts` shows the pattern (`io()`, `getClaims()`, then the reads), but it returns only what the shell shows. The shared "who is signed in and which store" part is `requireViewer()` in `src/lib/auth/current-store.ts`.
- **M5 (Server Actions):** the proxy lets every form through, so each action must start by checking who is asking (`getViewer()`) and return a typed error when nobody is signed in.
- **M6:** `/today` is still a stand-in page. The sidebar link is "current" only on an exact address match (`src/features/shell/nav-link.tsx`), so change that if a page gains sub-routes. A dynamic route without `generateStaticParams` needs `<Suspense>` around the two components that call `usePathname` (`NavLink`, `MobileDrawer`).
- **M6:** after Undo is pressed in a toast with the keyboard, focus can land on the page body (this comes from sonner). Put focus back on something sensible where it matters. A toast shown while a dialog or sheet is open has not been tested.
- **Any milestone:** the ghost button's hover is faint on the cream page background, because `--surface-inset` is close to `--bg`. It is clear on cards and the top bar. A ghost button placed straight on the page needs another hover.
- **Any milestone:** in `next dev`, a signed-in user with no store makes Next log "Could not validate that a segment in your UI has instant navigation". It is harmless: the layout leaves the page out on purpose.
- **M7 (hosted Supabase):** set sign-up off, the site URL, the redirect list and the magic-link email template to match `supabase/config.jsonc`. `scripts/create-demo-user.ts` must not give its user a password. Decide whether `/auth/confirm` needs a "press to continue" step: some company mail scanners open every link in an email, which would use up a one-time link.
- **M7:** if Supabase does not answer, the proxy probably treats the visitor as signed out and sends them to `/login` before the shell's error page can show. Not tested, because it means stopping the database.
- **M7:** check that Vercel accepts the pinned Node in `package.json` (`devEngines.runtime`). It has not been tested there.
- **Later phase (notifications):** the sidebar has no count badges. Shaurya decided the mock-up's numbers are notification counts, so they wait until notifications exist.
- **Later phase (store settings):** `stores` cannot be changed through the API. A settings page needs an update policy limited to the columns an owner may change (never `is_demo` or `organization_id`).

## Log

_Add one entry per session: date, what changed, what was verified, what is next._

### Dec 26, 2026: M4, the Schedule page

**Changed.** `/schedule` is the real page. One migration adds two database functions (`post_schedule_week`, `save_employee`) and a trigger that counts deleted posted shifts. `src/lib/auth/current-store.ts` is the shared "who is signed in and which store". `src/lib/time/format.ts` and `src/lib/money/` hold display formatting. `src/lib/domain/` gained the rules the page needs (the week view, the shift form, moves, copy, posting, the print table and more), each with tests written first. `src/features/schedule/` holds the page: the grid and the phone day view, the summary strip, the shift dialog, drag and keyboard moves, the team sheet, copy last week, post to team, the warnings list and the print view, with nine Server Actions. Eight new primitives are on `/dev/components`. Three new dependencies: `@dnd-kit/core`, `react-hook-form` and `@hookform/resolvers`. CI has a second job for the database and browser tests. No command changed, except that `pnpm test:e2e` now seeds again when it finishes. The work was done by Opus subagents, one step at a time, each reviewed by the orchestrating session, which wrote the migration, the shared auth file, the CI job and the docs itself, and changed `save_employee` after review so that saving a person can never switch them back on. Choices the docs did not cover are in `docs/DECISIONS.md`.

**Verified on this Mac.** After `pnpm db:reset` from scratch and `pnpm db:types` (no change to the committed types): `pnpm lint`, `pnpm typecheck`, `pnpm test` (1,296 tests), `pnpm format:check`, `pnpm test:db` (96 tests) and `pnpm test:e2e` (62 tests: the 39 from before and 23 new) pass, and `pnpm build` succeeds. The subagent that wrote the browser tests ran the suite ten times in a row with no failure, with the machine set to India and Los Angeles time, and showed ten of its tests failing when the thing they check was broken on purpose. The acceptance points M4 covers each have a browser test: the seeded week in the right cells with the browser in Asia/Kolkata; 146.5 hours, $2,623.50 and 6.8%; Saturday "Short 12–4"; add, edit, move by drag and by keyboard, and delete, with the totals following; an overlap refused in the dialog and on a drop (and by the database, in `tests/db/schedule-rls.test.ts`); a warning and the warnings list; "Copied 22 shifts. Skipped 2: Lena is off Thursday and Friday."; posting, then "Posted · 1 unposted change" after an edit; Theo's staff view with no pay on screen or in the page's data; the print view on one landscape page; the team sheet; the phone day view. The five warning rules and the daylight-saving cases are unit tests. The orchestrator walked the page at 390, 768, 1024 and 1440 pixels in headless Chromium with the browser set to Asia/Kolkata: no sideways scroll, no console errors, and one printed page from every width. Sign-in and the shell still pass their 39 tests.

**Not verified.** The new CI job has never run, because nothing is pushed. Safari, Firefox, a real phone, a real printer and a real screen reader. The manager role in a browser. The database's own refusals reaching the screen (`23P01`, `42501`, `22023`): the app's checks always caught the problem first, so those sentences have unit tests only. A production build was built but not clicked through.

**Next.** M5, in a fresh conversation.

### Dec 22, 2026: M3, schedule data and rules

**Changed.** One migration adds `employees`, `employee_pay`, `employee_availability`, `time_off`, `shifts`, `schedule_weeks` and `demand_forecast_hourly`, four enums, and the rule that one person cannot have overlapping shifts. `src/lib/time/zoned.ts` converts between store time and UTC. `src/lib/domain/` gained the rules for shifts, labor, coverage and shift checks. Seed part 2 builds the employees, two posted weeks of shifts and the forecast from pure functions in `src/lib/demo/schedule.ts`. No dependency was added and no command changed. The work was done by five Opus subagents, each reviewed by the orchestrating session, which made two fixes of its own: the forecast refuses "not a number", and a negative break is an `invalid_range`. Choices the docs did not cover are in `docs/DECISIONS.md`.

**Verified on this Mac.** After `pnpm db:reset` from scratch and `pnpm db:types` (no change to the committed types): `pnpm lint`, `pnpm typecheck`, `pnpm test` (538 tests), `pnpm format:check`, `pnpm test:db` (68 tests) and `pnpm test:e2e` (39 tests) pass, and `pnpm build` succeeds. The time and rule tests also pass with the machine set to Los Angeles and India time. The seeded week was checked three ways that agree: by hand (146.5 hours, $2,623.50, 6.8356% of a $38,380 forecast), by the rules in `seeded-week.test.ts` for six seed days, and by a SQL query on the real database. The same query found exactly four short hours in the two scheduled weeks: Saturday 12, 1, 2 and 3 PM, one person each. An overlapping shift written with SQL was refused. Loosening three access rules on purpose made 8 database tests fail, and the database was then rebuilt. Running the seed twice left identical rows in all seven tables. The browser tests signed in as the demo owner and read Northside Shoes and Maya from the shell.

**Not verified.** The real database was only ever seeded on a Tuesday: other seed days, Sundays and the daylight-saving weeks are covered by unit tests on the row builders. A seed re-run on a later date is not tested (a throwaway shift and employee being cleared is the nearest check). An owner adding an employee, pay or a posted week through the API, and the manager role, are covered only by SQL run in a rolled-back transaction, not by `pnpm test:db`. No browser other than headless Chromium. Nothing is pushed, so CI has not run on M3.

**Next.** M4, in a fresh conversation.

### Dec 22, 2026: M2, database, auth and tenancy

**Changed.** One migration adds `organizations`, `stores`, `profiles`, `memberships` and `store_hours`, the `store_role` enum, the two access helpers, the `updated_at` trigger and a trigger that gives every new login a profile. All five tables have RLS, and only `store_hours` can be changed through the API. Sign-in is by emailed link for existing users (`/login`, `/auth/confirm`, `src/proxy.ts`), with public sign-up off and a development-only demo button. `scripts/seed-demo.ts` builds Northside Shoes with Maya, and Lakeshore Outfitters with Noor and Theo, and refuses any database that is not local. The shell reads the real store, user and calibration day, and the user's name is a menu with Sign out. Three new dependencies: `@supabase/supabase-js`, `@supabase/ssr` and `zod`. New command: `pnpm test:db`. Choices the docs did not cover are in `docs/DECISIONS.md`.

**Verified on this Mac.** After `pnpm db:reset` from scratch and `pnpm db:types` (the types file did not change): `pnpm lint`, `pnpm typecheck`, `pnpm test` (151 tests), `pnpm format:check`, `pnpm test:db` (24 tests) and `pnpm test:e2e` (39 tests) pass, and `pnpm build` succeeds with every app page partially prerendered. A separate walkthrough in headless Chromium confirmed: signed-out `/today` lands on `/login`; the demo button opens Today showing Northside Shoes and Maya Okonkwo; a link read from the local inbox signs in; an unknown address gets the same message, no email and no access; Sign out works by mouse and keyboard at 1440px and 390px; Noor sees only Lakeshore and no calibration card. The seed refused a hosted address without making a network call. The calibration card was checked on day 7 (shown) and day 8 (hidden), and the no-store screen was checked by removing a membership, then restoring it with the seed. Screenshots of `/login` and the shell at 1440px and 390px were compared with the design system.

**Not verified.** Safari, Firefox, a real phone and a real screen reader (everything ran in headless Chromium). A hosted Supabase project and real email (none exists yet). What the app shows when Supabase is stopped. The hourly email limit, which only has a unit test.

**Pushed.** M1 and M2 are on GitHub (`shaurmittal/jambo`, private, branch `main`). The CI workflow passed there: lint, typecheck and the unit tests. `pnpm test:db` and the browser tests are not in CI until M4.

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
