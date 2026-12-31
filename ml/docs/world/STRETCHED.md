# Mistakes that come when it is busy

Without this every kind of mistake has one chance for each shop, on the busiest Saturday as on the quietest morning. The code is `world/stretched.py`, the
setting is `stretched_mistakes`, and it needs [`busy_floor`](BUSY-FLOOR.md).

**Every number below is our assumption.** Studies say that errors grow with handling, with a full floor and with new staff (R1-005, R1-093 and R1-105 in
`docs/realism-rebuild/evidence/`). None says by how much for wrong entries. The two ranges are those the evidence lane suggests. None comes from a dataset.
**It is off by default.**

## How it works

1. **How stretched the floor is** is the minutes of help that everybody who came wants, over the minutes of everybody who is there. 0 is an empty floor,
   1 is as much to do as there are hands.
2. **A mistake is likelier the higher that is,** in a straight line up to twice as much to do as there are hands.
3. **It is likelier with somebody new,** by how much of the shop they have still to learn.
4. **The year stays what it was.** Both are divided by what they come to in a usual year of that shop, so a usual year has as many mistakes as before.
   There are more only when the shop has fewer people than usual, or people who are new.

**By the hour:** a wrong size rung up, and a shoe put back in the wrong box. **By the day:** a box typed in wrong, and sales that are keyed in late. Those
are done over the day and not at the moment a shopper stands there.

## What a shop draws

| What | Range | Drawn | Why this range |
| --- | --- | --- | --- |
| As much to do as there are hands, against an empty floor | 1.5 to 3 times as likely | By ratio | Suggested by R1, section 2.2 |
| Somebody's first day, against later | 1.2 to 2 times | By ratio | Suggested by R1-105, for the first 60 days |
| It gets no worse than at | Twice as much to do as there are hands | Fixed | |
| The most, whatever comes together | 6 times the shop's own chance | Fixed | |

## What it does not do

- **Thieves do not wait for a full shop.** Shrinkage stays as steady as it was.
- **A good seller makes as many mistakes as a poor one.** Only being new counts.
- **People who are new add a few mistakes to the year,** because the usual year is worked out for a team that knows the shop.
