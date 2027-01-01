# Whom an owner pays first when the money is short

Without this a shop pays the rent and the wages, and then the oldest bill of a supplier, whoever that is, down to the last dollar. **So the money for Friday's wages goes to whoever happened to send a bill,** and every brand waits the same way.

**The setting is `pays_first`, off by default.** It was connected on 1 January 2027. The code is `world/pays_first.py`, the patch for the runtime is [trial/pays-first-runtime.diff](trial/pays-first-runtime.diff).

## What Ishnoor said (1 January 2027), as the checks lane wrote it down

Own pay goes first, then small suppliers wait (30 or 60 days become 45 to 75), then the accountant and the like, then rent by agreement. Staff, tax, power and the one or two big brands are paid on time. Big brands hold boxes sooner, and small ones wait 15 to 30 days. **These are middles of ranges with exceptions, and no measurements.**

## How it works

1. **The owner goes day by day through the next one to three weeks:** what is in the bank, what the shop takes on a day, and the rent and the wages on the day they are due.
2. **Nobody gets money that will be missing for the rent or the wages,** not even a main brand.
3. **A small supplier gets none that will be missing for a main brand either.** After some weeks of waiting it is a bill like a main brand's.
4. **A main brand is one of the one or two that the shop plans to buy most from.** The owner knows that from their own plan, and not what kind of a brand it is.
5. **A large brand loses patience sooner.** Then it wants cash, and it keeps the boxes that are ready to go until it is paid. The owner then pays it like a main brand.
6. **Own pay and rent by agreement** are rules we have already (`owner_pay`, `rescues`). There is no accountant's bill in our world.

| What | Range | Where it is from |
| --- | --- | --- |
| Owners who pay the oldest bill first, as today (`AS_IT_LIES`) | 1 in 5 | Our assumption, for the exceptions |
| Main brands (`MAIN_BRANDS`) | 1 or 2 | Ishnoor |
| Days the owner looks ahead (`LOOKS_AHEAD_DAYS`) | 7 to 21 | Our assumption |
| Days a small supplier waits (`LETS_WAIT_DAYS`) | 10 to 30 | Around Ishnoor's 15 |
| An established brand wants cash and keeps boxes | 3 to 20 days late, and takes no orders 5 to 30 days later | Our assumption. Ishnoor: sooner than a small one |
| A small brand does | 10 to 45 days late, and 10 to 60 days later | Around Ishnoor's 15 to 30 |
| A badly run brand | As before, 5 to 45 and 10 to 60 | |

## What it does

48 shops (seeds 42, 7, 11 and 23), 365 days, `REBUILT` on `b4f6f64` (**before `fits_its_sales` and `quiet_hours`, so the numbers are old**), each shop against its own control. Computed once. **The money is ever short in 19 of them.** In 26 of 48 the sales do not move by a cent.

| All 48 shops together | Without | With |
| --- | ---: | ---: |
| Days that wages were late | 954 | **437** |
| The longest time that wages were late, in days | 258 | **128** |
| Days that rent was late | 590 | **310** |
| Days that power, the bank and the like were late | 869 | **732** |
| Days that bills of the main brands were late | 100,945 | 109,604 |
| Days that bills of the others were late | 52,209 | **113,748** |
| Shops that close within the year | 7 | **3** |
| Earned at 26 weeks, points of sales, in the middle one of the 19 | | +0.2 (0.0 to +0.5) |

(In brackets: where the middle shop lands in 90 of 100 draws of shops.)

- **The order is what Ishnoor describes.** Wages and rent are late for half as many days, and the small suppliers wait for it.
- **The main brands are not paid sooner,** because they too wait for the wages. Nine in ten of their late days are in five shops that are in deep trouble.
- **Three shops of four that no longer close are not saved.** We looked at the four at the end of the year. One is well. Three have less than $800 in the bank, bills over 90 days late and sales that fall. **No supplier in our world ever makes a shop close.** Only the landlord and the staff do that. So `pays_first` puts some closings off, and a year is too short to see them.

## Before it is connected

- **The checks lane should look at the closings first.** 7 of 48 in a year became 3, by a rule about bills.
- **A supplier who has waited for 90 days or longer and ends it** is the piece that is missing. It is a new rule, so we only propose it.
- **`delivery_plans` in the hidden layer says when a box would have come.** A box that a brand keeps comes later than that.

## What it does not do

- **A brand never cancels what it keeps,** however long. It lands on the morning after the bill is paid.
- **Nobody pays a part of a bill,** and nobody pays interest for being late.
- **What falls due each month besides rent and wages is spread over the month** when the owner looks ahead.
- **Owners do not buy less because they are short.** That is the rule for what they may spend, and it is as before.

## Tests

`tests/world/test_pays_first.py` has 39 and the patch brings 8 more on whole shops. We planted 31 mistakes in the rule and 12 in the wiring, and the tests found all of them. With the setting off both reference fingerprints are as they were.
