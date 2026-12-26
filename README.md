# Jambo

Jambo is the "unofficial manager" for independent shoe and apparel stores in the US and Canada. It is designed to connect to the store's point of sale, remember every item, size and sale, capture what customers asked for and couldn't buy, and give the owner a short list of decisions each morning, with reasons for and against. Nothing happens until the owner approves.

**Where the project is today:** the database has its tenancy tables (businesses, stores, people and opening hours) and its schedule tables (employees, pay, availability, time off, shifts, posted weeks and the hourly forecast), each locked down so one store can never see another's rows. The **Schedule** page works: an owner can build a week of shifts (add, edit, delete, drag or move with the keyboard), manage the team, copy last week, post the week and print it, with hours, labor cost and coverage worked out by tested functions. Posting marks the week as final and does not message anyone yet. Sign-in works with an emailed link, for existing users only. The app shell (top bar, sidebar, mobile menu) shows the signed-in person and their store from the database. Today is still a stand-in page, and every other sidebar link opens a "Coming soon" page. All data is demo data, built by `pnpm db:seed`. While `pnpm dev` is running, `/dev/components` shows every button, chip and card. `docs/STATUS.md` has the latest progress.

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

6. Build the tables and the demo data. This **erases** the local database first, which is what you want on a new setup.

   ```bash
   pnpm db:reset
   ```

   It ends with "Demo data is ready" and lists two made-up stores, three made-up people who can sign in, and each store's employees, shifts and forecast hours.

7. Start the app and open [http://localhost:3000](http://localhost:3000). Use `localhost`, not `127.0.0.1`: the sign-in email links to `localhost`, and a browser treats the two as different sites.

   ```bash
   pnpm dev
   ```

   Press Ctrl+C to stop it. Run `pnpm db:stop` when you are done with the database.

## Signing in locally

You land on the sign-in page. There is no sign-up: only people the seed created can get in. There are two ways.

- **The quick way.** Press **Sign in as demo owner**. You are now Maya Okonkwo, owner of the demo store Northside Shoes. This button only exists on your own computer. It is not in the deployed app.
- **The real way, with an emailed link.** Type `maya.okonkwo@example.com` and press **Email me a sign-in link**. No real email is sent. Open the local inbox at [http://127.0.0.1:54324](http://127.0.0.1:54324), open the newest message and press its button. Each link works once.

To sign out, press your name at the top right, then **Sign out**.

The seed creates these people. All are fictional.

| Person       | Email                      | Store                | Role  |
| ------------ | -------------------------- | -------------------- | ----- |
| Maya Okonkwo | `maya.okonkwo@example.com` | Northside Shoes      | Owner |
| Noor Haddad  | `noor.haddad@example.com`  | Lakeshore Outfitters | Owner |
| Theo Park    | `theo.park@example.com`    | Lakeshore Outfitters | Staff |

Lakeshore Outfitters exists so the tests can prove that one store's people cannot see another store's data. Sign in as Noor with an emailed link to see it for yourself: she sees her store and nothing of Northside.

If sign-in says the demo owner does not exist, or the data looks wrong, run `pnpm db:seed`. It puts the two demo stores back to how they started, with the schedule built around today's date, so anything you changed in a demo store is lost. It never deletes a user, and it touches nothing outside the demo stores. An address the seed did not create gets the same "a link is on its way" message as a real one, and no email. That is on purpose, so the page never reveals who has an account.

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
| `pnpm test:db`      | Tests the database's access rules: signs in as people from two stores and checks they cannot see each other's rows (the database must be running and seeded)    |
| `pnpm test:e2e`     | Opens the app in a real browser and tests it. Needs the one-time step below and the database running. It runs `pnpm db:seed` before and after                   |
| `pnpm format`       | Tidies the formatting of every file                                                                                                                             |
| `pnpm format:check` | Checks the formatting without changing anything                                                                                                                 |
| `pnpm db:start`     | Starts the local database (Docker must be running)                                                                                                              |
| `pnpm db:stop`      | Stops the local database and keeps its data                                                                                                                     |
| `pnpm db:reset`     | **Erases** the local database, rebuilds it from `supabase/migrations/`, then runs `pnpm db:seed`                                                                |
| `pnpm db:seed`      | Builds the demo stores and people, and resets their schedules around today's date. Safe to run at any time. It refuses anything but the local database          |
| `pnpm db:types`     | Updates the TypeScript types to match the local database. Start the database first: if it is not running, the command fails and leaves the types file as it was |

Before the first `pnpm test:e2e`, download the test browser once:

```bash
pnpm exec playwright install chromium
```

**Use `pnpm`, not `npm` or `npx`, inside this folder.** The project requires Node 26 and pnpm fetches it for you. `npm` and `npx` use whatever Node is on your computer, so they stop with an `EBADDEVENGINES` error if it is a different version. Where a guide says `npx something`, use `pnpm exec something` if the tool is already in the project, or `pnpm dlx something` if it is not.

## Where to read more

- `docs/00-start-here.md`: read this first. It explains what every document is for.
- `docs/STATUS.md`: what is done, what is in progress and what is next.
