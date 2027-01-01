# The 47 capabilities, one by one

Asked for by Ishnoor on 2 January 2027. Kept by the checks lane (Ishnoor's Mac). The classes and how they were measured are in [READINESS.md](READINESS.md), the evidence in [ENGINES.md](ENGINES.md).

**How a class changes:** only after it was measured on fresh made-up shops, on the joined base, by somebody who did not build the change. Code that is written moves nothing. A rule that makes the world easier to predict than we can defend is not a mend. **Nothing here was compared with a real shop, and no model was trained.**

**Classes:** A ready for an experiment if the founders approve, B within limits, C the simulator needs one thing first, D needs real evidence, E better as arithmetic.

**Today:** 5 A, 10 B, 14 C, 2 D, 16 E. **No class has moved yet.**

The review of the calculators (E) by the Mac is on issue #1, 2 January: seven faults with a case each, all in the checker's hands.


## 1. Inventory discrepancy detection

| | Capability | Class now | Limitation | Owner | Built | Checked | Still uncertain | Real evidence needed | Class after the next measurement |
| --- | --- | :---: | --- | --- | --- | --- | --- | --- | --- |
| 1.1 | Which records are wrong tonight | A | None for an experiment. Worth little here: perfect records earn +0.2 points | Independent checker | In place. Counts can now be wrong and cost hours (`counts_are_work`, joined 2 Jan) | Not measured on the joined base yet | How often real records are wrong. A founder said 35 to 65 of 100, we find 6 to 7, and the two are not the same measure | Two full counts of one shop, size by size, beside its records | A, to be measured again |
| 1.2 | Record says some, shelf is empty | B | Rare (1.5 of 100), and silence says nothing | Independent checker | In place | Not measured on the joined base yet | Whether a good seller that falls silent says more in a busy real shop | The same counts, with the days since the last sale | B |
| 1.3 | Why it was wrong: swap, typing, gone | B | One gap in five has no known cause | Independent checker | Causes are in hidden tables. A count that was written down wrong is a new cause | Not measured on the joined base yet | Gaps from before the first day will never have a cause | Notes of a shop on why a count was off | B |
| 1.4 | Stolen or broken | C | No broken pair is ever written down | World lane | Not built. Asked for on 2 Jan (a broken pair that somebody writes off) | None | Share of losses that a shop writes off | A shop's write-offs of a year, with reasons | C |
| 1.5 | Delivery typed in wrong | E | Every size has its own line on a bill here | Independent checker | Calculator built. Mac's review: holds | 99 of 100 found on 60 shops (older base) | Real bills with one total | Ten real deliveries: order, packing slip, bill, and what was typed in | E |
| 1.6 | How much vanishes | E | With `brand_swaps` it counts pairs that went back to a brand as lost | Independent checker | Calculator built. Mac's review: one fault, reported 2 Jan | 0.87 on the older base | Shops that hardly ever count | A year of one shop's count corrections | E |
| 1.7 | What to count next | E | Gives the same 20 sizes every evening | Independent checker | Calculator built. Mac's review: one fault, reported 2 Jan | 11 of 100 wrong dollars on one evening. Never followed for a month | What an owner will really count | How many sizes an owner counts in a week | E |
| 1.8 | What counting more is worth | C | Counts cost nothing and were never wrong | Mac | Joined 2 Jan (`counts_are_work`, World lane) | World lane, 24 shops: counting the best sellers weekly -0.6 points (-1.0 to -0.3). Not measured on the joined base yet | Pairs counted in an hour (150 to 600 is a guess) | One count with a stopwatch | C until measured on fresh shops |

## 2. Supplier reliability intelligence

| | Capability | Class now | Limitation | Owner | Built | Checked | Still uncertain | Real evidence needed | Class after the next measurement |
| --- | --- | :---: | --- | --- | --- | --- | --- | --- | --- |
| 2.1 | Will this box be late | B | Mostly chance (0.64), and that may be true of life | Independent checker | In place. Brands that change: see 2.8 | Not measured on the joined base yet | Whether real brands differ more than ours | A year of orders with promised day and day of arrival | B |
| 2.2 | When will an overdue box come | E | Boxes that never came are left out, so it is hopeful | Independent checker | Calculator built. Mac's review: holds | Middle wait 8 days, as in the audit | The same as 2.1 | The same as 2.1 | E |
| 2.3 | Is the brand in trouble now | B | Trouble comes in fixed fortnights, the same days for all brands | World lane | Not built. Asked for on 2 Jan (trouble that lasts a drawn time) | None | How long trouble lasts | The same as 2.1 | B |
| 2.4 | Will something be missing | B | One column mixed three causes | Independent checker | Mended 2 Jan: `why_missing` tells short, refused and called off apart | 96 of 100 lines right by dates alone, by the checker | Shops that do not note who cancelled | Packing slips against orders | B |
| 2.5 | Will the brand have it at all | C | What a brand answers is in no export | Founders | The table is there and closed on purpose. Question written | None | Without a brand's stock list it stays close to a coin | **A yes or no: may Jambo see what brands answer?** And one brand's stock list | C |
| 2.6 | Wrong bills | E | Needs a bill line for each size | Independent checker | Calculator built. Mac's review: holds | 99.8 of 100 | Bills with one total, freight and tax on the same bill | Twenty real bills with their orders | E |
| 2.7 | A score for each brand | E | 18 boxes a brand in two years | Independent checker | Calculator built, pulled to the average. Mac's review: holds | By hand only | A lasting change (2.8) makes old boxes misleading | The same as 2.1 | E |
| 2.8 | Is a brand getting worse | C | Brands never change here | Third cloud Claude | Rule written (`brand_turns`), patch to come | Tests of the rule only | How many brands change, and how much | Two years of 2.1 for the same brands | C |
| 2.9 | Whom to order from | C | No shoe has two sellers | Founders | Question written. If the answer is never, drop it | None | Whether the choice exists at all | **Ask: can you ever buy the same shoe from two sellers?** | C |

## 3. Deadstock prediction

| | Capability | Class now | Limitation | Owner | Built | Checked | Still uncertain | Real evidence needed | Class after the next measurement |
| --- | --- | :---: | --- | --- | --- | --- | --- | --- | --- |
| 3.1 | The list of slow shoes | E | A shoe that came last week looks slow | Independent checker | Calculator built. Mac's review: one fault, reported 2 Jan | 0.90 in a shop, 91 of 100 dollars (older base) | Shops with less than a year of sales | One shop's stock and sales of two years | E |
| 3.2 | Pairs left in 26 weeks | A | Rates are too high to quote. Season buys were too large in every shop | Mac (stock levels), Independent checker | `shared_shoppers` built 2 Jan: owners allow for a fuller season | Running on 24 fresh shops | How fast a real shoe fades | The same as 3.1 | A, to be measured again |
| 3.3 | New shoe that will not make it | B | Only 23 shops had enough new shoes | Independent checker, World lane | The range that renews itself is being built by the World lane | None | How many new styles a real shop takes in a year (question 39) | Styles by first sale, two years | B |
| 3.4 | Asleep or dead | A | Needs a year of history | Independent checker | In place | Not measured on the joined base yet | The same as 3.2 | The same as 3.1 | A, to be measured again |
| 3.5 | Why it is dead | C | No answer key for the cause | Independent checker | Built 2 Jan (`answers.py`, `reasons.py`) | By the checker, still to be read by another | Several causes at once | An owner's own word on 20 dead shoes | C until checked |
| 3.6 | Broken runs: finding them | E | None | Independent checker | Calculator built. Mac's review: holds | By hand only | From how many sizes on a run is broken | What owners call broken | E |
| 3.7 | Broken runs: what they cost | C | The sizes left sell as well or better | Third cloud Claude | Rule written (`broken_runs`), no effect is in its range, patch to come | Tests of the rule only | Size of the effect | Sales by size before and after the middle sizes went | C |
| 3.8 | How much more sells at a discount | B | Only on runs with the coin. One average effect, no best depth | Independent checker | In place, the coin is a script | Not measured on the joined base yet | What a discount takes from the shop's other shoes | A real shop that cuts half of its slow shoes by a coin | B |
| 3.9 | Whether and when to mark down | C | Never doing it gains in 21 of 48 shops and loses in 7 | Mac | Open. Season buys that are too large were part of it: being tested | 48 shops, 1 Jan: +0.8 (+0.3 to +1.3) | Why owners mark down (question 37) | **An owner's answer: is it room, money or looks?** | C |
| 3.10 | What leftovers still fetch | D | One price a shop, for ever | Founders | Request written | None | All of it | **Five to ten real offers: pairs, cost, tag, month** | D |

## 4. Purchasing optimisation

| | Capability | Class now | Limitation | Owner | Built | Checked | Still uncertain | Real evidence needed | Class after the next measurement |
| --- | --- | :---: | --- | --- | --- | --- | --- | --- | --- |
| 4.1 | How many will be wanted | A | The plain rule to beat is wrong for new shoes, so a model would look too good | Independent checker | In place. Rule's fault reported 2 Jan | Not measured on the joined base yet | How fast demand moves in life | Two years of sales and stock by size | A, once the rule is mended |
| 4.2 | Demand that sales do not show | B | How many leave without a word is a guess | Mac | In place, drawn for each shop. Some leave without a word (`on_the_wall`) | Not measured on the joined base yet | The same. It can only be asked, never seen in sales | A tally of two weeks: who asked and left with nothing | B |
| 4.3 | Split over sizes | E | A size that is often gone looks small | Independent checker | Calculator built. Mac's review: holds | 3 to 4 of 100 pairs wrong | Kinds of sizes in real files | The same as 4.1 | E |
| 4.4 | A shoe nobody has sold yet | C | Appeal is a throw tied to nothing visible | Third cloud Claude | Rule written (`brand_taste`), patch to come | Tests of the rule only | How much of a shoe's luck is its brand | First-season sales of 50 new styles with brand and kind | C |
| 4.5 | Reading a new shoe after two weeks | A | None for an experiment | Independent checker | In place | Not measured on the joined base yet | The same as 4.1 | The same as 4.4 | A, to be measured again |
| 4.6 | What to reorder, how much, when | E | Orders a whole box of 12 for a size that sells one in 20 weeks | Mac (rule), Independent checker (file) | Calculator built. Fault reported 2 Jan. Mac: six weeks +1.7 on 24 fresh shops | 24 fresh shops | Whether it holds when season buys are right | A shop that follows it, later | E |
| 4.7 | What to buy for a season | C | The owner never chooses, and bought too much | Third cloud Claude (choice), Mac (how much) | `shared_shoppers` built 2 Jan. A collection with more styles than the owner takes: asked for, after 4.4 | Running | How owners size a season | One season's order, with last season's sales | C |
| 4.8 | Filling up to a brand's minimum | E | The minimum is in no export, and can be in pairs | Independent checker | Calculator built for money. Pairs are missing | By hand only | Real minimums | Terms of a shop's ten largest brands | E |
| 4.9 | Closeouts | E | Offers are in no export | Independent checker | Calculator built. Mac's review: holds, it does not know that a shoe fades | By hand only | What is offered in life | A year of closeout emails | E |
| 4.10 | Learning to buy from owners | D | Nobody knows how good these owners are | Founders | Request written | None | All of it | **One season of one owner's orders, with what they had in front of them** | D |

## 5. Cash-flow intelligence

| | Capability | Class now | Limitation | Owner | Built | Checked | Still uncertain | Real evidence needed | Class after the next measurement |
| --- | --- | :---: | --- | --- | --- | --- | --- | --- | --- |
| 5.1 | Takings in 30 and 60 days | B | Shops shrink in the second year | World lane | `worn_range` joined 2 Jan: half of the slide gone (48 shops, World lane). The other half is being built | World lane, once. Not measured on the joined base yet | Whether real shops drift | Two years of daily takings | B |
| 5.2 | Bills that are coming | E | Bills of once a quarter or a year are in no 30 days | Independent checker | Calculator built | 49 of 100 payments are in the books | Yearly bills | A year of one shop's bank lines | E |
| 5.3 | Bank balance in 30 and 60 days | B | The same as 5.1. Sales tax is not in the world | World lane | As 5.1 | Not measured on the joined base yet | Sales tax, and owners who mix purses | The same as 5.2 | B |
| 5.4 | Running low within 60 days | E | Too hopeful for a shop younger than 13 weeks | Independent checker | Calculator built. Fault reported 2 Jan | 0.90 (older base) | The same as 5.3 | The same as 5.2 | E |
| 5.5 | Which bills go late | C | Two causes in one row. And the list says that a brand can be paid with tomorrow's wages | Independent checker | Causes told apart 2 Jan. Fault in the list reported | By the checker, still to be read by another | How often nobody got round to it | Ten late bills and why | C until checked |
| 5.6 | Will the shop close | C | Too many closings to believe, and they come from what owners take out | Third cloud Claude | Being looked into. 2 of 16 close when owners take nothing, and not 7 | Third cloud Claude, 16 shops | How low an owner lets the bank go | A published closing rate by age, beside ours | C |
| 5.7 | Whom to pay first | C | Being late cost nothing | Mac | Joined 2 Jan (`pays_first`, `supplier_ends_it`, World lane) | 48 shops, two years, World lane: 15 of 48 close, and 19 before. Not measured on the joined base yet | What a supplier does in the end (question 38) | **An owner's answer to question 38** | C until measured on fresh shops |
| 5.8 | Free for stock | E | Says 0 when the shop is 4,800 short | Independent checker | Calculator built. Fault reported 2 Jan | Bank in 30 days: misses by 26% | Sales tax and yearly bills | The same as 5.2 | E |
| 5.9 | Borrow or not | C | Switched off. Eight loans in 60 shops | Third cloud Claude | `credit_line` is built and off. A trial after 5.6 | None | Who can borrow and at what price | A lender's terms for one shop | C |
| 5.10 | What would happen if | E | Only as good as the world | Mac | The simulator run twice (`stress.py`) | Used every day. Every result has its range | Everything above | A change in a real shop that we said beforehand | E |

## What only the founders can give

1. **May Jambo see what a brand answers to an order?** (2.5) Yes or no.
2. **Can a shop ever buy the same shoe from two sellers?** (2.9) If not, we drop it.
3. **Why does an owner mark down: room, money or looks?** (3.9, question 37)
4. **What does a brand do in the end that is not paid for months?** (5.7, question 38)
5. **Of the models on the shelf today, how many were not there a year ago?** (3.3, 5.1, question 39)
6. **Real papers of one shop,** names blacked out: a season's order with last season's sales (4.10), five to ten offers for leftovers (3.10), ten deliveries with order and bill (1.5, 2.6), a year of bank lines (5.2).
