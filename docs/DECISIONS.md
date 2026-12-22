# Decisions

A short record of choices and the reasons for them. Add an entry whenever you choose something the specs do not cover, or change something they say. Newest at the bottom. Format: date, decision, why, who decided.

| Date | Decision | Why | Who |
| --- | --- | --- | --- |
| Dec 20, 2026 | The working name is Jambo. | Chosen by the founders after a naming search. | Founders |
| Dec 20, 2026 | Palette: cream `#F2EDE5`, brown `#8E5634`, mustard `#E0A93C`, lilac `#D3C0D8`, near-black `#1C1A18`. | Shaurya's palette. Mustard and lilac are fills only, because they fail contrast as text. | Shaurya |
| Dec 22, 2026 | The logo is a bear. | Founders' choice. A placeholder SVG stands in until final art exists. | Shaurya |
| Dec 22, 2026 | Phase 1 is the web app with only Today and Schedule. | Founders' choice. | Shaurya |
| Dec 22, 2026 | AI split: Jambo's own ML models for retail decisions, frontier models for hard reasoning, open-weight models for customizable language tasks. | The founders want their own models to be the moat. Language models never produce numbers. | Shaurya, with Claude |
| Dec 22, 2026 | One Next.js app with Supabase, no ORM, SQL migrations. | Fewest moving parts for a two-person team. RLS applies to every query. | Claude (proposed) |
| Dec 22, 2026 | Phase 1 runs on seeded demo data, always labelled as demo. Reorder and markdown approvals record the decision and say plainly that nothing was sent. | The product must never claim to have done something it has not. | Claude (proposed) |
| Dec 22, 2026 | Primary buttons are black and brown is the accent, following the Today mock-up. The orange-red in the Ask Jambo mock-up is not used. | It is not in the palette. Open question for the founders. | Claude (proposed) |
| Dec 22, 2026 | Staffing suggestions in Phase 1 come from a simple rule (sales per staff member per hour), not a model. | A model needs store data that does not exist yet. The rule is transparent and is replaced in ML-4. | Claude (proposed) |
| Dec 22, 2026 | Sign-in is by magic link and for existing users only in Phase 1. | No passwords to manage, and no public sign-up until onboarding exists. | Claude (proposed) |
| Dec 22, 2026 | Node 26 (the current LTS) is pinned in `package.json` under `devEngines.runtime`, and pnpm downloads it. `.nvmrc` says 26 for CI. | The test tooling (jsdom 31) does not run on the Node 22.14 that was installed. Pinning means every machine and CI use the same Node without anyone installing it. The cost: `npm` and `npx` refuse to run inside the repo on other Node versions, so use `pnpm exec` and `pnpm dlx`. Not yet tested on Vercel (M7). | Claude (Shaurya said to pick what works best) |
| Dec 22, 2026 | TypeScript is 6.0.3, not the newest 7.1. | `typescript-eslint` supports TypeScript below 6.1 only. Upgrade when the linter supports 7. | Claude |
| Dec 22, 2026 | shadcn/ui uses Base UI primitives (style `base-nova`), not Radix. | Base UI has been shadcn's default since July 2026, so its docs and new components assume it. | Claude (Shaurya said to pick what works best) |
| Dec 22, 2026 | The Supabase CLI is a project dev dependency, and its config stays in the CLI 3 default format, `supabase/config.jsonc` (the brief said `config.toml`). | The version is pinned for everyone and nobody installs it by hand. Following the CLI's default avoids a conversion step. | Claude (Shaurya said to pick what works best) |
| Dec 22, 2026 | Next.js Cache Components stays on, as the scaffolder sets it. | It is the Next 16.5 default and fits the "wrap slow sections in Suspense" approach in the architecture doc. Pages that read per-request data must use `<Suspense>`. | Claude |
| Dec 22, 2026 | Next.js is told not to generate `AGENTS.md` (`agentRules: false` and `experimental.agentUpgrade: false` in `next.config.ts`). | The repo's agent instructions live in `CLAUDE.md`. Side effect: Next's own upgrade reminders are off too. | Claude |
| Dec 22, 2026 | `pnpm db:seed` is a placeholder that prints a message until M2, and Supabase's SQL seeding is switched off in the config. | The seed is a TypeScript script (`scripts/seed-demo.ts`) that needs tables which do not exist yet. It must not pretend to seed. | Claude |
| Dec 22, 2026 | `pnpm typecheck` runs `next typegen` before `tsc`, and `pnpm test` runs Vitest once (`pnpm test:watch` watches). Vitest defaults to the `node` environment. | The Next docs recommend `typegen` so route types exist on a fresh clone. CI needs tests that exit. Most tests are pure logic and run faster without a simulated browser. | Claude |

Entries marked "Claude (proposed)" are defaults from the brief. The founders can overturn any of them.
