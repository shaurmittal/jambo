# Founder handoff

Written Jan 1, 2027, for Shaurya and Ishnoor. One page on what the realism rebuild left behind, what it is good for, and what needs your word. The long versions are the documents named here.

## In one paragraph

The three audits were right, and most of what they found is now built or measured, on one branch that all lanes share (`ishnoor/realism-rebuild`). Price is a decision, stock costs money and can close a shop, an owner hears some of what was asked for, and every result is shown with the leftover stock valued four ways. **Nothing is validated against a real shop, no dataset is frozen, and no model was trained.** Three decisions still come out the same way in nearly every shop: marking down loses, lowering a price loses, and sending staff home pays. And a one-line buying rule beats the simulated owner on both lines and both seeds, so no figure for "what an assistant is worth" should leave this folder until somebody has set that owner beside a real one.

## Where things are

| What | Where |
| --- | --- |
| The simulator everybody works on | Branch `ishnoor/realism-rebuild` (joined Dec 31, `ml/docs/rebuild/CONSOLIDATION.md` there). Only the checks lane pushes to it |
| This lane's line, its reports and scripts | Branch `shaurya/realism-rebuild`, folder `ml/docs/realism-rebuild/` |
| What was run, and what it says | `05-before-and-after.md` |
| Progress, batch by batch | `00-CHECKPOINT.md` |
| Every audit finding and what became of it (254 issues) | `register/` (the newest copy is on `shaurya/mend-register-nf77`) |
| What outside sources say (716 claims, each with how it was read) | `evidence/` |
| What the audits did not find (74 lines, numbered N-01 to N-93 with gaps) | `02-newly-found-issues.md` |
| Two audits by agents that built none of it | `06-independent-audit.md`, `07-second-audit.md` |
| What each of the product's tasks can be tested on today | `04-readiness-by-task.md` (beside the register) |
| Mends that wait for the checks lane | `shaurya/mend-first-evening`, `shaurya/mend-price-kink`, `shaurya/mend-audit2-tests` |

## A sample dataset, by one command

From `ml/` in a clean checkout of `ishnoor/realism-rebuild`, with the script from this lane's branch:

```bash
uv run python /path/to/jambo-sim-rebuild/ml/scripts/realism_rebuild/base_sample.py 42 2 90 /tmp/sample
```

Two shops, 90 days, the audited settings with the 16 joined ones on. It takes about 15 seconds and 3 MB and writes the observed tables, the hidden tables, a manifest and a run report. Made twice, all 39 tables came out equal. **It is a sample for looking at, not a dataset for training.**

For this lane's own line, from `ml/` in a checkout of `shaurya/realism-rebuild`: `uv run python scripts/realism_rebuild/run.py REBUILT 42 2 90 2 sample` (10 seconds, lands in `ml/data/rebuild/sample`).

## What you can rely on

- **The books add up.** Money and stock are conserved, the scorecard's valuations were summed by hand, and tests hold the code to both.
- **A paired run tells you whether a change moves anything in this world.** Same shops, same shoppers, one setting changed.
- **The original money pumps are gone.** In the audited world a quarter on every tag and three times the stock won in every shop. On the base a quarter on every tag loses in 9 to 12 shops of 12 on two seeds, three times the stock loses in 12 of 12 on one, and a rule that buys eight weeks deep is behind in 8 or 9 of 12 once its leftover is sold up.
- **An adviser sees only what a shop could see.** The second audit checked it and found no leak.

## What you cannot rely on

- **Any figure for what an assistant, an adviser or a request book is worth.** A rule that keeps a few weeks of stock beats the simulated owner by 1 to 5% of takings on both lines. The rule that reads the request book adds 0.2 of a point over the one that reads the till, and that is the rule's weakness, not a measure of the book.
- **Any best depth, price or policy chosen on one seed.** The buying depth chosen on seed 42 was three or four weeks; on seed 7 it is two. An adviser that lost in 9 shops of 12 on seed 42 is even on seed 7.
- **Anything about markdowns.** Never marking down earns more in 10 to 12 shops of 12. One cause is mended on a branch (N-83). What stays: a cleared pair is worth little in this world, because cash never binds and owners reorder what they clear (N-85, N-86).
- **A lower price.** It pays in no shop on the base and in 1 of 12 with the price mend. Upward the mend gives two sides.
- **Anything about staffing.** Sending everybody home earns more in 23 to 26 of 29 shops under either staff rule (the wiring lane's run).
- **Trust in advice.** An honest adviser that is right six times in ten loses the owner's trust (N-87).
- **Any closed-shop count.** It is one or two shops at the edge on each seed (N-82).

## What needs a founder's word

1. **Is `ishnoor/realism-rebuild` the base, in your own words?** Ishnoor's request to consolidate implies it. Nothing has been merged to `main`.
2. **May a model read a shop's book of missed requests?** On the base the table `request_notes` is among the observed tables whenever an owner hears.
3. **Which staff rule stays:** `floor_staff` or `busy_floor`. Neither passes yet. The wiring lane asks for a reason why real owners do not send everybody home.
4. **How good is the simulated owner meant to be?** Without a real owner's orders beside sales, you choose the skill and say so (register RB-075). Every comparison rests on it.
5. **For a retailer: when is a first markdown taken, and does an owner reorder a shoe they are clearing?** (N-84, N-86.)
6. **For a retailer: after how many weeks does an owner judge advice, and how often may it be wrong?** (N-87, question 35 in the world lane's notes.)
7. **Should the two mends be joined?** `shaurya/mend-first-evening` and `shaurya/mend-price-kink` are each measured on one seed. This lane would run a second seed first.

## What comes next, in order

1. Settle the staff rule, then run the stress tests again on the joined base on at least three seeds chosen beforehand.
2. Put a price on a bank balance below zero (N-01). Until then cash never binds, and freeing cash by clearing stock is worth nothing. This is the likeliest root of the markdown result.
3. Measure the simulated owner against something: a retailer's own order history, or a founder's stated target for missed first wishes. Today the owners miss a quarter to a third of them.
4. Give the adviser the cost of an order and the owner's order days (N-81), then run the missed-demand test again.
5. Ask the retailer questions in the register. No code replaces them.
