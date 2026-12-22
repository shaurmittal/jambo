# Status

Claude Code updates this file at the end of every session. Keep it short: newest entry at the top of the log, and the three lists below always current.

## Now

- **Phase:** 1 (web app: Today and Schedule)
- **Milestone:** M0, project setup. Done. M1 (design tokens and the app shell) is next and not started.
- **ML track:** ML-0 not started.

## Done

- Dec 22, 2026: M0, project setup. The Next.js app, tooling, local Supabase, README and CI workflow exist. The app is one placeholder page. No tables, no sign-in, no demo data yet.
- Dec 22, 2026: project brief written (this folder's `CLAUDE.md` and `docs/`).

## Next

1. M1: design tokens and the app shell.
2. M2: database, auth and tenancy.

## Waiting on the founders

- **Push to GitHub.** The first commit is local only. Create the empty private `jambo` repository, then run `git remote add origin <address>` and `git push -u origin main`. The CI workflow has never run, so check the Actions tab after the first push.
- **Optional: install Node 26 on your Mac.** The project already uses its own Node 26 through pnpm, so nothing is blocked. Installing it only makes `npm` and `npx` work inside the folder too.
- Final bear logo and mascot art (a placeholder SVG is in `public/brand/`).
- The open questions at the end of `docs/04-phase-1.md`.

## Notes for later milestones

- **M1:** shadcn's init left its default grey theme and the Geist font in `src/app/globals.css` and `src/app/layout.tsx`. M1 replaces both with the Jambo tokens and Inter. The layout's font variable must be named `--font-sans`, because the shadcn theme reads that name. No shadcn components are installed yet.
- **M1 onwards:** Cache Components is on. Read the Next.js docs on it before the first page that reads cookies or the database.
- **M2:** in `supabase/config.jsonc`, `auth.enable_signup` is still `true` (the spec wants existing users only) and `additional_redirect_urls` still has the default `https://127.0.0.1:3000`. New tables in `public` are reachable through the API as soon as they exist, so each table's RLS policies go in the same migration as the table. Delete `supabase/migrations/.gitkeep` when the first real migration is added.
- **M7:** check that Vercel accepts the pinned Node in `package.json` (`devEngines.runtime`). It has not been tested there.

## Log

_Add one entry per session: date, what changed, what was verified, what is next._

### Dec 22, 2026: M0, project setup

**Changed.** Scaffolded Next.js 16.5.3 (App Router, `src/`, TypeScript 6.0.3 strict, Tailwind 4.3.5, ESLint 10) at the repo root. Added Prettier, shadcn/ui on Base UI, Vitest with two sample tests, Playwright with one smoke test, the Supabase CLI 3.7.0 with `supabase init`, the `db:*` scripts, `.env.example`, `.gitignore`, `README.md` and a GitHub Actions workflow (lint, typecheck, unit tests). Node 26.15.1 is pinned through pnpm. Choices that differ from the brief are in `docs/DECISIONS.md`.

**Verified on this Mac.** `pnpm lint`, `pnpm typecheck`, `pnpm test` (2 tests), `pnpm format:check`, `pnpm test:e2e` (1 test, which starts `pnpm dev` and loads the page) and `pnpm build` all pass. `pnpm db:start`, `pnpm db:reset`, `pnpm db:types` and `pnpm db:stop` all work against Docker. Install, lint, typecheck and unit tests also pass from a clean copy of the repo with no `node_modules`.

**Not verified.** The CI workflow has not run on GitHub (nothing is pushed), and nothing was tested on Linux or Vercel.

**Next.** M1, in a fresh conversation.
