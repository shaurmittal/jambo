# The people of a shop

Without this a shop's staff are one number: the wage bill. Nobody is new, good, ill or gone, and nobody can say who was there at noon. This paper gives
each shop a small team with a schedule. The code is `world/people.py`, the setting is `staff_roster`, and it needs `fixed_costs`.

**Where a number comes from is in the last column.** An id such as R7-080 is a claim in `docs/realism-rebuild/evidence/`. Almost none of them is about small
shoe or clothes shops, so an id means "somebody found something like this", not "this is measured". Everything without an id is our assumption, and no range
comes from a dataset. **It is off by default.** Alone it changes
nothing but two tables: who worked when (`shifts`, the shop's own schedule) and who they are (`employees`, hidden). What people do to sales is in
[BUSY-FLOOR](BUSY-FLOOR.md), [ABLE-STAFF](ABLE-STAFF.md), [STRETCHED](STRETCHED.md) and [BOXES-WAIT](BOXES-WAIT.md).

## How it works

1. **The wages buy the hours.** The wage bill of `fixed_costs` stays as it is. Divided by what an hour costs, it says how many hours are worked in a
   week. Nothing sets the hours beside the wages, so a shop that pays little has few people.
2. **A shop that pays no wages is run by its family.** They work without a wage, do not leave, and are not sent home to save money.
3. **The owner plans the week by the year before the first day.** One who plans well has more people when more shoppers usually come. One who does not
   has as many on a Tuesday as on a Saturday. No plan knows what is to come. A shop that has just opened plans half as well.
4. **The owner works the floor too,** for a part of each open day, and fills every hour that nobody else has. So the door is never open with nobody
   behind it. When the owner is away, somebody stands in for the empty hours.
5. **Some do not come.** Then a colleague who is free takes the shift, or nobody does.
6. **People leave,** and the place is empty until somebody new begins.
7. **Fewer paid hours (`cuts_hours`) only take shifts away,** the least needed first.

## What a shop draws

| What | Range | Drawn | Where it comes from |
| --- | --- | --- | --- |
| Cost of an hour | $15 to $28 | Evenly | A stand-in: $15.85 to $17.77 an hour in independent shops of one US city (R4-065), C$15.50 to C$29 in Canada (R4-080), and what is paid on top |
| Usual shift | 4 to 8 hours | Evenly | Half a day to a whole one. Nobody comes in for less than 3 |
| Hours a week for each person | 16 to 38 | Evenly | Students to full time. It says how many people share the hours |
| How well the owner plans | 0 to 1 | Evenly | 0 is the same number at every hour, 1 follows the shoppers of a usual week |
| Owner on the floor | 40 to 95% of the open hours | Evenly | A stand-in: the owner of a single shop is almost always on the floor (R7-054), and works 38 to 65 hours a week (R7-050, R7-051) |
| Owner's days off | 0 to 2 a week | Evenly | As far as somebody else is there |
| Shifts that somebody misses | 1.5 to 8% | Evenly | Outside evidence: 3.4% of full-time shop staff are away in a week (R7-081), 8% of shifts are missed in small firms (R7-082) |
| Of those, taken by a colleague | 30 to 95% | Evenly | |
| How often a place becomes free | 0.1 to 0.8 times a year | By ratio | Outside evidence, made lower for small shops: 46% a year in all US retail (R7-080), 24% by hours in a UK chain (R7-085), and some shops lose nobody (R7-091) |
| Until somebody new begins | 14 to 56 days, and half to one and a half of it each time | By ratio | A range the evidence lane suggests, 2 to 8 weeks (R2-050) |
| Family in a shop without wages | 1 to 4 people, at most 40 hours each | Evenly | |
| Owner away: a trade show | 0 to 2 times a year, 2 to 4 days | Evenly | All three together come to 0 to about 30 days, 12 on average. Owners report 0 to 25, with 10 or 12 in the middle (R7-051) |
| Owner away: a holiday | 0 to 2 times, 3 to 10 days | Evenly | |
| Owner away: ill | 0 to 2 times, 1 to 5 days | Evenly | |

## What it does not do

- **Pay does not decide who leaves,** and a good seller is not paid more. In life both are so.
- **People leave at the same rate in every month.** A shop that hires for the holidays is not here.
- **Missed shifts are still paid,** because the wage bill does not move with them.
- **The stand-in is not paid** in the books. It is a few hours a week at most, in shops with one or two people.
- **The owner's plan never learns.** It is by the year before the first day, for the whole run.
