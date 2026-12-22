# Status

Claude Code updates this file at the end of every session. Keep it short: newest entry at the top of the log, and the three lists below always current.

## Now

- **Phase:** 1 (web app: Today and Schedule)
- **Milestone:** M1, design tokens and the app shell. Done. M2 (database, auth and tenancy) is next and not started.
- **ML track:** ML-0 not started.

## Done

- Dec 22, 2026: M1, design tokens and the app shell. The Jambo colors, type sizes and Inter are in place, the ten primitives exist, and the top bar, sidebar, calibration card, mobile drawer and six coming-soon pages work. The sidebar has no count badges (Shaurya's decision, see `docs/DECISIONS.md`). Store and user names are typed in. Today and Schedule are stand-in pages.
- Dec 22, 2026: M0, project setup. The Next.js app, tooling, local Supabase, README and CI workflow exist. The app is one placeholder page. No tables, no sign-in, no demo data yet.
- Dec 22, 2026: project brief written (this folder's `CLAUDE.md` and `docs/`).

## Next

1. M2: database, auth and tenancy.
2. M3: schedule data and rules.

## Waiting on the founders

- **Look at the shell.** Run `pnpm dev`, open http://localhost:3000 and http://localhost:3000/dev/components, and say if anything looks wrong before M2 builds on it.
- **Push to GitHub.** The commits are local only. Create the empty private `jambo` repository, then run `git remote add origin <address>` and `git push -u origin main`. The CI workflow has never run, so check the Actions tab after the first push.
- **Optional: install Node 26 on your Mac.** The project already uses its own Node 26 through pnpm, so nothing is blocked. Installing it only makes `npm` and `npx` work inside the folder too.
- Final bear logo and mascot art (a placeholder SVG is in `public/brand/`).
- The open questions at the end of `docs/04-phase-1.md`.

## Notes for later milestones

- **M2:** the shell's data comes from `src/features/shell/placeholder-data.ts`, imported only by `src/app/(app)/layout.tsx`. Replace the store, user and calibration there with real reads. That layout is static today. Once it reads cookies or the database, the parts that read them must sit inside `<Suspense>` (Cache Components is on), so read the Next.js docs on it first.
- **M2:** the user's name and initials in the top bar are plain text. Sign out needs a real menu there.
- **M2:** `/` redirects to `/today` in `next.config.ts`. Check it still fits once `src/proxy.ts` sends signed-out users to `/login`.
- **M4 and M6:** `/today` and `/schedule` are stand-in pages. The sidebar link is "current" only on an exact address match (`src/features/shell/nav-link.tsx`), so change that if a page gains sub-routes. A dynamic route without `generateStaticParams` needs `<Suspense>` around the two components that call `usePathname` (`NavLink`, `MobileDrawer`).
- **M4 and M6:** after Undo is pressed in a toast with the keyboard, focus can land on the page body (this comes from sonner). Put focus back on something sensible where it matters. A toast shown while a dialog or sheet is open has not been tested.
- **Any milestone:** the ghost button's hover is faint on the cream page background, because `--surface-inset` is close to `--bg`. It is clear on cards and the top bar. A ghost button placed straight on the page needs another hover.
- **Later phase (notifications):** the sidebar has no count badges. Shaurya decided the mock-up's numbers are notification counts, so they wait until notifications exist.
- **M2:** in `supabase/config.jsonc`, `auth.enable_signup` is still `true` (the spec wants existing users only) and `additional_redirect_urls` still has the default `https://127.0.0.1:3000`. New tables in `public` are reachable through the API as soon as they exist, so each table's RLS policies go in the same migration as the table. Delete `supabase/migrations/.gitkeep` when the first real migration is added.
- **M7:** check that Vercel accepts the pinned Node in `package.json` (`devEngines.runtime`). It has not been tested there.

## Log

_Add one entry per session: date, what changed, what was verified, what is next._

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
