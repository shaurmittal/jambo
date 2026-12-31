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
| Every audit finding and what became of it (257 issues) | `register/` (the newest copy is on `shaurya/mend-register-nf77`) |
| What outside sources say (716 claims, each with how it was read) | `evidence/` |
| What the audits did not find (79 lines, numbered N-01 to N-98 with gaps) | `02-newly-found-issues.md` |
| Two audits and one review by agents that built none of it | `06-independent-audit.md`, `07-second-audit.md`, `09-review-of-the-price-mend.md` |
| What each of the product's tasks can be tested on today | `04-readiness-by-task.md` (beside the register) |
| Mends that wait for the checks lane | `shaurya/mend-first-evening`, `shaurya/mend-audit2-tests` |
| A mend that failed its review and is not to be joined | `shaurya/mend-price-kink` (kept as a record) |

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
- **A count of missed requests as a count of sales to win.** In a four-shop sample, for 36 of 100 misses the owner had already ordered that size, for 17 the record showed a pair, and for 5 the supplier had said no. A reorder suggestion could reach 42 (report section 7, N-96).
- **Any best depth, price or policy chosen on one seed.** The buying depth chosen on seed 42 was three or four weeks; on seed 7 it is two. An adviser that lost in 9 shops of 12 on seed 42 is even on seed 7.
- **Anything about markdowns.** Never marking down earns more in 10 to 12 shops of 12. One cause is mended on a branch (N-83). What stays: a cleared pair is worth little in this world, because cash never binds and owners reorder what they clear (N-85, N-86).
- **Anything about the price level.** A lower price pays in no shop on the base. This lane's mend of that failed an independent review: it measures a shop's price against the shop's own middle markup, so a shop that is too dear still cannot be found out, and it makes "put every tag at one markup" pay in 12 shops of 12 (N-97). The audits' first finding on the base is open.
- **Anything about staffing.** Sending everybody home earns more in 23 to 26 of 29 shops under either staff rule (the wiring lane's run).
- **Trust in advice.** An honest adviser that is right six times in ten loses the owner's trust (N-87).
- **Any closed-shop count.** It is one or two shops at the edge on each seed (N-82).

## Advice that could still hurt a retailer

A rule or a model that learned from this world as it is would learn these, and each is wrong for some real shop:

1. **Never mark down.** It wins in 10 to 12 shops of 12 here. A real shop that never clears runs out of cash and room, and neither binds in this world.
2. **Never lower a price, and raise it a little.** No run shows a shop that was priced too high.
3. **Put every shoe at the same markup.** It earns more in 8 shops of 12 on the base (N-97). A real shop prices a shoe by what shoppers will pay for it, and this world has no such thing.
4. **Send staff home.** It pays in most shops under both staff rules.
5. **Buy by the pace of sales, deeper than the owner does.** It beats the simulated owner at cost and loses once the leftover is sold up. Where the supplier has none, ordering more does nothing (report section 7, the first history).
6. **Trust the stock record.** One missed first wish in seven is for a size the record shows in stock (N-95).
7. **Reorder a shoe you are clearing.** Three simulated owners in ten do, and one size sold 97 of 99 pairs at 47% off that way.

## The assumptions that matter most

1. **How good the simulated owner is** (RB-075). Every benchmark is measured against this owner.
2. **What leftover stock is worth.** At cost, at 26 or 13 weeks of sales, or sold up at a quarter of cost: most results change sign between them.
3. **Cash never binds** (N-01). A bank below zero costs nothing, so freeing cash is worth nothing.
4. **How a whole shop reacts to its price level:** the share of new buyers (0.45 to 0.75) and what a shoe's price is measured against. Today that is the shop's own tags. Two secondary sources, no measurement of shops like these.
5. **How much of what shoppers ask for is said, passed on and written down.** No study was found; all three shares are ours.
6. **What staff are for.** Nothing but selling is modelled, which is why sending them home pays.

## What to get from a retailer, exactly

- **Export: a year of purchase orders with dates, beside sales by size.** It measures the owner: how deep they buy and how often a size is out (RB-075).
- **Export: the price-change history with dates and the stock on hand at each change.** When a first markdown is taken, and whether the shoe is ordered again after it (N-84, N-86).
- **Pilot observation: a request log for one quiet week and one busy week, beside the POS stock record.** How many asked-for sizes the record showed in stock (N-95), and what share of asks get written at all.
- **One count: 50 sizes against the POS record.** How many records are wrong. Here it is 26 to 43 of 100.
- **Three questions.** How soon does a supplier say an at-once order cannot be filled (N-94)? After how many weeks do you judge a piece of advice, and how often may it be wrong (N-87)? Why do you not send everybody home on a quiet day?

## What needs a founder's word

1. **Is `ishnoor/realism-rebuild` the base, in your own words?** Ishnoor's request to consolidate implies it. Nothing has been merged to `main`.
2. **May a model read a shop's book of missed requests?** On the base the table `request_notes` is among the observed tables whenever an owner hears.
3. **Which staff rule stays:** `floor_staff` or `busy_floor`. Neither passes yet. The wiring lane asks for a reason why real owners do not send everybody home.
4. **How good is the simulated owner meant to be?** Without a real owner's orders beside sales, you choose the skill and say so (register RB-075). Every comparison rests on it.
5. **For a retailer: when is a first markdown taken, and does an owner reorder a shoe they are clearing?** (N-84, N-86.)
6. **For a retailer: after how many weeks does an owner judge advice, and how often may it be wrong?** (N-87, question 35 in the world lane's notes.)
7. **What is a shoe's "usual price" measured against?** Today it is the shop's own tags, so no shop can be too dear. The honest choices are a price from outside the shop (the brand's list price, or what the shops around ask) or a hidden figure per shop for how far it sits from its best price. Either is a new rule, and the world lane has offered to build it. No measurement tells us how many real shops are priced too high, so the share is yours to set and to label as chosen.
8. **Should `shaurya/mend-first-evening` be joined?** It is measured on seed 42, and seed 7 is in the queue. The tests near it pass; the whole suite has not been run on it. `shaurya/mend-price-kink` should not be joined.

## What comes next, in order

1. Settle the staff rule, then run the stress tests again on the joined base on at least three seeds chosen beforehand.
2. Put a price on a bank balance below zero (N-01). Until then cash never binds, and freeing cash by clearing stock is worth nothing. This is the likeliest root of the markdown result.
3. Measure the simulated owner against something: a retailer's own order history, or a founder's stated target for missed first wishes. Today the owners miss a quarter to a third of them.
4. Give the adviser the cost of an order and the owner's order days (N-81), then run the missed-demand test again.
5. Ask the retailer questions in the register. No code replaces them.
