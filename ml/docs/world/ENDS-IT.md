# The supplier who ends it

A supplier who is not paid stops sending goods and then waits for ever. **Only the landlord and the staff can close a shop in our world.** With `pays_first` they are paid before the small suppliers, so some closings only come later. The checks lane asked for the piece that was missing.

**The setting is `supplier_ends_it`, off by default and not connected yet.** It needs `supplier_credit` and `fixed_costs`. The code is `world/ends_it.py`, the patch for the runtime is [trial/ends-it-runtime.diff](trial/ends-it-runtime.diff).

## How it works

1. **After some months a supplier has had enough.** Its oldest bill is 60 to 120 days late (an established brand) or 90 to 240 (any other).
2. **It never gives credit again.** While anything is late it sends nothing, and after that it wants cash.
3. **It does one of three things:** it lets the money go, sends a collector, or goes to court.
4. **An owner who is chased** by a collector or a court pays that one before the other suppliers, like a main brand.
5. **On the day of the court** the money leaves the bank before the rent and the wages. A shop that does not have it closes for good.

Nobody has told us what suppliers do in the end (question 38). **All of this is our assumption:**

| What | Range |
| --- | --- |
| Days late until it ends it (`AFTER_DAYS`) | 60 to 120, or 90 to 240 |
| Lets it go, collector, court (`DOES`) | Established: 20, 50, 30 of 100. Any other: 60, 30, 10 |
| The least that is worth a court (`WORTH_CENTS`) | 500 to 5,000 dollars, by ratio |
| From suing to the day of the court (`COURT_DAYS`) | 45 to 180 |

## What it does

48 shops (seeds 42, 7, 11 and 23), **two years**, `REBUILT` on `b55f44e`. Computed once.

| All 48 shops together | Neither | `pays_first` | `pays_first` and `supplier_ends_it` |
| --- | ---: | ---: | ---: |
| Close in the first year | 6 | 5 | 5 |
| Close in the second year | 13 | 10 | 10 |
| Closed by a court | | | 1 |
| Days that wages were late | 3,829 | 2,771 | 2,491 |
| Still open at the end with over 1,000 dollars that are more than 90 days late | 0 | 3 | 3 |

- **Shops where a supplier ends it: 18 of 48.** Of 52 endings 33 send a collector, 13 let it go and 6 sue.
- **It hardly changes a thing.** Sales differ in 5 of 48 shops, and one shop closes half a year sooner, by a court.
- **Why: the landlord is faster.** A shop that cannot pay its brands gets no goods, sells less and is soon behind with the rent as well. Of the 5 shops that were sued, 4 had closed before the day of the court.
- **So our worry was too large.** With `pays_first` no shop was open, and months behind, at the end of the first year here. At the end of the second year there are three.
- **`pays_first` itself still puts closings off.** 19 shops close in two years without it and 15 with it. The four that are left owe 1,900 to 11,000 dollars past its day and have under 100 in the bank on the last day.
- **Some shops that are sent a collector get over it.** One has over 300,000 dollars at the end of the second year. Its money was short in June, and the good months came after.

**What we would do:** leave it off in `REBUILT` until a founder has answered question 38. It adds a rule that nobody has confirmed, and it moves very little.

## What it does not do

- **Nobody settles for a part of the money,** and no collector takes a fee from the shop.
- **A collector never goes to court** after that.
- **The owner's own money is for the rent and the wages only,** as everywhere.
- **What a brand keeps for a shop is not cancelled,** however long it takes.
- **The shop does not look for another brand** in place of the one that is gone.

## Tests

`tests/world/test_ends_it.py` has 20, and the patch brings 11 on whole shops and the new hidden table `supplier_endings`. We planted mistakes in the rule and in the wiring, and the tests found them all. With the setting off both reference fingerprints are as they were.
