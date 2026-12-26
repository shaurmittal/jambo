# Start here

This page is for Shaurya. It explains what is in this folder, how to set up, and what to type into Claude Code to begin.

## What you have

| File | What it is | Who reads it |
| --- | --- | --- |
| `CLAUDE.md` | The short brief Claude Code loads automatically at the start of every session: what Jambo is, the current phase, the stack, the rules. | Claude Code, every session |
| `.claude/rules/` | Extra rules that load only when Claude works on matching files (frontend, database, ML). | Claude Code, when relevant |
| `docs/01-product.md` | What Jambo is, who it is for, the principles, the glossary. | Claude, when it needs the why |
| `docs/02-design-system.md` | Colors, type, components, the bear, and the mistakes in the mock-ups to avoid. | Claude, before any UI work |
| `docs/03-architecture.md` | The stack, folders, database tables, security, and where the AI sits. | Claude, before data or structure work |
| `docs/04-phase-1.md` | The full spec for Phase 1: Today and Schedule, with rules, acceptance criteria and milestones M0 to M8. | Claude, all through Phase 1 |
| `docs/05-roadmap.md` | Phases 2 to 9, the store track, and notes for the YC application. | You, and Claude when planning |
| `docs/06-ml-plan.md` | How Jambo's own models get built, from practice data to production. | You, and Claude when working in `ml/` |
| `docs/STATUS.md` | A running log: done, in progress, next. Claude updates it at the end of each session. | Both |
| `docs/DECISIONS.md` | Choices made along the way, with reasons. | Both |
| `docs/design/` | Your two reference images. | Claude, before any UI work |
| `public/brand/jambo-bear.svg` | A placeholder bear logo. Replace it with final art when you have it. | The app |

Why several files and not one big one: Claude Code reads all of `CLAUDE.md` at the start of every session, and its own documentation recommends keeping that file under about 200 lines, because longer files are followed less reliably. So `CLAUDE.md` holds the rules and a map, and the detail sits in documents Claude opens when the task needs them.

## Set up your computer (once)

Install these:

1. **Node.js**, the current LTS version, and **pnpm** (`npm install -g pnpm`).
2. **Git**, and a **GitHub** account with a new empty private repository called `jambo`.
3. **Docker Desktop.** The local database runs in it.
4. **Supabase CLI:** nothing to install. Since Milestone 0 it comes with the project and runs as `pnpm exec supabase`.
5. **VS Code** with the **Claude Code** extension, signed in.
6. Later, for the model work: **uv** (docs.astral.sh/uv), which installs and manages Python.

Then:

1. Unzip this pack into a new folder called `jambo`.
2. Open that folder in VS Code.
3. Open Claude Code in it and paste the first prompt below.

You will also need free accounts on **Supabase** and **Vercel** when you reach Milestone 7 (deploying). You do not need them to start.

## Working with Claude Code

- **One milestone at a time.** Phase 1 has milestones M0 to M8. Start a fresh conversation (`/clear`) for each, so Claude's context is not full of the previous one.
- **Plan first.** For each milestone, ask for a plan before code (the prompts below do this). Read the plan. If something looks off or you do not understand it, ask. Then say go.
- **Look at the result yourself.** Open the app in the browser after each piece. Compare with the reference image. Tell Claude what looks wrong, with a screenshot if you can.
- **Commit after each working step,** and push to GitHub. If something breaks, you can go back.
- **Keep the documents alive.** When you change your mind about the product, edit the spec (or ask Claude to) before the code. The spec is the source of truth, and `CLAUDE.md` should be corrected whenever Claude gets something wrong twice.
- **Ask Claude to explain.** You are learning this stack as you build. "Explain what you just did and why, simply" is always a fair request.

## The prompts

### First session: Milestone 0

```
Read CLAUDE.md, docs/00-start-here.md and docs/04-phase-1.md.

We are starting Phase 1 at Milestone 0 (project setup). Before writing anything:
1. Check the current stable versions of Next.js, Tailwind, shadcn/ui and the Supabase packages, and read their current setup docs.
2. Tell me anything on my machine you need that is missing (run version checks for node, pnpm, git, docker and supabase).
3. Give me a short plan for M0.

Wait for my go-ahead, then do M0. When it is done, run lint, typecheck and tests, update docs/STATUS.md, and tell me what you did and what I should check.
```

### Each later milestone

```
Read docs/STATUS.md and the section for Milestone <N> in docs/04-phase-1.md, plus any docs it points to.
Give me a short plan for this milestone: the steps, the files you will touch, and anything in the spec that is unclear or that you would do differently.
Wait for my go-ahead. Then build it step by step, running the checks as you go.
When it is done, walk me through how to see it working, list which acceptance criteria now pass, and update docs/STATUS.md.
```

For UI milestones (M1, M4, M6) add:

```
Before building, look at docs/design/today-reference.jpg and read docs/02-design-system.md, including the list of mistakes not to copy.
After building, take a screenshot of the page at 1440px wide and compare it with the reference. List the differences and fix the ones that matter.
```

### Starting the model work (any time, in parallel)

```
Read docs/06-ml-plan.md and .claude/rules/ml.md.
We are starting ML-0. I am new to machine learning, so explain each step simply as we go.
Plan the first session: set up the ml/ project with uv, and get the M5 dataset loaded for one store and one department. Tell me what I need to download and from where, and what its terms of use say.
Wait for my go-ahead.
```

### When you want a review

```
Review everything changed since the last commit against CLAUDE.md and the Phase 1 spec.
Look for: rules broken, acceptance criteria not really met, missing tests, anything shown to the user that is not true.
List the problems, most serious first. Do not fix anything yet.
```

### Starting a new phase

```
Read docs/05-roadmap.md and docs/04-phase-1.md.
Phase 1 is complete. Draft docs/phases/phase-2.md in the same shape as the Phase 1 spec.
Ask me the questions you need answered first. Do not write code.
```

## If something goes wrong

- **Claude seems to have forgotten a rule.** Point at it ("CLAUDE.md says money is stored in cents"). If it happens twice, ask Claude to make the rule clearer in `CLAUDE.md`.
- **The app will not start.** Paste the full error into Claude Code and ask it to find the cause before changing anything.
- **You are not sure a change is right.** Use the review prompt above, or ask "what could go wrong with this?"
- **The demo data looks stale** (calibration finished, recommendations gone). Run `pnpm db:seed` to rebuild it around today's date.
