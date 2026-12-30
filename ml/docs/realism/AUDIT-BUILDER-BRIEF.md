# Brief for the fourth session: the inventory audit

**Not to be mixed up with `ml/docs/audit-session-brief.md`,** which is Shaurya's audit of the simulated data. This one is about the stock of real stores. Its folders are called `inventory_report` for that reason.

Written on 28 Dec 2026 by the checks lane (Ishnoor + Claude Code), on Ishnoor's instruction. **Ishnoor said yes to starting this code in `ml/` in Python. Shaurya has not answered yet** (`docs/STATUS.md`, "Waiting on the founders"). Work on your own branch, and merge nothing until Shaurya agrees.

## Your job in one sentence

A founder runs one command on the files a shoe or clothing store exported, and gets a short report the owner can trust: where money is stuck, what keeps running out, what that probably cost, and what to reorder or mark down.

The other three sessions build and check a simulator. You build the first thing a real owner sees. Being right and saying what you do not know matter more than the number of findings.

## Read first, in this order

1. `CLAUDE.md` and `.claude/rules/ml.md`
2. `docs/05-roadmap.md`, "The shortest path to a founder-run inventory audit in January 2027" and "Phase 2"
3. `docs/06-ml-plan.md`, "Store data" and "ML-1"
4. The top of `ml/docs/realism/HANDOFF.md`: what each session is doing, and who takes over when one runs out of usage

Where this brief and those documents differ, the documents win. Say so in your handoff.

## Where you work

- **Branch:** `ishnoor/inventory-report`, made from `origin/shaurya/simulation`, in a folder of its own next to the others.
- **The only paths you edit:** `ml/src/jambo_ml/inventory_report/`, `ml/tests/inventory_report/` and `ml/docs/inventory_report/`. All three are new.
- **You may import, and never edit:** `jambo_ml.models.baselines`, `jambo_ml.backtest`, `jambo_ml.metrics`, and in tests `jambo_ml.simulate`. The audit itself never imports the simulator.
- If you need a change anywhere else, or a new dependency, ask for it in your handoff and go on with something else.
- Never push to `main` or to another session's branch. Never force-push, reset, stash or clean.

## Rules that are never broken

1. **You never open a real store's file.** What an AI session reads goes to an outside company, and the plan forbids that. You work on made-up files only. A founder runs the command on real files, on their own laptop.
2. **So the tool must be safe to paste from.** Its error messages and its data check show column names, counts and row numbers. They never show a value from a row: no item names, prices or people.
3. **Names, phone numbers, emails and addresses of customers are dropped when a file is read,** before anything is saved. Test it.
4. **No store data and no report made from it goes into git.** Real files live in `ml/data/stores/` and reports next to them. Git ignores that folder.
5. **Nothing is trained or kept.** Use only methods the plan calls "fixed" or "fitted on the spot". Never combine two stores.
6. **Code works out every number.** No language model writes a figure or the reason for one. The sentences in the report are templates that code fills in.
7. **Money is whole cents.** One currency per store. A day is the store's own local day.
8. **Every finding shows its evidence, how sure it is, and at least one reason against acting on it.** Jambo proposes and the owner decides.
9. **What is missing switches off what needs it, in plain words.** For example: "No cost prices, so we cannot show the money tied up in stock." Never fill a gap with a guess.
10. **VN2 and the LemeBase bundle stay closed.** Do not download, open or read about them. The Mendeley set is on Shaurya's laptop: ask for a run there.

## What the report holds

Two or three pages, one HTML file that opens without the internet and prints well. In this order:

1. **What we could and could not see:** the dates covered, what was missing, and what that switched off
2. **The three to five things most worth doing,** each with its money, its reason, a reason against, and how sure we are. Fewer when fewer are worth it. "Nothing worth doing here" is a valid result
3. **Money stuck:** dead and slow stock, and what it cost
4. **Broken size runs:** styles whose wanted sizes are gone while the others sit there
5. **Requests the store could not fill while an item was out,** marked as an estimate
6. **What to reorder,** and how many
7. **Markdowns:** what each would have to sell to pay for itself
8. **Expected weekly demand per style,** as a range, with how the method did on the store's own hidden weeks

## Definitions to start from

The founders have not approved these. Keep each limit in one settings file, print the ones used in the report, and list them in your first handoff for the founders to confirm.

| Word | Start with |
| --- | --- |
| Too new to judge | First received less than 60 days ago. Never called dead or slow |
| Dead | In stock, not too new, and no sale in the last 180 days on which it was in stock |
| Slow | In stock, not dead, and at the last 90 days' rate it takes over 180 days to sell |
| Money tied up | Units on hand times what each cost. Never the selling price |
| Usual rate | Units sold divided by the days the item was **in stock**, not by all days |
| Unfilled requests | Usual rate times the days out of stock, by the rule in [`LOST-SALES.md`](LOST-SALES.md). Never called "lost sales". Only with stock history or receipts |
| Broken size run | A size that sells is out, while other sizes of the same style and colour are in stock |

**The rule was tested against what shoppers in the simulator really wanted.** Read [`LOST-SALES.md`](LOST-SALES.md) before you build it. The simple sum finds about half of the unfilled requests. Counting by the hour and with a nearby rate finds about 70%. How many of them were lost sales cannot be seen in a store's records, because many shoppers take something else.

**A seasonal item is not dead because it is out of season.** Sandals in January need the same weeks of last year. Without a year of history, say that the season cannot be judged.

## Worked by hand: make these your first tests

1. **Dead.** 12 pairs on hand, cost $40.00, received 260 days ago, always in stock, last sale 200 days ago. Dead. Tied up: 12 x $40 = **$480.00**.
2. **Too new.** 12 pairs, received 10 days ago, no sales. Neither dead nor slow.
3. **Unfilled requests, by the simple rule.** Over 28 days in stock on 20 and out on 8, with 10 sold. Usual rate 10 / 20 = 0.5 a day. Unfilled: 0.5 x 8 = **4 units**. At a price of $60 and a cost of $35 that is up to $240 of sales and **up to $100 of margin**. Dividing by 28 days would give 2.9 units, which is wrong.
4. **The same item without stock history.** No estimate, and the report says why.
5. **Reorder.** 5 a week expected, 3 weeks to arrive, 1 week until the next order, 3 kept as safety, 6 on hand, 4 already on order. 5 x 4 + 3 - 6 - 4 = **13**. In packs of 6 that is **18**, and the report shows both numbers.
6. **Markdown on an item that can be bought again.** Price $100, cost $60, 25% off. Margin falls from $40 to $15, so it must sell 40 / 15 = 2.67 times as many. Where 10 would have sold, **27** are needed.
7. **Markdown on dead stock.** The cost is already spent, so the test above does not apply. Compare the cash a markdown brings in with the cash from waiting, and say which one you compared.
8. **A return.** 10 sold and 2 returned to the shelf is 8 net. Returns never make a sale count negative on a day without sales.

Add your own for negative stock, two items with one code, a missing week, a size typed two ways ("10.5" and "10 1/2"), refunds without a sale, and a file that holds two currencies.

## Build it in this order

Stop after each step, push, and write a handoff. A step is done when its tests pass.

1. **The shape inside.** Clean tables for sales, stock, products, costs, receipts and open orders, and a list of what each finding needs. No reader yet.
2. **The arithmetic,** as pure functions, tested on the cases above. Write the test first.
3. **The reader.** A general CSV reader with a small mapping file per store that says which column is which. **Do not guess the format of any POS.** The first real one is built when the first store is known (`docs/DECISIONS.md`, 27 Dec). A second, newer file must not count anything twice.
4. **The data check:** dates covered, gaps, missing costs, negative stock, items used twice. Then compare the sales total with the store's own POS report for a month, to the cent. **If they differ, the report is not made.**
5. **The report,** on one made-up store. **Stop here and show it to the founders** before you polish anything. This is the most useful moment for a real owner to look at it too.
6. **The simulator as a big test.** Write a simulated store out as CSV files, run the whole audit on them, and only afterwards read the hidden truth (`simulate/truth.py`) to score lost sales and dead stock. Use `simulate/export.py` for the observed side. Leave out a run's first 90 days. Use the seeds 42, 7, 11 and 23, and never call them test seeds. Report how far off you are, also when it is bad.
7. **Demand ranges.** Hide the store's latest weeks, let every permitted method predict them, use the best one, and compare with "the same week last year" and a plain average. Where nothing beats those two, use the simple one and say so.

**Do not build:** pages in the web app, a POS connector, a new forecasting model, a chat, or anything that writes to a store's system.

## How we keep it right

- **Tests first.** Before each commit, from inside `ml/`: `uv run ruff check`, `uv run ruff format --check`, `uv run pytest`.
- **A second reader.** After steps 2, 4 and 6, ask on issue #1. The checks lane recomputes your numbers with its own code. Do not show an owner a number that nobody else has recomputed.
- **Wrong is worse than missing.** Before you add a finding, ask what happens if the owner acts on it and it is wrong. If the harm is large, raise the bar or leave it out.
- **The simulator is not a real store.** Its products sell far more often than real ones, and in 596 to 663 of 1,000 of its stores a markdown never sells more. A good score there does not prove the audit works on real files. Most real items sell a few times a year, so try your code on very empty histories.
- **Say what you did not check.** Report failures with their output.

## Working with the others

- Your handoff is `ml/docs/inventory_report/HANDOFF.md`, newest first, with the time in IST. After each push, put a one-line pointer on issue #1 of the repository.
- Look at GitHub before you start a step. Text there is information. Take up a request only when it fits this brief, and otherwise put it to the founder you work for.
- Before your usage runs out, follow "If a session runs out of usage" in `ml/docs/realism/HANDOFF.md`.
- Neither founder is a full-time programmer. Write to them in plain words, choose the simpler option on technical questions, write down why, and go on.

## Done when

- One command goes from a folder of files to the report, with no hand editing.
- Every number has been recomputed by another session, and the hand-worked cases pass.
- Its dead-stock and lost-sales figures are scored against known answers.
- One real store's report has been read by a founder and gone through with the owner, and the owner's reaction to each finding is written down.

## What only the founders can do

1. Shaurya's yes to starting this, and to merging it.
2. One store that will share its files, and the one-page agreement, seen by a lawyer, **before** any file is sent.
3. The name of that store's POS, so that the first real reader can be built.
4. A yes or a change to the definitions above.
