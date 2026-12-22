# Jambo

Jambo is the "unofficial manager" for independent shoe and apparel stores in the US and Canada. It is designed to connect to the store's point of sale, remember every item, size and sale, capture what customers asked for and couldn't buy, and give the owner a short list of decisions each morning, with reasons for and against. Nothing happens until the owner approves.

**Where the project is today:** the app shell (top bar, sidebar, mobile menu) and the design system are built. Today and Schedule are stand-in pages, and every other sidebar link opens a "Coming soon" page. The store and user names are typed in. There are no database tables, no sign-in and no demo data yet. While `pnpm dev` is running, `/dev/components` shows every button, chip and card. `docs/STATUS.md` has the latest progress.

## What you need first

- **Git.**
- **Node.js 20 or newer**, from [nodejs.org](https://nodejs.org). Any recent version is fine: the project downloads its own copy of Node 26 and uses that for every `pnpm` command.
- **pnpm 10**, the tool that installs packages and runs commands: `npm install -g pnpm@10` (run this outside the project folder).
- **Docker Desktop** (or OrbStack), installed and **running**. The local database runs inside it.

You do not need to install the Supabase command line tool. It comes with the project.

## First-time setup

1. Get the code. Copy the repository address from GitHub's green "Code" button.

   ```bash
   git clone <repository address> jambo
   cd jambo
   ```

2. Install the packages.

   ```bash
   pnpm install
   ```

3. Start the local database. The first time, this downloads several gigabytes, so it can take a while.

   ```bash
   pnpm db:start
   ```

4. Create your settings file.

   ```bash
   cp .env.example .env.local
   ```

5. Print the local database's address and keys.

   ```bash
   pnpm exec supabase status -o env
   ```

   Open `.env.local` and copy three of the printed values into it:

   | Printed name      | Goes into `.env.local` as              |
   | ----------------- | -------------------------------------- |
   | `API_URL`         | `NEXT_PUBLIC_SUPABASE_URL`             |
   | `PUBLISHABLE_KEY` | `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` |
   | `SECRET_KEY`      | `SUPABASE_SECRET_KEY`                  |

   These keys only work on your own computer. `.env.local` is never committed to Git.

6. Start the app and open [http://localhost:3000](http://localhost:3000).

   ```bash
   pnpm dev
   ```

   Press Ctrl+C to stop it. Run `pnpm db:stop` when you are done with the database.

## Commands

| Command             | What it does                                                                                                                                                    |
| ------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `pnpm dev`          | Runs the app at http://localhost:3000 and reloads as you edit                                                                                                   |
| `pnpm build`        | Builds the production version of the app                                                                                                                        |
| `pnpm start`        | Runs the production version (run `pnpm build` first)                                                                                                            |
| `pnpm lint`         | Checks the code for common mistakes                                                                                                                             |
| `pnpm typecheck`    | Checks the TypeScript types                                                                                                                                     |
| `pnpm test`         | Runs the unit tests once                                                                                                                                        |
| `pnpm test:watch`   | Runs the unit tests again each time you save a file                                                                                                             |
| `pnpm test:e2e`     | Opens the app in a real browser and tests it (needs the one-time step below)                                                                                    |
| `pnpm format`       | Tidies the formatting of every file                                                                                                                             |
| `pnpm format:check` | Checks the formatting without changing anything                                                                                                                 |
| `pnpm db:start`     | Starts the local database (Docker must be running)                                                                                                              |
| `pnpm db:stop`      | Stops the local database and keeps its data                                                                                                                     |
| `pnpm db:reset`     | **Erases** the local database, rebuilds it from `supabase/migrations/`, then runs the seed step                                                                 |
| `pnpm db:seed`      | Will fill the database with a demo store. For now it only prints a message                                                                                      |
| `pnpm db:types`     | Updates the TypeScript types to match the local database. Start the database first: if it is not running, the command fails and leaves the types file as it was |

Before the first `pnpm test:e2e`, download the test browser once:

```bash
pnpm exec playwright install chromium
```

**Use `pnpm`, not `npm` or `npx`, inside this folder.** The project requires Node 26 and pnpm fetches it for you. `npm` and `npx` use whatever Node is on your computer, so they stop with an `EBADDEVENGINES` error if it is a different version. Where a guide says `npx something`, use `pnpm exec something` if the tool is already in the project, or `pnpm dlx something` if it is not.

## Where to read more

- `docs/00-start-here.md`: read this first. It explains what every document is for.
- `docs/STATUS.md`: what is done, what is in progress and what is next.
