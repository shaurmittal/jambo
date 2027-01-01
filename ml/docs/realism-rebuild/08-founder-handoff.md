# Founder handoff

Written Jan 1, 2027, for Shaurya and Ishnoor, and corrected until Jan 2, 01:50 IST: first after an independent check of this page against the saved results (`10-check-of-the-documents.md`), then as second seeds came in for runs it had quoted from one, then with a third seed and a correction of what the owner's pay does, and last after a second independent check (`16-second-check-of-the-documents.md`). One page on what the realism rebuild left behind, what it is good for, and what needs your word. The long versions are the documents named here.

## In one paragraph

The three audits were right. Of their 180 issues, 35 were already handled, 54 have something built that nobody has validated, 81 wait for evidence or a decision, and 10 are out of scope; none is counted as implemented and tested (`register/`). The work is on one branch that all lanes share (`ishnoor/realism-rebuild`). Price is a decision, stock costs money and can close a shop, an owner hears some of what was asked for, and every result is shown with the leftover stock valued four ways. **Nothing is validated against a real shop, no dataset is frozen, and no model was trained.** Three decisions still come out the same way in most shops: marking down loses, lowering a price loses, and sending staff home pays. A one-line buying rule beats the simulated owner in most runs and not in all, so no figure for "what an assistant is worth" should leave this folder until somebody has set that owner beside a real one.

**How thin the evidence is.** Every table is 12 shops for one year, on two or three seeds, each computed once, with no interval. The simulated shops are not healthy: before the owner is paid, 5 to 7 of 12 lose money with the stock at cost, and 8 to 10 once the leftover is valued at what 26 weeks would sell. The rows behind the tables are copied into `rows/` beside this page, so each number can be recomputed from the branch. The four-shop sample behind the single histories is not: it is in a scratch folder that a restart can clear, and has to be made again by its command. The reserved real datasets were not compared with anything.

## Read this first: the world has moved on since this page's runs

**Every "base" result on this page and in the report was run on `7912a77`, the base of Dec 31.** By Jan 2, 01:45 the shared base was `d0ce9c0`, over a hundred commits later, and a newer join (`c8930fe`) was being tested. Shops now plan for the shoppers they really have, owners order in quiet hours, a shoe has a price elsewhere, suppliers can lose patience. So this page is a record of how the Dec 31 world behaved. For the world as it is, read on the base, folder `ml/docs/`:

| Question | Page |
| --- | --- |
| Where the simulator stands, in two pages | `realism-rebuild/14-founder-handoff.md` |
| The world beside Ishnoor's answers, and what pays now | `realism-rebuild/15-beside-the-founders-answers.md` |
| What each of the 47 capabilities waits for, and who has it | `rebuild/readiness/TRACKER.md` (on the newer join) |

What that changes for the findings below, from the other lanes' runs, which this lane has not re-run:

- **Cutting staff hours** no longer pays in most shops: half the hours gains in 9 of 37 shops and loses in 17.
- **Never marking down** still pays a little: +0.8 points, 21 of 48 shops gain and 7 lose.
- **"A one-line buying rule beats the simulated owner"** was mostly an unfair test on the newer base: with the owner left whole, six weeks of stock gains +0.5 to +0.7 points and not +3.5. This lane's own stress runs of Jan 1 on `bec76cc` used the same unfair tool (`rows/base-bec76cc/`), so their row for that rule is withdrawn. Whether the same unfairness sits in this page's six-week figures on `7912a77` was not tested, so do not quote them either.
- **The largest fault named there now** is that a buyer who knows no seasons beats the simulated owner.

## Where things are

| What | Where |
| --- | --- |
| The simulator everybody works on | Branch `ishnoor/realism-rebuild` (joined Dec 31, `ml/docs/rebuild/CONSOLIDATION.md` there). Only the checks lane pushes to it |
| This lane's line, its reports and scripts | Branch `shaurya/realism-rebuild`, folder `ml/docs/realism-rebuild/` |
| What was run, and what it says | `05-before-and-after.md` |
| Progress, batch by batch | `00-CHECKPOINT.md` |
| Every audit finding and what became of it (260 issues) | `register/`. A copy of Jan 1, 06:13 is on this branch. The scripts that build and check it are on `shaurya/mend-register-nf77`, because its check reads the joined base's files. That branch has the new base merged in (`22beeae`), and the check passes against it |
| What outside sources say (716 claims, each with how it was read) | `evidence/` |
| What the audits did not find (80 lines, numbered N-01 to N-102 with gaps) | `02-newly-found-issues.md` |
| Two audits, one review and one check of these documents, by agents that built none of it | `06-independent-audit.md`, `07-second-audit.md`, `09-review-of-the-price-mend.md`, `10-check-of-the-documents.md` |
| What each of the product's tasks can be tested on today | `04-readiness-by-task.md` (a copy of the same hour; built by the same scripts) |
| Mends that were joined on Jan 1, 03:54 | `shaurya/mend-first-evening`, `shaurya/mend-audit2-tests` |
| A mend that failed its review and is not to be joined | `shaurya/mend-price-kink` (kept as a record) |

## A sample dataset, by one command

From `ml/` in a clean checkout of `ishnoor/realism-rebuild`, with the script from this lane's branch:

```bash
uv run python /path/to/jambo-sim-rebuild/ml/scripts/realism_rebuild/base_sample.py 42 2 90 /tmp/sample
```

Two shops, 90 days, the whole rebuilt world (`REBUILT`). On the base of Jan 1 (`bec76cc`) it takes about 11 seconds and 3 MB and writes 18 observed tables, 28 hidden tables, a manifest and a run report. Made twice there, all 46 tables and the manifest came out equal; the run report differs only in the time and memory it notes. On the base of Dec 31 (`7912a77`) the same script takes the audited settings with the 16 joined then, and made twice its 39 tables came out equal. **It is a sample for looking at, not a dataset for training.**

For this lane's own line, from `ml/` in a checkout of `shaurya/realism-rebuild`: `uv run python scripts/realism_rebuild/run.py REBUILT 42 2 90 2 sample` (10 seconds, lands in `ml/data/rebuild/sample`).

## What you can rely on

- **A paired run tells you whether a change moves anything in this world.** Same shops, same shoppers, one setting changed.
- **Two shops' books were summed by hand over 200 days and added up** (the second audit). Tests of the scorecard's valuations exist only on `shaurya/mend-audit2-tests`, which is not joined. Of 61 mistakes planted in the base's code, 33 were caught by no test that was tried (N-88).
- **Two of the three original money pumps are gone, and the third is not.** In the audited world a quarter on every tag earned more in every shop. On the base it earns more in 0 to 5 shops of 12 on three seeds, and the middle shop loses 2.5 to 8 points by it. Three times the stock never won in every shop: in the audited world it won in 6 or 7 of 12 with the stock at cost and in 1 or 2 once the leftover is valued. On this lane's line, where the stock is paid for, it wins in 1 to 5 at cost and closes 3 to 8 shops of 12 on three seeds. This lane has no run of it on the joined base. The second audit ran it there and found that the test opens 7 shops of 12 with a bank below zero (N-89), so "too much stock closes a shop" is partly built into the test. **Never marking down won in 36 shops of 36 in the audited world and still wins in 10 to 12 of 12 on two seeds and in 7 to 9 on a third.**
- **What an adviser is given was watched in two shops for 118 and 53 evenings and nothing hidden was found** (the second audit; four sale lines could not be traced, and the numbers in the exports were not checked). This lane's six probes of a four-shop sample found two weak signals: a style's number says a little about its demand in one shop of four, and a supplier's number says a little about how often it cancels.

## What you cannot rely on

- **Any figure for what an assistant, an adviser or a request book is worth.** On the base a rule that keeps six weeks of stock beats the owner by 4.7, 7.5 and 7.0 points of sales at cost on three seeds, and once the leftover is sold up by nothing on two of them and by 3.6 points less on the third. A rule that buys only what sold last month, and misses 49 and 44% of first wishes, also beats that owner on two seeds of three once the leftover is valued. On this lane's line the same rule gains on seeds 42 and 11 and is even with the owner on seed 7 (−0.4% at cost, +0.9% at 26 weeks, 6 shops of 12). A rule that keeps two weeks is even with the owner at cost and gains 1.9 to 3.1% once the leftover is valued, in 8 to 10 shops of 12 on three seeds. The rule that reads the request book is between 0.7 of a point behind and 0.2 ahead of the one that reads the till, by depth. That is the rule's weakness, not a measure of the book. And nobody in this world asks for a shoe the shop does not carry (N-05), which is the heart of a missed-demand record and cannot be tested here.
- **A count of missed requests as a count of sales to win.** In a four-shop sample, for 36 of 100 misses the owner had already ordered that size, for 17 the record showed a pair, and for 5 the supplier had said no. A reorder suggestion could reach 42 (report section 7, N-96).
- **Any best depth, price or policy chosen on one seed.** The buying depth chosen on seed 42 was three or four weeks; on seed 7 it is two, and on seed 11 two or four by rule. At the depths seed 42 chose, the two assistants gain 4.5 and 4.7% there at 26 weeks, under 1% on seed 7 and 2.2 and 2.3% on seed 11. An adviser that lost in 7 to 10 shops of 12 on seed 42 is even on seed 7.
- **Anything about markdowns.** Never marking down earns more in 10 to 12 shops of 12 on two seeds, where one or two shops gain from marking down, and in 7 to 9 on a third, where three to five do. One cause is mended on a branch (N-83). What stays: a cleared pair is worth little in this world, because money has almost no price and owners reorder what they clear (N-85, N-86).
- **Anything about the price level.** On the base a tenth off every tag earns more in 0 to 3 shops of 12 on three seeds, and a tenth on in 2 to 6. This lane's mend of that failed an independent review: it measures a shop's price against the shop's own middle markup, so a shop that is too dear still cannot be found out, and it makes "put every tag at one markup" pay in 11 or 12 shops of 12 on two seeds (N-97). The audits' first finding on the base is open.
- **Anything about staffing.** Sending everybody home earns more in 23 to 26 of the 29 shops that pay wages, under either staff rule (the wiring lane's run; its rows were not read by this lane). The second audit found the other side only in the largest shops: three of four shops with six or more sellers lose when everybody goes home.
- **Trust in advice.** An adviser that is right five or six times in ten loses the owner's trust; the owner's rule needs two in three (N-87).
- **Any closed-shop count.** On the base's seed 42 one shop at the edge closes in 18 of 31 changed runs, most of which have nothing to do with it. On seed 7 two shops close in the control and three or four under every price level, lower or higher. On seed 11 two shops close in the control and in 9 and 11 of 12 runs. Of the five shops that close in most runs four are small, 53,000 to 104,000 a year. The four that close in their controls stay open when they are given the older rules' money on the first day (N-82, N-102).
- **Any value for counting stock or mending records.** On the base, on two seeds, never counting and taking every record error away move the middle shop by 0.4 of a point at most, though one miss in six sits behind a wrong record.
- **A single-setting result in a world where another setting differs.** Shop by shop, a pair of changes earns 0.2 to 3 points less in the middle shop than its two parts alone, for three pairs on two seeds, and over a point either way in most shops (report section 3).
- **Cash as a limit that is priced.** Money does run out here: an owner can only order with the cash at hand, and the year's lowest balance is at or near zero in 2 shops of 12 on seed 42 and in 9 of 12 on seed 7. But a balance earns nothing and a bank below zero is charged nothing (the base has loans that bear interest, and one shop in 12 on each seed took one), so a shop with money to spare has no use for it: on seed 42 eight shops of 12 never fall under 100,000. Measured on three seeds by changing one thing at a time. With the owner's pay stopped, the pairs sold change in 3 to 7 shops of 12, the middle result does not move on two seeds and is 0.1 to 2.6 points worse on the third, and of the two closing shops whose owner took any pay neither is saved within the year. Over two years, on a newer base and 16 other shops, the pay matters more: 7 close as it is, 3 with only the pay stopped, 5 with only the first day's money changed and 2 with both (computed once; the four shops the pay keeps open still lose money at 26 weeks). With the first day's money set by the older rules and the pay kept (two to twenty times as much money in most shops of seeds 7 and 11, N-102), over one year every shop that closes in a control stays open and sells 1.4 to 6.9 times the pairs. It ends the year better than when it closed if its stock counts at cost, and worse at 26 weeks or sold up. Two earlier versions of this page read one run that changed both things, first as the effect of the pay and then as the effect of the money. So what freeing cash is worth depends on the shops drawn and on what the stock it buys is worth: of 15 shops that a fuller bank moves, 12 earn more at cost and 10 earn less at 26 weeks (N-01).

## Advice that could still hurt a retailer

A rule or a model that learned from this world as it is would learn these, and each is wrong for some real shop:

1. **Never mark down.** It wins in 7 to 12 shops of 12 here, on three seeds. A real shop that never clears runs out of cash and room. Room does not bind in this world, and money has almost no price.
2. **Never lower a price.** A tenth off earns more in 0 to 3 shops of 12 on the base, on three seeds. No shop is drawn too dear for its street, because a shoe's price is measured against the shop's own tags.
3. **Put every shoe at the same markup,** if the price mend were ever joined: with it the plan earns more in 11 or 12 shops of 12 on two seeds (N-97). On the base as it is the plan is two-sided: 7 or 8 shops of 12 on one seed, 4 on another and 4 to 7 on the third. A real shop prices a shoe by what shoppers will pay for it, and this world has no such thing.
4. **Send staff home.** It pays in most shops under both staff rules. The second audit found it losing in three of the four largest.
5. **Buy deeper than the owner does.** A rule that keeps six or eight weeks sells 4 to 22% more pairs, and in the middle shop once the leftover is sold up it gains nothing or loses, on both lines and on every seed run. Where the supplier has none, ordering more does nothing (report section 7, the first history).
6. **Trust the stock record.** One missed first wish in six is for a size the record shows in stock, and in one of seven the shelf is empty (N-95).
7. **Reorder a shoe you are clearing.** Three simulated owners in ten do, and one size sold 97 of 99 pairs at 47% off that way.

## The assumptions that matter most

1. **How good the simulated owner is** (RB-075). Every benchmark is measured against this owner. On two seeds of three a rule that buys only what sold last month, and leaves over four first wishes in ten unserved, earns more than this owner once the leftover is valued.
2. **What leftover stock is worth.** At cost, at 26 or 13 weeks of sales, or sold up at a quarter of cost. Over half of the buying-rule comparisons change sign between these (23 of 40, the checker's count); the price and markdown results on the base do not.
3. **Money has almost no price** (N-01). A balance earns nothing and a bank below zero is charged nothing. Some shops run dry and stop ordering, and not only small ones: seed 7's largest falls to 1,400 dollars. Others hold money that has no use. Whether stock bought with more money pays back turns on how the leftover is valued (N-102). Whether pricing money would turn the markdown result is a guess that no run has tested.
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
3. ~~Which staff rule stays.~~ Settled by the checks lane on Jan 1: the wiring lane's six settings stay, and `floor_staff` and `owner_time` are out. Still open for a retailer: why real owners do not send everybody home, and what an owner's own hours are worth to them.
4. **How good is the simulated owner meant to be?** Without a real owner's orders beside sales, you choose the skill and say so (register RB-075). Every comparison rests on it.
5. **For a retailer: does an owner reorder a shoe they are clearing?** (N-86.) When a first markdown is taken Ishnoor answered on Jan 1: seasonal shoes after 8 to 12 slow weeks or at the turn of the season, by 20 to 30%.
6. **For a retailer: after how many weeks does an owner judge advice, and how often may it be wrong?** (N-87, question 35 in the world lane's notes.)
7. ~~What is a shoe's "usual price" measured against?~~ The world lane built a price from outside the shop (`price_elsewhere`) and it was joined on Jan 1. Still a founder's to judge: how many real shops are priced too high. As this page found it on Dec 31, it was the shop's own tags, so no shop can be too dear. The honest choices are a price from outside the shop (the brand's list price, or what the shops around ask) or a hidden figure per shop for how far it sits from its best price. Either is a new rule, and the world lane has offered to build it. No measurement tells us how many real shops are priced too high, so the share is yours to set and to label as chosen.
8. ~~Should `shaurya/mend-first-evening` be joined?~~ It was joined on Jan 1, 03:54, with the audit's tests; the checks lane's suite passed with them (5,994 passed). What this lane measured before that: on seed 42 it is worth about one point of sales to the middle shop and 10 or 11 shops of 12 earn more. On seed 7 it is worth half a point, with six shops better, two worse and four unchanged. With markdowns off it changes nothing. The whole test suite passes on the tip of `shaurya/mend-price-kink` (5,972 passed, 6 skipped, 1 hour 38 minutes), which holds the first-evening mend and the audit's tests under the price mend. So the three pass together; none was run alone. `shaurya/mend-price-kink` should not be joined.
9. **May the reserved real footwear data be used once to check the simulator's shape?** Nothing was compared with it, on purpose: it is kept for testing models, and any change to the simulator made after looking would be tuning on it. A one-time look at things no range is set from (how sales spread over sizes, the rhythm of a week) would be the first outside check this world has had. It is your call, because it spends some of what the data is reserved for.

## What comes next, in order

1. The staff rule is settled and the checks lane ran the stress tests on the new base on fresh seeds. What is left of this step: this lane's own tables (price levels, markdowns, the buying benchmark, the pay and the first day's money) on the new base, on seeds 42, 7 and 11.
2. Put a price on money (N-01): a charge on a bank below zero, and a use for a balance. It is one candidate for the root of the markdown result, and no run has tested it.
3. Measure the simulated owner against something: a retailer's own order history, or a founder's stated target for missed first wishes. Today the owners miss a quarter to a third of them.
4. Give the adviser the cost of an order and the owner's order days (N-81), then run the missed-demand test again.
5. Ask the retailer questions in the register. No code replaces them.
