# Who serves you matters

With [`busy_floor`](BUSY-FLOOR.md) everybody on the floor is as good as everybody else. Here they are not, and somebody new is not yet what they will be.
The code is `world/able_staff.py`, the setting is `able_staff`.

**Where a number comes from is in the last column.** An id such as R2-034 is a claim in `docs/realism-rebuild/evidence/`. None is about shops like these.
Everything without an id is our assumption, and no range comes from a dataset. **It is off by default.**

## How it works

1. **Each person has an ability.** 1 is the usual seller. It never changes, and it is hidden: a shop sees what somebody sold and not why.
2. **Somebody new has a part of it,** and learns the rest: half of what is missing after some weeks, half of that after as many again.
3. **It decides two things for each shopper they help.** Whether the shopper buys at all, and whether they hear of something else when their size is
   missing or of a second thing.
4. **The throw is the shopper's.** Whom a poor seller wins, a better one wins too. So a better seller only ever adds.
5. **Everybody is held against the shop's own usual team.** What a shop sells was drawn, and that is what it sells with the people it has. So a shop with a
   weak team does not sell less for it. Its sales move when the team changes: somebody good leaves, or somebody new is still learning.
6. **The owner has an ability like everybody else** and is never new. Whoever stands in for a day is at 0.6 of the shop's team.

**Where the extra shoppers come from.** Today's number of buyers is what the usual team wins. A better seller has to be able to win more, so with this
setting a quarter more people could be won (`COULD_BE_WON`, 1.25), and the usual team wins one of each 1.25. As many more could be told of another size,
another style or a second thing. A shop whose team stays as it usually is sells what it sold before, as long as the floor is not full: people who are not won
over take somebody's time too.

## What a shop draws

| What | Range | Drawn | Where it comes from |
| --- | --- | --- | --- |
| How far its people are apart | 0.15 to 0.3 | Evenly, as a spread on a log scale | Outside evidence: 36% of the mean among 3,776 sellers of US department stores, a part of it season and department (R2-034) |
| The first day | 40 to 80% of their ability | Evenly | Suggested by the evidence lane (R2-036, R7-089, R7-095) |
| Half of the rest is learned after | 20 to 90 days | Evenly | One owner: of use after 2 to 3 weeks, and still growing for months (R2-036). Trainers say 3 to 12 months to their best (R7-095) |
| Somebody who stands in | 60% of the shop's team | Fixed | |

## What it does not do

- **The best do not get the best hours,** and no owner sees who is good. A good owner would.
- **Nobody has regulars of their own** who leave with them.
- **Ability has no price.** A good seller costs what the others cost.
