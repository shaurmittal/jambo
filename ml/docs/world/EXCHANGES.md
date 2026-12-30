# Shoppers who bring a pair back for another size

Without this setting every return is money back, and no size comes back more than another. In a shoe shop many pairs come back because they do not
fit, and the person wants the size beside it. The code is `world/exchanges.py`.

**Why it matters for Jambo.** The records then have a 9 sold, a 9 back and a 10 sold, for one person who wanted one pair. A tool that counts
sales by size sees one 9 too many. And when the 10 is not there, the shop loses a buyer who had already paid.

**Every number below is our assumption.** None was measured in a store, and none comes from a dataset. The founders are asked: of 10 pairs that come
back, how many are for the size, and how many of those people take another size on the spot? Does the till book it as one exchange, or as a return and a
new sale?

**It is off by default.** `--exchanges` switches it on.

## How it works

1. **Nobody brings back more than before.** Who returns something, when, and for how much stay as they are.
2. **Only what comes back unworn** can be for the size. Who brings a worn or damaged pair wants their money.
3. **Part of those did not fit.** Most were too small.
4. **Part of these people ask for the size beside, right after the refund.** The others only take their money.
5. **Who had left with the size beside theirs** ([next size](NEXT-SIZE.md)) asks for the one they came for in the first place.
6. **If that size is gone, they leave with their money.** If the shoe has no such size, they never ask.
7. **Once only.** What they get now fits.

## What a store draws

| What | Today | Range | Drawn | Why this range |
| --- | --- | --- | --- | --- |
| Of what comes back unworn, how much is for the size (`for_the_size`) | None | 20 to 80% in a shoe store, 10 to 60% in a clothes store | Evenly | Fit is the plainest reason to bring back a shoe. Clothes also come back for how they look |
| Of those, too small and not too large (`too_small`) | | 50 to 90% | Evenly | Too large can be worn, too small cannot |
| Of those, who asks for the other size (`takes_another`) | | 30 to 100% | Evenly | From a shop that people only want their money from to one they like |

## One trial

8 stores of each of the seeds 42, 7, 11 and 23 for 480 days from 5 January 2026, at `366d883`, with the settings of the trial in
[CUTS-HOURS.md](CUTS-HOURS.md) but not `cuts_hours`. A script outside the repository did what the last section asks for. Computed by the session that built this. The script
of the first trial never let one of these sales reach the records late, as other sales do. Mended, it gives what the wired code gave the wiring lane (`4b06fb7`) in each of the
five rows on returns, asks, units sold and closed stores. The other rows were computed once.

| 32 stores | Without | With |
| --- | ---: | ---: |
| Things brought back | 67,039 | 67,212 |
| Asked for another size then | 0 | 13,128 (one in five) |
| Got it | 0 | 11,368 (87%) |
| Units sold | 407,999 | 419,724 |
| Units sold less returns | 340,960 | 352,512 |
| First choices missed, average store | 25.7% | 25.7% |
| Stores that lose money | 16 | 11 |
| Closed for good | 3 | 2 |

- **It makes stores earn more, and that is a side effect to know about.** A return used to be a sale undone. Now part of them end in a sale. **So fewer
  stores lose money, 11 and not 16,** without a single shopper more. Whoever weighs the number of stores that lose money has to know whether this was on.
- **First choices missed do not move,** and those who ask for another size are not in that number.
- **6 of the 32 stores take nothing back,** so nothing changes there. This trial had 2 such shops in 10, and not the 3 in 10 of point 8 below.

## What the records show

**A refund and a sale at the same moment, with nothing else that links them.** A real till may book the two as one exchange. If the founders say that it does, the link
is something the store can see, and it needs a column of its own. Until then only the shared time gives them away.

## What stays equal between two buying rules, and what does not

What everybody wants stays equal, and so does who would ask for another size. Whether they bought something that can come back goes by the
shelf, as for every return today. So the number of such asks is not quite equal, and the policy table should count them apart or leave them out.

## What the runtime has to change to switch it on

**Wired on 29 December 2026,** as described here, but for the dice of point 9 and for point 8 itself, which are the audit lane's. The names are those of `core/store_run.py` at `366d883`.
Three things that the points leave open:

- **The refund and the sale have the very same time.** So whoever looks for it finds every exchange that worked out.
- **The answer key has these asks in a column of their own,** `exchange_requests`. A score against demand adds them to what people asked for first.
- **The policy table takes runs with it.** It leaves the asks out of its requests and lost sales, and has what came of them in the money.

1. **A setting `exchanges`** in `WorldOptions`, off by default. It means nothing where `operation_rules` allow no returns.
2. **Once per store:** `exchanges(seed, store)`, and `sizes_beside(rows)` of `next_size.py`.
3. **In `_take_back`, after the refund,** for a pair that can be sold again and that was not itself bought in an exchange: `asks_instead(...)` with the id of the
   request it was bought with, its first choice, and what they took. With `on_the_wall` the first choice is what they asked for.
4. **An answer is a request at that moment:** `Request(f"{request_id}/exchange", at, answer)`, without second choices and without a plan to return. The checkout
   decides as for everybody. The pair that just came back is on the shelf again by then.
5. **How it counts,** as the integrator proposed: it is demand for the new size on the day of the return. It is no new person and no first choice for row 6, for `truth.py` and
   for the counts of people, and the conversion leaves it out. No visit is added.
6. **No other rule hears of it:** not `comes_again`, `on_the_wall`, `next_size`, `patient_shoppers` or `lost_shoppers`.
7. **Hidden truth.** `return_reasons` could say `size` for all who bring something back for the size. The world only says who asks for another, so this needs one more
   answer of the world if somebody wants it. `resolved["exchanges"]` holds the three numbers of the draw. None of it is ever a feature.
8. **More shops with final sale** (`FINAL_SALE` in `operations.py`, 29 December). Ishnoor: a shop that does not swap gives no money back either ("No, final sale"), and of ten
   shops about three are like that, give or take. So each run draws a share of its own, 20 to 40%. Without this setting it is two in ten. So where `store_operation_rules` is on: `operation_rules(seed, store_id, swaps=options.exchanges)`.
   The shops that take nothing back today stay so, and more join them, none to one in five. No other event of the four changes. **Not wired yet.**
9. **Papers.** The data card, which says today that nobody exchanges, and the dice in `simulate/audit/dice.py`: `exchanges-v1/` and `exchanges-shopper-v1/`.

## What it does not do

- **Whoever took the wrong size comes back no more often than others.** In life they would.
- **No shoe runs small or large.** That would send the same size of the same shoe back again and again, and is what an owner would most like to hear.
- **Nobody takes another shoe instead,** and nobody sends it back by post.
- **The owner does not count an exchange apart.** To their orders the 9 was sold and the 10 was sold.
