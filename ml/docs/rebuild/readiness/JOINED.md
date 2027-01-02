# The joined code, measured on 60 fresh shops

2 January 2027, by the independent checker. Code `c8930fef`, seeds 4001, 4003 and 4007, 20 shops each, two years, everything in `REBUILT` on. Each figure was computed once. Beside it stand the 60 shops of the audit (`b55f44eb`, seeds 3301, 3407, 3511). They are other shops, so small differences say nothing. Nothing was trained, and no real shop was compared.

**Newer:** the base of 2 January is measured in [PLANS.md](PLANS.md), and the one after it in [ALL-FOUR.md](ALL-FOUR.md).

**This is a "before".** On 1 January the seven new rules went into `REBUILT` (`c1407458`), and they are not in here.

## What matters

1. **No class changes.** All questions of class A still have something to find, by nearly the same score.
2. **Shops still close too often in their second year, and still sell less.** The joining did not mend it.
3. **There is room above the plain rule for demand,** and most of it is in young shoes.
4. **How much vanishes (1.6) needs one more table in the export:** what went back to a brand.

## Closings and the slide

In brackets what 90 of 100 such counts would give. The Census has 6 to 10 of 100 a year for older shoe and clothing firms, 14 for small ones and 19 to 21 for a first year (R4-037, R4-038).

| Closed | Audit, first year | Audit, second | Joined, first year | Joined, second |
| --- | ---: | ---: | ---: | ---: |
| All | 5 of 60 | 13 of 55 (24%) | 5 of 60 | 11 of 55 (20%, 13 to 30) |
| New openings | 2 of 8 | 2 of 6 | 2 of 5 | 2 of 3 |
| Older shops | 3 of 52 | 11 of 49 (22%) | 3 of 55 (5%) | 9 of 52 (17%, 10 to 27) |
| Older, under $250,000 | 2 of 19 | 8 of 17 | 3 of 24 (12%) | 6 of 21 (29%, 16 to 46) |
| Older, from $250,000 | 1 of 33 | 3 of 32 | 0 of 31 | 3 of 31 (10%, 4 to 22) |

**A warning about small numbers:** after 40 of these shops I reported none closed in the first year. The last 20 had five. So 40 shops are too few for closings.

The 44 shops that stayed open, the same half-year one year later, middle shop:

| | Third against first | Fourth against second |
| --- | ---: | ---: |
| People who set out for the shop | 0.98 | 1.01 |
| People who came | 0.92 | 1.00 |
| Takings | 0.84 (32 of 44 fell) | 0.91 (30 of 44 fell) |
| Stock at cost | 1.23 | 1.01 |
| Ordered | 0.57 | 0.90 |

As many people set out as before, and fewer buy. So the slide is inside the shop and not in the street.

## The capabilities that can be learned

In brackets inside the middle shop.

| | Audit | Joined | Class |
| --- | ---: | ---: | :---: |
| 1.1 Record wrong, by units on record | 0.80 (0.74) | 0.75 (0.73) | A |
| 2.1 Box late, by the brand's past | 0.64 (0.58) | 0.64 (0.57) | B |
| 2.4 Box with a line missing, best rule by hand | 0.79 (0.76) | 0.82 (0.75) | B |
| 3.2 Pairs left, agreement with the rule | 0.78 | 0.71 | A |
| 3.3 New shoe that will not make it | 0.78 (0.83) | 0.80 (0.79) | B |
| 3.4 Asleep or dead, a year behind it | 0.79 (0.81) | 0.76 (0.76) | A |
| 4.1 Plain rule, pairs off for each wanted, 13 weeks | 0.67 | 0.69 | A |
| 4.4 New shoe, best single sign | 0.24 | 0.22 | C |
| 4.5 New shoe after two weeks | 0.53 | 0.56 | A |
| 5.3 Bank in 30 days "as today", miss | 0.26 | 0.26 | B |
| 5.6 Closing, by weeks in the bank | 0.92 | 0.89 | C |

And of the arithmetic: 1.5 finds 99 of 100 typing mistakes as before, 2.6 finds 99.7 of 100 wrong bills as before. Shops hold fewer pairs that nobody asks for (51 of 100, and 58 before).

**Bills go late more often:** in 68 of 100 cases a bill goes over a week late within 60 days, and in 46 before. Weeks in the bank say little about it any more (0.56, and 0.66 before).

## 1.6: what vanishes

My rule fell from 0.86 to 0.42 on the joined code. Two causes, both found in the books, which balance:

- **Pairs that went back to a brand** look stolen. Only `brand_deals` says so, and no export has it. A real shop knows what it sent back. **Proposal to the Mac: export it.**
- **Pairs that were typed in and never came** look stolen too. The brand's bill gives them away, so the rule now takes them off.

| Agreement with what was really lost | Audit's shops | Joined |
| --- | ---: | ---: |
| The old rule | 0.86 | 0.42 |
| With the bills (what an export allows today) | 0.91 | 0.63 |
| And with what went back to brands | 0.91 | 0.92 |

The audit's 60 shops were not looked at when the rule was changed.

## 3.5: why a shoe is dead

9,619 dead shoes in 49 shops, by the rate the simulator itself gives each shoe (`arithmetic/rate.py`): 49 of 100 faded, 27 were never wanted, 11 were too many, 7 are out of season and 6 had bad luck. In 94 of 100 that faded it is the shoe itself, in 3 fewer people come, in 3 the others crowd it out. A rule by hand on the shop's own sales is right in 47 of 100, and always saying "faded" in 49. **So the rule by hand is worth nothing here, and a model would have to beat 49.**

## 5.5: why a bill goes late, laid beside what the owner did

I wrote down what each owner decided on the day a bill fell due, in 24 shops of 400 days: 12 as they come (seeds 6007, 6011, 6029) and 12 picked because they have little money. `why_late` sees only the books and how many days the owner looks ahead. It never sees the decision.

| What `why_late` says | How often the owner's decision agrees |
| --- | ---: |
| "No time" | 4,491 of 4,635 in the usual shops, 941 of 990 in the tight ones |
| "No money" or "kept back", taken together | 2,722 of 2,792 in the tight shops (the owner held it back or tried and had too little) |

- **The two words "no money" and "kept back" cannot be held apart by this check.** The owner holds a bill back in both cases.
- **It misses some:** of 2,489 bills that owners held back in the tight shops it calls 421 "other" and 45 "no time".
- **The 12 usual shops held nothing back at all.** So everything about "kept back" comes from the 12 tight ones.
- Together the two reasons come up within 60 days on 16 of 100 evenings, and weeks in the bank tell them at 0.88 (60 shops).

## What an older shop sells of what its owner plans for

First year of the 55 older shops. `plans_by_sales` takes 0.50 for all three. That half was read off 16 other shops.

| Really sold, as a share of the plan | A quarter has less than | Middle | A quarter has more than |
| --- | ---: | ---: | ---: |
| Cost of the goods sold | 0.46 | 0.58 | 0.74 |
| Takings | 0.41 | 0.54 | 0.71 |
| What is left after the goods | 0.33 | 0.45 | 0.54 |

Under $250,000 of sales the middle is 0.48, 0.44 and 0.34. So one half for everybody is about right in the middle. **The low figure for small shops is mostly the sorting:** a shop that sells far below its plan lands among the small ones because of it. Sorted by the plan, 60 newer shops show nothing of the kind ([PLANS.md](PLANS.md)).

## Days of outgoings in the bank

JPMorgan Chase counted real small retailers on an average day from February to October (R4-039). `scripts/cushion.py` counts ours in the same way and the same months.

| | Shops | A quarter has less than | Middle | A quarter has more than |
| --- | ---: | ---: | ---: | ---: |
| **Real, all small retail** | | **10** | **19** | **45** |
| Ours, first year, under $250,000 | 24 | 13 | 34 | 53 |
| Ours, first year, from $250,000 | 33 | 56 | 86 | 102 |
| Ours, second year, under $250,000 | 18 | 12 | 17 | 24 |
| Ours, second year, from $250,000 | 29 | 41 | 71 | 97 |

**Our small shops are near the real figure already, and the large ones hold several times as much.** Most of the real firms are very small, so they compare with our small shops best. What a real shop of half a million dollars holds is not known to us. These shops are from before `plans_by_sales`.

## What I could not check

- Whether any of this holds in a real shop.
- Single causes: seven lanes' work was joined at once, so a difference between the columns cannot be given to one rule.
