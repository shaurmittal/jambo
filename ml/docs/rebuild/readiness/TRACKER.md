# The 47 capabilities, one by one

Asked for by Ishnoor on 2 January 2027. Kept by the checks lane (Ishnoor's Mac). The classes and how they were measured are in [READINESS.md](READINESS.md), the evidence in [ENGINES.md](ENGINES.md).

**How a class changes:** only after it was measured on fresh made-up shops, on the joined base, by somebody who did not build the change. Code that is written moves nothing. A rule that makes the world easier to predict than we can defend is not a mend. **Nothing here was compared with a real shop, and no model was trained.**

**Classes:** A ready for an experiment if the founders approve, B within limits, C the simulator needs one thing first, D needs real evidence, E better as arithmetic.

**Today:** 5 A, 10 B, 14 C, 2 D, 16 E. **No class has moved yet.**

The review of the calculators (E) by the Mac is on issue #1, 2 January: seven faults with a case each. The checker mended all seven the same night, each with its case as a test (62 tests).


## 1. Inventory discrepancy detection

| | Capability | Class now | Limitation | Owner | Built | Checked | Still uncertain | Real evidence needed | Class after the next measurement |
| --- | --- | :---: | --- | --- | --- | --- | --- | --- | --- |
| 1.1 | Which records are wrong tonight | A | None for an experiment. Worth little here: perfect records earn +0.2 points | Independent checker | In place. Counts can now be wrong and cost hours (`counts_are_work`, joined 2 Jan) | Checker, 60 fresh shops of `c8930fef`: score 0.75 (0.73), as in the audit | How often real records are wrong. A founder said 35 to 65 of 100, we find 6 to 7, and the two are not the same measure | Two full counts of one shop, size by size, beside its records | A, to be measured again |
| 1.2 | Record says some, shelf is empty | B | Rare (1.5 of 100), and silence says nothing | Independent checker | In place | Not measured on the joined base yet | Whether a good seller that falls silent says more in a busy real shop | The same counts, with the days since the last sale | B |
| 1.3 | Why it was wrong: swap, typing, gone | B | One gap in five has no known cause | Independent checker | Causes are in hidden tables. A count that was written down wrong is a new cause | Not measured on the joined base yet | Gaps from before the first day will never have a cause | Notes of a shop on why a count was off | B |
| 1.4 | Stolen or broken | C | No broken pair was ever written down | World lane | Joined 2 Jan (`writes_off`): 7 shops in 10 write off a part, with the reason, in an export table | World lane's tests, all planted mistakes found. Not measured on the joined base yet | Share of losses that a shop writes off (question 40) | A shop's write-offs of a year, with reasons | C until measured on fresh shops |
| 1.5 | Delivery typed in wrong | E | Every size has its own line on a bill here | Independent checker | Calculator built. Mac's review: holds | 99 of 100 found on 60 shops (older base) | Real bills with one total | Ten real deliveries: order, packing slip, bill, and what was typed in | E |
| 1.6 | How much vanishes | E | With `brand_swaps` it counted pairs that went back to a brand as lost | Independent checker | Calculator mended 2 Jan, with the case as a test | 0.87 on the older base | Shops that hardly ever count | A year of one shop's count corrections | E |
| 1.7 | What to count next | E | Gave the same sizes every evening: on later lists 95 of 100 had been counted already | Independent checker | Calculator mended 2 Jan: it goes by what moved since the last count | Five weeks on 55 shops: 40 of 100 wrong dollars found, and 16 by the old list. Nobody corrects the record there, so it is no saving | What an owner will really count | How many sizes an owner counts in a week | E |
| 1.8 | What counting more is worth | C | Counts cost nothing and were never wrong | Mac | Joined 2 Jan (`counts_are_work`, World lane) | World lane, 24 shops: counting the best sellers weekly -0.6 points (-1.0 to -0.3). Not measured on the joined base yet | Pairs counted in an hour (150 to 600 is a guess) | One count with a stopwatch | C until measured on fresh shops |

## 2. Supplier reliability intelligence

| | Capability | Class now | Limitation | Owner | Built | Checked | Still uncertain | Real evidence needed | Class after the next measurement |
| --- | --- | :---: | --- | --- | --- | --- | --- | --- | --- |
| 2.1 | Will this box be late | B | Mostly chance (0.64), and that may be true of life | Independent checker | In place. Brands that change: see 2.8 | Checker, 60 fresh shops of `c8930fef`: 0.64 (0.57), as in the audit | Whether real brands differ more than ours | A year of orders with promised day and day of arrival | B |
| 2.2 | When will an overdue box come | E | Boxes that never came are left out, so it is hopeful | Independent checker | Calculator built. Mac's review: holds | Middle wait 8 days, as in the audit | The same as 2.1 | The same as 2.1 | E |
| 2.3 | Is the brand in trouble now | B | Trouble came in fixed fortnights, the same days for all brands | World lane | Joined 2 Jan (`bad_spells`): 4 to 35 days, from any day. The cheat check now looks at near days (Mac) | World lane's tests. Not measured on the joined base yet | How long trouble lasts (question 41) | The same as 2.1 | B |
| 2.4 | Will something be missing | B | One column mixed three causes | Independent checker | Mended 2 Jan: `why_missing` tells short, refused and called off apart | 96 of 100 lines right by dates alone, by the checker | Shops that do not note who cancelled | Packing slips against orders | B |
| 2.5 | Will the brand have it at all | C | What a brand answers was in no export | Independent checker | **Shaurya decided on 2 Jan that Jambo may see it.** In the export since then (Mac) | Not measured on the joined base yet | Without a brand's stock list it may stay close to a coin | One brand's stock list, and a shop's emails from brands passed on | C until measured on fresh shops |
| 2.6 | Wrong bills | E | Needs a bill line for each size | Independent checker | Calculator built. Mac's review: holds | 99.8 of 100 | Bills with one total, freight and tax on the same bill | Twenty real bills with their orders | E |
| 2.7 | A score for each brand | E | 18 boxes a brand in two years | Independent checker | Calculator built, pulled to the average. Mac's review: holds | By hand only | A lasting change (2.8) makes old boxes misleading | The same as 2.1 | E |
| 2.8 | Is a brand getting worse | C | Brands never changed here | Third cloud Claude | Joined 2 Jan (`brand_turns`): one brand in five a year | The checker, by sums alone: with 9 boxes a year 0.70 after twelve months, with 52 boxes 0.86. Most shops have too few boxes | How many brands change, and how much | Two years of 2.1 for the same brands | C. Likely E for a shop's largest brands and nothing for the rest |
| 2.9 | Whom to order from | C | No shoe has two sellers | World lane (builds), Shaurya's lane (judges) | **Shaurya answered on 2 Jan: yes, it happens,** when the other is cheaper or the first has run out. Being built | None | How often, for which brands, at what price (question 42) | Invoices of one shop that bought one shoe from two sellers | C |

## 3. Deadstock prediction

| | Capability | Class now | Limitation | Owner | Built | Checked | Still uncertain | Real evidence needed | Class after the next measurement |
| --- | --- | :---: | --- | --- | --- | --- | --- | --- | --- |
| 3.1 | The list of slow shoes | E | A shoe that came last week looked slow | Independent checker | Calculator mended 2 Jan, with the case as a test | 0.90 in a shop, 91 of 100 dollars (older base) | Shops with less than a year of sales | One shop's stock and sales of two years | E |
| 3.2 | Pairs left in 26 weeks | A | Rates are too high to quote | Mac (stock levels), Independent checker | `shared_shoppers` and `keeps_up` joined 2 Jan: owners allow for a fuller season, and ranges no longer double | Mac, 24 fresh shops: see [BEFORE AND AFTER](../../realism-rebuild/16-before-and-after.md) | How fast a real shoe fades | The same as 3.1 | A, to be measured again |
| 3.3 | New shoe that will not make it | B | Only 23 shops had enough new shoes | Independent checker, World lane | Joined 2 Jan (`keeps_up`): 94 shops in 100 take in new shoes, by what wears out | Checker, 60 fresh shops of `c8930fef`, before `keeps_up`: 0.80 (0.79) | How many new styles a real shop takes in a year (question 39) | Styles by first sale, two years | B |
| 3.4 | Asleep or dead | A | Needs a year of history | Independent checker | In place | Checker, 60 fresh shops of `c8930fef`: 0.76 (0.76), with a year behind it | The same as 3.2 | The same as 3.1 | A, to be measured again |
| 3.5 | Why it is dead | C | No answer key for the cause | Independent checker | Built 2 Jan (`why_dead`, by the rate the simulator gives the shoe) | Read by the third cloud Claude: agrees. 20 shops: 40 of 100 faded, 34 never wanted, 13 too many, 7 out of season, 5 bad luck. A shop's own rule is right in 48 | Several causes at once | An owner's own word on 20 dead shoes | **May move to B** when the checker measured it on the new base |
| 3.6 | Broken runs: finding them | E | None | Independent checker | Calculator built. Mac's review: holds | By hand only | From how many sizes on a run is broken | What owners call broken | E |
| 3.7 | Broken runs: what they cost | C | The sizes left sold as well or better | Third cloud Claude | Joined 2 Jan (`broken_runs`). No effect at all is in its range | Mac, 24 fresh shops: taking it away changes -0.1 points (-0.6 to 0.0). Small | Size of the effect | Sales by size before and after the middle sizes went | C until the checker finds the effect in an export |
| 3.8 | How much more sells at a discount | B | Only on runs with the coin. One average effect, no best depth | Independent checker | Joined 2 Jan (`markdown_coin`, off, for experiments only) | 20 shops, one seed: a cut sells 1.43 times as much (1.06 to 1.88). By eye it looks like 0.82 | What a discount takes from the shop's other shoes | A real shop that cuts half of its slow shoes by a coin | B |
| 3.9 | Whether and when to mark down | C | Never doing it still gains a little | Mac, Shaurya's lane (evidence) | **Shaurya answered on 2 Jan: because it does not sell or for room, and a lower price brings customers.** The world has both reasons | MARKDOWN | How much of what a cut sells is new, and how much is taken from the shoes beside | Full-price sales of a shop in the weeks of a sale, beside the weeks before | C |
| 3.10 | What leftovers still fetch | D | One price a shop, for ever | Founders | Request written | None | All of it | **Five to ten real offers: pairs, cost, tag, month** | D |

## 4. Purchasing optimisation

| | Capability | Class now | Limitation | Owner | Built | Checked | Still uncertain | Real evidence needed | Class after the next measurement |
| --- | --- | :---: | --- | --- | --- | --- | --- | --- | --- |
| 4.1 | How many will be wanted | A | The plain rule to beat was wrong for new shoes | Independent checker | Rule mended 2 Jan, and one rule for bench and calculator | 20 shops: the rule is off by 0.67 pairs for each pair wanted, somebody who knows the truth by 0.36. That is the room there is | How fast demand moves in life | Two years of sales and stock by size | A, to be measured again |
| 4.2 | Demand that sales do not show | B | How many leave without a word is a guess | Mac | In place, drawn for each shop. Some leave without a word (`on_the_wall`) | Not measured on the joined base yet | The same. It can only be asked, never seen in sales | A tally of two weeks: who asked and left with nothing | B |
| 4.3 | Split over sizes | E | A size that is often gone looks small | Independent checker | Calculator built. Mac's review: holds | 3 to 4 of 100 pairs wrong | Kinds of sizes in real files | The same as 4.1 | E |
| 4.4 | A shoe nobody has sold yet | C | Appeal was a throw tied to nothing visible | Third cloud Claude | Joined 2 Jan (`brand_taste`): 0 to 40 of 100 of the luck of a shoe is its brand's. A brand's name means something inside one run only, so a model gets this shop's own sales of it and never the name | Checker, 60 fresh shops of `c8930fef`, before `brand_taste`: 0.22 | How much of a shoe's luck is its brand | First-season sales of 50 new styles with brand and kind | C until measured on fresh shops |
| 4.5 | Reading a new shoe after two weeks | A | None for an experiment | Independent checker | In place | Checker, 60 fresh shops of `c8930fef`: agreement 0.56 | The same as 4.1 | The same as 4.4 | A, to be measured again |
| 4.6 | What to reorder, how much, when | E | Ordered a whole box of 12 for a size that sells one in 20 weeks | Mac (rule), Independent checker (file) | Calculator mended 2 Jan | SIXWEEKS | Whether our owner orders as a real one does | A shop that follows it, later | E |
| 4.7 | What to buy for a season | C | The owner never chose, and bought too much | Third cloud Claude (choice), Mac (how much) | Joined 2 Jan (`line_sheets`, `shared_shoppers`): two to four shoes for a place, and what was passed over can be tried in a second run | Mac, 24 shops: see [SHARED-SHOPPERS](../../world/SHARED-SHOPPERS.md) | The owner picks without looking at which brands sold here. So a gain shows how blind this owner is | One season's order, with what was shown and last season's sales | C until the owner looks at their own sales |
| 4.8 | Filling up to a brand's minimum | E | The minimum is in no export, and can be in pairs | Independent checker | Calculator built for money. Pairs are missing | By hand only | Real minimums | Terms of a shop's ten largest brands | E |
| 4.9 | Closeouts | E | Offers are in no export | Independent checker | Calculator built. Mac's review: holds, it does not know that a shoe fades | By hand only | What is offered in life | A year of closeout emails | E |
| 4.10 | Learning to buy from owners | D | Nobody knows how good these owners are | Founders | Request written | None | All of it | **One season of one owner's orders, with what they had in front of them** | D |

## 5. Cash-flow intelligence

| | Capability | Class now | Limitation | Owner | Built | Checked | Still uncertain | Real evidence needed | Class after the next measurement |
| --- | --- | :---: | --- | --- | --- | --- | --- | --- | --- |
| 5.1 | Takings in 30 and 60 days | B | Shops shrink in the second year | World lane | Joined 2 Jan (`worn_range`, `keeps_up`) | Third cloud Claude, 25 shops: year 2 against year 1 from -13.5% to -10.7% in the middle shop. Smaller and still there | Whether real shops drift | Two years of daily takings | B |
| 5.2 | Bills that are coming | E | Bills of once a quarter or a year are in no 30 days | Independent checker | Calculator built | 49 of 100 payments are in the books | Yearly bills | A year of one shop's bank lines | E |
| 5.3 | Bank balance in 30 and 60 days | B | The same as 5.1. Sales tax is not in the world | World lane | As 5.1 | Checker, 60 fresh shops of `c8930fef`, before `plans_by_sales`: "as today" misses by 0.26 | Sales tax, and owners who mix purses | The same as 5.2 | B |
| 5.4 | Running low within 60 days | E | Too hopeful for a shop younger than 13 weeks | Independent checker | Calculator mended 2 Jan, with the case as a test | 0.90 (older base) | The same as 5.3 | The same as 5.2 | E |
| 5.5 | Which bills go late | C | Two causes in one row | Independent checker | Causes told apart 2 Jan. The list now keeps back wages and rent | Read by the third cloud Claude and the World lane. "No time" holds. 4 in 10 late bills wait because the **owner chose who waits,** and no table of the shop says that | How often nobody got round to it | Ten late bills and why | **May move to B** for "no time" against "short of money" |
| 5.6 | Will the shop close | C | Too many close in the second year, and only for money | Third cloud Claude | Joined 2 Jan: the founders' smallest shop goes by what shops really sell. `owner_leaves` (retiring, illness) is built and off, to be judged by Shaurya's lane | 60 shops, a year: older shops 8 of 100, real ones 6 to 10 (US Census). Second year about three times too many on the older base | How low an owner lets the bank go | A closing rate by age of shoe shops (we have it for firms with staff) | C |
| 5.7 | Whom to pay first | C | Being late cost nothing | World lane | Joined 2 Jan (`pays_first`, `supplier_ends_it`) | World lane, 21 shops, 420 days: letting the largest brand wait a month, six times, costs nothing (+0.2 points, -0.1 to +1.2). It asks for cash and keeps boxes back, and a shop that has the money pays and goes on | What a large brand does to a shop that pays a month late, and then again (questions 38 and 43) | **An owner's answer to both** | C. A model would learn to let everybody wait |
| 5.8 | Free for stock | E | Said 0 when the shop was 4,800 short | Independent checker | Calculator mended 2 Jan, with the case as a test | Bank in 30 days: misses by 26% | Sales tax and yearly bills | The same as 5.2 | E |
| 5.9 | Borrow or not | C | Switched off. Eight loans in 60 shops | Third cloud Claude | `credit_line` is built and off. A trial after 5.6 | None | Who can borrow and at what price | A lender's terms for one shop | C |
| 5.10 | What would happen if | E | Only as good as the world | Mac | The simulator run twice (`stress.py`) | Used every day. Every result has its range | Everything above | A change in a real shop that we said beforehand | E |

## What only the founders can give

1. **What does a large brand do to a shop that pays a month late, and then again? And in the end, after months?** (5.7, questions 38 and 43)
1. **May Jambo see what a shop sent back to a brand?** (1.6) A till usually has it.
2. **Of the models on the shelf today, how many were not there a year ago?** (3.3, 5.1, question 39)
3. **When a shoe is marked down, do full-price shoes sell less that week?** (3.9)
4. **Real papers of one shop,** names blacked out: a season's order with what was shown and last season's sales (4.7, 4.10), five to ten offers for leftovers (3.10), ten deliveries with order and bill (1.5, 2.6), a year of bank lines (5.2).

**Answered on 2 January 2027 by Shaurya, for both founders:** Jambo may see what a brand answers (2.5). A shop can buy the same shoe from two sellers (2.9). An owner marks down what does not sell, or for room, to bring customers (3.9).
