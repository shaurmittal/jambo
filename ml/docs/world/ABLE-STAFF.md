# Who serves you matters

With [`busy_floor`](BUSY-FLOOR.md) everybody on the floor is as good as everybody else. Here they are not, and somebody new is not yet what they will be.
The code is `world/able_staff.py`, the setting is `able_staff`.

**Every number below is our assumption.** None was measured in a store, and none comes from a dataset. **It is off by default.**

## How it works

1. **Each person has an ability.** 1 is the usual seller. It never changes, and it is hidden: a shop sees what somebody sold and not why.
2. **Somebody new has a part of it,** and learns the rest: half of what is missing after some weeks, half of that after as many again.
3. **It decides two things for each shopper they help.** Whether the shopper buys at all, and whether they hear of something else when their size is
   missing or of a second thing.
4. **The throw is the shopper's.** Whom a poor seller wins, a better one wins too. So a better seller only ever adds.
5. **The owner is a usual seller who has learned everything.** Whoever stands in for a day is at 0.6 of one.

**Where the extra shoppers come from.** Today's number of buyers is what a usual seller wins. A better one has to be able to win more, so with this
setting a quarter more people could be won (`COULD_BE_WON`, 1.25), and a usual seller wins one of each 1.25. A shop whose people are all usual and
know the shop sells what it sold before.

## What a shop draws

| What | Range | Drawn | Why this range |
| --- | --- | --- | --- |
| How far its people are apart | 0.05 to 0.25 | Evenly, as a spread on a log scale | From a team of equals to one where the best wins half as many again as the weakest |
| The first day | 50 to 90% of their ability | Evenly | |
| Half of the rest is learned after | 10 to 60 days | Evenly | |
| Somebody who stands in | 60% of a usual seller | Fixed | |

## What it does not do

- **A shop with this on wins a little less than without,** because somebody is always new. The paper of the package has the number.
- **The best do not get the best hours,** and no owner sees who is good. A good owner would.
- **Nobody has regulars of their own** who leave with them.
- **Ability has no price.** A good seller costs what the others cost.
