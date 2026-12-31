# A second audit, of the joined base, by somebody who built none of it

Jan 1, 2027. The brief asks that the rebuilt simulator be audited again before anybody calls it done. The first such audit (`06-independent-audit.md`) looked at this lane's line and the hand-over branches. This one looked at what everybody now works on: `ishnoor/realism-rebuild` at `7912a77`, with every joined setting on. An agent that had built no part of it was told to break it. It could change no file. Below are what was done about each finding, and then its report as it wrote it.

**Its verdict in one line:** reorder depth, stock depth, the scorecard and the paired tool can be trusted with a caveat each. **Markdowns, price levels, staff hours and whether an owner follows an adviser cannot.**

## What was done about each finding

| # | Finding | Whose | State on Jan 1 |
| --- | --- | --- | --- |
| 1 | The price rule is lopsided at every shop's own tags | This lane (`world/choice.py`) | **Two mends tried, neither handed over yet** (branch `shaurya/mend-price-kink`, files named on issue #1 first). The first read the share of new buyers the same way up and down. It took the kink away and moved the one-sidedness: a tenth on every tag then earned more in 12 shops of 12. The second puts the kink at each shoe's usual price, what it costs elsewhere, in place of the shop's own tag. In whole runs on seed 42 it gives no pump (a fifth off and a quarter on lose in nearly every shop) and two sides upward: a twentieth on earns more in 8 or 9 shops of 12, a tenth in 5 or 6. **A lower price still pays in 1 shop of 12.** A count by the rule alone, on the first morning, said the opposite for these same shops, so no such count is quoted as a result (N-93). The branch is pushed for the checks lane to take or leave; one seed. N-80 |
| 2 | Never marking down still wins | Open | One cause mended on a branch (N-83). A test of the second cause did not hold: owners who cut only deep excess still lose in 10 shops of 12 (N-84, N-85) |
| 3 | Sending everybody home pays | Wiring and world lanes | Known fault on the base's list. Nothing done here |
| 4 | An honest adviser cannot keep its trust | Whoever holds `world/adviser.py` | Reported on issue #1. N-87 |
| 5 | Knowing what was asked for is worth very little | A weak rule, not a bug | Said in the report (section 4d). N-81 |
| 6 | 33 of 61 planted mistakes were caught by no test | Each lane for its files | **This lane's four have a test each** on `shaurya/mend-audit2-tests` (`529a011`, tests only): three in the scorecard and the price level that never reaches the shoppers. Each test fails when the line is broken again, checked in a copy. The others are reported with their lines. N-88 |
| 7 | Three times the stock opens shops with a bank below zero | World lane | Reported. N-89 |
| 8 | Every storewide sale begins on the same two dates | Whoever holds `world/reasoned_sales.py` | Reported. N-90 |
| 9 | The paired tool compares runs that do not belong together | Checks lane | Reported. N-91 |
| 10 | A closed shop's "at cost" is its sold-up value | By design | The report names the shops that close beside every table. N-92 |
| 11 | Three papers say their rules are not wired, and they are | Their writers | Reported |

**What this audit changes in what this lane had said.** Its finding 1 is this lane's N-80, and it ranks it first where this lane had written "measured, no pump, no mend". It is right: a rule under which no shop can ever be priced too high is a fault whether or not it is a pump. Its test with the share of new buyers set to 1 also shows that the same rule takes a part of every markdown's gain.

**What it did not look at:** a full year, a second run of any shop, the whole test suite, and whether hidden values can be worked out from exported ones.

## Its report

Tree audited: `7912a77` (`ishnoor/realism-rebuild`). Every number is from that tree unless it says `76b236e`. Nothing was fixed, committed or pushed, and no file in the checkout was changed. Lines were broken only in a copy, since deleted.

**How to read the numbers.** Unless said otherwise, a run is 240 days from Jan 5, 2026 with every setting of the joined world on. A result is the change in the shop's result with leftover stock valued at 26 weeks, as a share of the takings of the same shop left alone. "12 shops" means shops 0 to 3 of seeds 42, 101 and 577. "8 shops" is a mix of those three seeds, and "7 shops" the same less one. Each shop was run once per policy, so a sign that repeats over shops means something and a difference under about one point in one shop does not. Its scripts are on the Mac that ran it, in a scratch folder, and are not in the repository.

### Verdict

| Kind of result | Verdict |
| --- | --- |
| Reorder depth | **Can be trusted with the caveat** that it shows direction, not size. Doubling orders lost in 12 of 12 shops, halving was even (6 of 12), and ordering nothing lost in 8 of 12. |
| Adviser comparisons, owner always follows | **Can be trusted with the caveat** that the gaps between advisers are about as small as one shop's noise. Good and bad advice both show up in the money. |
| Adviser comparisons, owner decides by trust | **Cannot be trusted** as a forecast of whether owners would follow. An honest adviser loses trust in nearly every shop. |
| Markdowns | **Cannot be trusted because** "never mark down" won or tied in 12 of 12 shops, and the price rule under it is lopsided (finding 1). |
| Price level | **Cannot be trusted because** a lower price brings only about half to three quarters of the shoppers' reaction and a higher one all of it. |
| Stock depth | **Can be trusted with the caveat** that "too much" is exaggerated: 7 of 12 shops with triple stock open with a negative bank balance. |
| Staff hours | **Cannot be trusted because** sending everybody home wins in 9 of 12 shops (known fault, my numbers). |
| The scorecard | **Can be trusted with the caveat** that a closed shop is valued differently from an open one, and that its valuations are almost untested. |
| The paired tool | **Can be trusted with the caveat** that it will compare runs that do not belong together without saying so. |

### Findings, most severe first

#### 1. The price rule is lopsided at the drawn price, so cutting prices can hardly ever pay

**What is wrong.** When a price goes up, shoppers react in full. When it goes down, only the "new buyers" share of the reaction (0.45 to 0.75) counts. The rest are assumed to be taken from the shoes beside it. That is sensible for one marked-down shoe. When every price in the shop falls together there is no full-price shoe to take from, and the buyers vanish. This is `new_buyers` with `plain` in `world/choice.py` (`beside` and `more_buy`), fed by `Goods.plain`, which leaves `price_level` out.

**It contradicts the known-faults list.** `CONSOLIDATION.md` and `USED-TO-A-SALE.md` say a plainly lower price pays in two shops of three. That is true of the rule without `new_buyers`. It is false of the code as the runs use it. The planned mend, drawing the reaction around the shop's margin, would leave this fault in place.

**Reproduced by the rule alone** (`price_rule.py`, 160 shops, seeds 42, 7, 11 and 101, opening day, computed once):

| Price level | Shops that earn more, as the runs do it | Without `new_buyers` |
| --- | ---: | ---: |
| x0.8 | 18 of 160 (middle shop -13.4%) | 102 of 160 (+6.3%) |
| x0.9 | 27 of 160 | 130 of 160 |
| x1.1 | 5 of 160 | not quoted |
| x1.25 | 1 of 160 | not quoted |

The drawn price was the best of the eight levels tried in 118 of 160 shops. `kink.py` shows the mechanism: in seed 42 shop 0, at x0.8 the middle shoe is wanted 1.9 times as much and the chance that a visitor buys rises 27%.

**Reproduced in whole runs:**

| Price level | Shops better off | Range |
| --- | ---: | --- |
| x0.8, January start | 0 of 12 | -3.4 to -13.1% |
| x0.8, July 6 start | 0 of 8 | -0.9 to -14.1% |
| x0.9 | 0 of 7 | -1.3 to -8.6% |
| x1.1 | 1 of 12 | -5.2 to +4.4% |
| x1.25 | 1 of 12 | -16.1 to +2.6% |

**Test of the cause** (`b5.py`, 7 shops, one run each). With `new_buyers` set to 1, x0.8 wins in 3 of 7 instead of 0 of 7. This is a diagnosis and not a mend, because it also switches off all competition between shoes.

**What it distorts.** Every price-level result, every storewide sale, and part of every markdown result. "Your prices are wrong" can hardly ever be good advice in this world. **Sure:** very, of the mechanism and the direction.

#### 2. "Never mark down" still wins almost everywhere

The first audit found this in 4 shops of 4. It is still true with `reasoned_sales`, `carry_over` and `next_versions` on.

| Test | Shops where never marking down is better | Middle shop |
| --- | ---: | ---: |
| January start, 26 weeks | 12 of 12 (one of them +0.0) | +1.0% |
| Same runs, leftovers sold up at once | 10 of 12 | +1.8% |
| July 6 start | 6 of 8 | +0.7% |
| Triple stock, where clearing should pay | 5 of 7 (3 of 7 if sold up at once) | +0.6% |
| January, with `new_buyers` at 1 | 4 of 7 (the same 7 had 7 of 7) | +0.5% |

- **So finding 1 seems to explain a good part of it.** Without the lopsided rule the 26-week answer becomes two-sided. At cost it still wins in 7 of 7.
- **A sensible clearance does have two sides.** Taking 30% off every seasonal shoe in its last six weeks beat the owner in 10 of 12 shops from January and 4 of 8 from July. It beat "never" in only 4 of 12.
- **A poor markdown is punished.** 40% off everything that sold nothing for four weeks lost in 7 of 8 shops, by up to 14.3%.
- **I suspected the scorecard of flattering leftovers here, and that did not hold up.** See "Checked and found sound".

**What it distorts.** Any claim about markdown timing or depth. Advice to stop all sales would look clever in this world. **Sure:** very, of the result. Fairly, of the cause.

#### 3. Sending all staff home pays (known fault, own numbers)

- Hours set to nothing: better in 9 of 12 shops, middle +14.4%, range -28.2 to +24.8%.
- Three of the four shops with six or more sellers lose (-28.2, -5.0, -4.4%). The fourth gains 6.6%.
- Of 100 shops drawn (seeds 42, 7, 101 and 577), 60 have one seller, and 55 of those 60 pay wages, 46,353 a year in the middle in their own dollars (`staff.py`, computed once).

**What it distorts.** Every staffing result, and any policy that changes how many people walk out. **Sure:** very.

#### 4. An honest adviser cannot keep its trust

`ADVISER.md` already says the real adviser is not trusted in most shops, and that its numbers were from before an answer stood for 28 days. These are from after (`adv.py`, 8 shops, one run each).

| Adviser, owner decides | Shops where trust fell | Orders judged good | Better than no adviser |
| --- | ---: | ---: | ---: |
| `sales` | 8 of 8, ending at 0.05 to 0.43 | 52% of 390 | 3 of 8 |
| `notes` | 7 of 8 | 49% of 390 | 5 of 8 |
| `all-requests` | 7 of 8 | 61% of 527 | 5 of 8 |
| Silly (more of what is overstocked) | 8 of 8, all ending at 0.05 | 4% of 755 | 1 of 8 |

- **Why.** Good advice adds 0.03 and bad advice takes 0.06, so an adviser has to be right two times in three. Even one that knows every request reaches 61%.
- **The owner looks too early.** Of 165 `sales` orders judged bad at 35 days with 91 days on record, 74 (45%) had sold at least half by day 91 and 37 had sold out. For the silly adviser it was 41 of 659 (6%). A longer look would still tell the two apart. My count takes older stock as sold first, so it is approximate.
- **By the rule alone** (`trust_rule.py`), an adviser that knew the true pace would be judged good 71 to 98% of the time in nearly every case. The exception is a size selling two pairs a month in packs of six: 46%, although the box makes money.

**What it distorts.** "Owners stop listening" is an outcome of these constants and not evidence about owners. **Sure:** very, of the numbers. Whether real owners are this strict I cannot say.

#### 5. Knowing what customers asked for is worth very little here

With an owner who always follows, on the same 8 shops:

| Comparison | Shop by shop, in points of takings | Middle |
| --- | --- | ---: |
| `all-requests` over `sales` | +1.1, +1.4, +1.8, -0.1, +1.0, +0.3, -0.2, +0.2 | about +0.6 |
| `notes` over `sales` | -3.1, -0.6, +0.8, -0.2, 0.0, +0.1, +0.1, -0.1 | about 0 |

Following `sales` itself gained in 5 of 8 shops (-3.3 to +1.4%), so advice has two sides. This is not a bug I can point to. It matters because catching unmet demand is the product's main idea. In one shop the notes held 32 lines in a period with 347 first misses. It measures this adviser's simple rule, not the best use of a request book. The first audit warned of the same limit. **Sure:** of the numbers, yes. Of a general conclusion, no.

#### 6. Many rules can be broken without a test noticing

I broke 61 different lines in a copy, one at a time, and ran the test files that guard them. **33 survived.** `CONSOLIDATION.md` says twelve planted mistakes are all caught now, which is a much smaller sample. I did not run the whole suite, so a test elsewhere may catch some.

- **Wiring, where the rule never reaches the run:** floor staff never there, back room never there, keeping stock never billed, `owner_time` ignored, `sound_shops` ignored, `sound_returns` ignored, `price_level` never reaching shoppers, a reasoned markdown never reaching the tag, the reasoned storewide sale never starting, old notes never expiring. Six of these also survived `test_sim_scorecard.py` and `test_sim_generate.py`.
- **Scorecard:** leftover pace ten times too high, salvage divided by 60 instead of 100, and "days below zero" counting the days above zero.
- **Paired tool:** the change divided by the wrong run, and `missed` counting those who were served.
- **Adviser:** ignores what is on order, suggests marked-down or dropped shoes, a list of 50 instead of 5, least worthwhile first, margin left out, 60 spare days instead of 14, an answer standing one day instead of 28, the check for a pack that is too large removed, a put-off that never rests, and starting trust anywhere from 0 to 1.
- **Others:** a second box not restarting the owner's 35 days, price rises unseen by shoppers, new sellers at full speed, and four in `reasoned_sales.py` (storewide sale every day, never, the step ignored, fixed dead days).

**What it distorts.** Nothing today. It means "the suite is green" says little about whether these rules are connected. **Sure:** very, for the files I ran (`mut1.py`, `mut2.py`, `mut3.py`).

#### 7. Triple stock opens many shops with a negative bank balance

With `stock_multiplier=3` and `stock_is_bought`, the extra stock is taken out of the opening cash with no floor. Seven of 12 shops open below zero, down to -1,632,210. All four shops that closed were among them. Seed 42 shop 1 did the same at double stock: it opened at -45,939 and closed on Mar 10.

No bank would allow that opening, so "too much stock kills a shop" is partly built in. The direction still looks right: the five that opened above zero lost 2.7 to 13.4%. Half the stock was even (6 of 12). **Sure:** very.

#### 8. Every shop holds its storewide sale on the same day

A storewide sale of a reasoned owner begins on exactly Nov 27 or Jul 15 (`dates.py`, 2,000 shops, seed 42, computed once). 59% hold the November one and 20% the July one too. The code calls it "the weekend after Thanksgiving", but Nov 27 is a Friday only in 2026. It is a Saturday in 2027, a Monday in 2028, a Tuesday in 2029 and a Wednesday in 2030.

**What it distorts.** Any data pooled over shops gets one artificial spike, and runs in later years put the sale midweek. **Sure:** very.

#### 9. The paired tool compares runs that do not belong together

Reproduced with `pairtool.py` (seed 42, shop 1):

- A 30-day run against a 60-day run printed "sales +95.6%, up 1 of 1" with no warning.
- With two shops before and one after, the missing shop is dropped and the table says "of 1".
- A kept row does not say which settings or which commit it came from.

**What it distorts.** Nothing if used with care. A stale or half-finished file gives a clean-looking wrong answer. **Sure:** very.

#### 10. A closed shop's "at cost" result is not at cost

This is by design, but it changes how the column reads. In seed 42 shop 1 with double stock, my hand sum at cost is +183 and the card says -82,743, because all four results of a closed shop use the sold-up value. It is no longer kind to closed shops. But a policy that closes one shop can swing "at cost" by the whole value of its shelves, so closures should be reported beside it. **Sure:** very.

#### 11. Smaller things

- **Whether the owner drops slow shoes hardly matters.** Never dropping any changed the result by -0.4 to +1.6% in 8 shops, and by 0.1% or less in six of them. Dropping half the range on day 60 lost in 7 of 8, so the bad case exists.
- **Some papers are out of date** (read, not run): `DEPARTMENTS.md` and `SIZE-RUNS.md` say their rules are not wired, and `USED-TO-A-SALE.md` says nothing changes yet. All three are on in a run.

### Suspected pumps that did not pay

| Policy | Shops better off | Range |
| --- | ---: | --- |
| 20% off for ever | 1 of 12 | -9.8 to +2.2% |
| 5% off for ever (seed 42) | 2 of 4 | -2.0 to +2.7% |
| 20% off, 30 days on and 30 off (seed 42) | 0 of 4 | -0.8 to -6.8% |
| Tags up 25%, then 20% off for ever (seed 42) | 2 of 4 | -0.9 to +1.8% |
| Orders doubled | 0 of 12 | -0.5 to -25.7% |
| Ordering nothing | 4 of 12 | -34.8 to +36.6% (the best is a new opening) |
| Triple stock | 0 of 12 | -2.7 to -177.6% |

### Checked and found sound

- **The money adds up.** I added two 200-day shops by hand from their parquet files. Bank movement matched to the cent. The at-cost result matched for the open shop, and for the closed one once its shelves are valued as sold up. `paired` gave the same results as the scorecard.
- **The 26-week value of leftovers is about right.** I asked the same shop's hidden demand for the following 182 days (`future.py`, 6 shops, two start dates, two policies). The card was off by -3.1 to +8.5% of takings, and the gain from "never mark down" moved by 1.3 points at most. This clears the scorecard of causing finding 2.
- **No number wraps round, and medians do not hide losses** (read in the code, not provoked): the money columns are signed, and the paired tool prints how many shops went up and down beside each median.
- **The adviser sees only what it should.** I recorded everything handed to it on 118 and 53 evenings in two shops. Stock always matched the records. Its sales never exceeded the till's, and differed on 4 of 59,826 lines in one shop, which I did not trace. The `sales` adviser gets no notes even where the shop keeps some, and `notes` gets exactly the notes.
- **An adviser nobody follows changes nothing.** Orders, sales and prices were identical in one shop over 150 days.
- **A diagnosis run is refused by the export,** and an honest run's export holds only observed tables.
- **An answer now stands.** Of 254 sizes asked about at least twice in one 28-day spell, 9 got both a skip and something else. In 8 of them trust had moved.
- **Switched off means unchanged.** With the plain settings and with the older audit settings, all tables were identical between `76b236e` and `7912a77` (two shops, 90 days, 184 table digests).
- **The new connections are on** (`conn.py`, 24 shops, seeds 42 and 7). Collections arrive mostly in February, March and August. All 4,499 seasonal items fall in the trade's season, ageing touches 3,606 of them, and 96 next versions appear in 2026. Size lists match the paper. Used-to-a-sale works: a permanent sale no longer pumps.
- **Tests I ran pass:** 157 in eight files on the checkout, and 286 rule tests on the unbroken copy.

### What I did not get to

- A full year, a second run of any shop with other dice, or anything beyond 12 shops. Sizes of effects are therefore rough.
- The whole test suite, and whether its other files catch the 33 surviving breaks.
- "Switched off" for each new setting by itself. I compared whole sets of settings only.
- Mixed currencies in one comparison. I worked in shares of each shop's own takings throughout.
- Supplier offers and typed departments, which are not connected yet.
- Leaks through the exported numbers themselves. I checked which tables are exported, not whether hidden values can be worked out from them.
