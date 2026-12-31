# WP-05: staff and attention

Built by the wiring lane. The code is on `shaurya/port-staff`, on top of the joined `ishnoor/realism-rebuild` (`e273d4f`). Every number below is
from that version and from `ml/scripts/realism_rebuild/staff_runs.py --joint` and `staff_report.py`, unless it says otherwise. The runs were made in
a scratch folder and deleted.

**In one paragraph.** Staff used to be only a wage bill, and the owner never ran out of time. Now there are people who can be busy, good, new, ill
or gone, boxes that wait for somebody to unpack them, and an owner with only so many minutes in an evening. Most of what the brief asked for happens.
**The package is not finished by the brief's own measure: a rule that always cuts the hours wins in nearly every shop that pays wages (28 of 29), and
sending everybody home wins in 23 of 29.** Sales also react to hours more weakly than the studies say. Both are described below, and nothing was
changed to hide them.

## What was built

Six settings, all off by default. With all of them off both reference fingerprints are what they were (`eb5db267`, `5ac9bc26`).

| Setting | What it does | Its paper in `docs/world/` |
| --- | --- | --- |
| `staff_roster` | People with shifts, days off, sick days, and places that are empty for weeks. The owner stands on the floor too, and is away now and then | `PEOPLE.md` |
| `busy_floor` | Each person helps one shopper at a time. Who finds nobody free waits, then leaves without a word | `BUSY-FLOOR.md` |
| `able_staff` | Some sell better than others, and somebody new learns | `ABLE-STAFF.md` |
| `stretched_mistakes` | The shop's own yearly number of mistakes, but more of them when the floor is full or somebody is new | `STRETCHED.md` |
| `boxes_wait` | A box is on the shelf when somebody had time to unpack it | `BOXES-WAIT.md` |
| `owner_evenings` | The owner's jobs cost minutes, and what does not fit waits | `OWNER-EVENINGS.md` |

`shifts` is a new observed table (the shop's own roster). It is not exported and no model reads it until the founders say so. How able each person is,
who left because nobody was free, how long a box waited and what the owner did not get to are hidden, with a data card row and a leak test each.

## How it was measured

32 shops (seeds 42, 7, 11 and 23, eight each), 364 days, all other world rules on, the joined branch's settings with them. Each comparison is one shop
in two runs with one thing changed, as a share of that shop's own number. Each was computed once.

**With money and without** is our own line: a shop is without money when it closed, or when its owner put orders off for want of money on more than
one evening in ten. That is 13 of the 32. In them fewer wages can mean **more** sales, because the money buys stock. Read them apart.

**"Earned"** is the joined branch's scorecard, with what is left unsold valued at what 26 weeks would sell. It is in points of the shop's sales.
"Margin after wages" is simpler: what is left of the sales after the goods and the wages.

**A shop's number moves by a few percent for no good reason.** One sale more or less changes what the owner buys, and that changes the next months.
Shop 23/7 sells more than twice as much with fewer hours and also with more. So read the middle shop and the count of shops, not one shop.

## What the brief asked for

| Test | What happened | Passed? |
| --- | --- | --- |
| `cuts_hours` on against off | In 19 of 32 shops the number of units did not change. In the other 13 it moved by -11.1% to +15.5%. Margin after wages was better in 12 shops and worse in none | Partly. Where busy hours were cut most (23/3) 11.1% of the units were lost, but that shop still kept more money |
| One more person, 4 hours a week | On the busiest day +0.8% units in the middle shop with money, on the quietest morning +0.1%. The wages come back in 9 shops and in 2 | Yes in direction, and small |
| The best seller is gone for six weeks | All shops together: -3.3% units in those weeks, -5.6% in the next six with somebody new, -4.4% in the rest of the year | Yes. It does not come back wholly, because the one who comes is seldom as good as the best |
| Bills paid on the due day | 83% in the middle shop (4% to 100%), 99% without the package | Yes |
| Longest gap without an owner action | 3 days in the middle shop (1 to 11), 1 without the package (0 to 5) | Yes |
| Mistakes on stretched days | See below | Yes |
| From a box arriving to the shelf | 0.22 days on average in December, 0.12 in February. 13% of December's boxes wait for more than a day, 4% of February's | Yes for the shelf, though smaller than before the branches were joined. Not for the first sale: 3.7 days in December and 4.8 in February, because more people come in December |
| Each setting off | Both fingerprints unchanged | Yes |

**Units in all.** With the package the middle shop sells 9.9% fewer units than without, and all shops together 13.7% fewer. Without it nearly everybody
is served, so nobody may read this as a loss that real shops have.

**Nobody was free** for 5.2% of those who wanted something in the middle shop. Studies of chains put what thin peak hours cost at 2 to 10% of sales
(R7-086, R2-015). Two shops are above 20% (11/6 at 24%), which is more than any source.

### Mistakes, each shop against itself

1.00 is the shop's own usual rate. Each third has as much work in it as the others.

| Mistake | Setting | Emptiest third | Middle | Fullest third | In the year |
| --- | --- | --- | --- | --- | ---: |
| Wrong size at the till | off | 1.05 | 0.99 | 0.96 | 1,469 |
| | on | 0.80 | 0.94 | 1.25 | 1,385 |
| Put back in the wrong box | off | 1.03 | 0.98 | 0.99 | 6,225 |
| | on | 0.81 | 0.93 | 1.25 | 5,845 |
| Box typed in wrong | off | 1.05 | 0.93 | 1.01 | 1,948 |
| | on | 0.91 | 0.93 | 1.15 | 1,897 |

The totals of the year are 3 to 6% lower with the setting than without. The brief asked for "near today's", and we did not look for the reason.

Days on which sales were keyed in late are too few to say anything of (53 in all).

Our first table put all shops' hours together and said that full floors make **fewer** mistakes. Shops with full floors are other shops. Whoever reads
the exports will meet the same trap.

## The rule that nearly always wins

The 29 shops that pay wages, each against its usual hours. The three others are family shops with nobody to send home. "The other two" is
`floor_staff` with `owner_time`, the joined branch's own rules for a part of the same.

| Rule | Set | Sales, middle shop | Earned, middle shop | Shops that earn more / less |
| --- | --- | ---: | ---: | ---: |
| Always the least hours the owner would cut to | these six | -0.9% | +7.1 | 28 / 1 |
| | the other two | -1.5% | +6.1 | 28 / 1 |
| Half the hours | these six | -2.2% | +10.7 | 28 / 1 |
| | the other two | -1.5% | +10.8 | 28 / 1 |
| Everybody home | these six | -17.5% | +16.7 | 23 / 6 |
| | the other two | -1.3% | +23.0 | 26 / 3 |

- **Everybody home is where the two sets differ,** in the 14 shops with six or more on the team. With these six rules all 14 sell less, the middle one
  43.7%, and 8 earn more and 6 less. With the other two 9 sell less, the middle one 11.5%, and 11 earn more and 3 less.
- **In the 15 shops with five or fewer it wins 15 of 15 with either set.**
- **With the owner's extra hours at the staff's pay** (only these six write those hours down) everybody home is better in 21 and worse in 8.
- **A third more hours** leaves less after wages in 30 of 32 shops.

### Sales react to hours too weakly

An elasticity of 0.15 means that 10% fewer hours cost 1.5% of the sales. Outside, 0.15 to 0.65 was found near usual staffing (R2-013, R2-014), and
0.155 for the average hour in 347 shops of one chain (R7-084). Here, for units in the middle shop **with money**:

| Change | Hours on the floor, middle shop | Elasticity |
| --- | ---: | ---: |
| Half the staff's hours | -40% | 0.14 |
| The least hours | -18% | 0.06 |
| A third more hours | +21% | 0.03 |

**That is below or at the edge of what the studies found.** Before the branches were joined the least hours gave 0.23 in the middle shop with money, and we wrote on
issue #1 that the effect was inside the range. **On the joined version that is no longer so.** The rules for staff are the same in both. The shops are
not: the joined settings draw other sizes, ranges and wages. We have not found out which of them does it.

### Why fewer hours win

1. **The floor is mostly idle.** In the middle shop with money 1.3 people who want something come for each hour that somebody works. One of them takes
   some minutes. The chain of R2-013 had 13 visitors for each such hour; half of our shops have fewer than 4.
2. **The wage bill is large.** It is 26% of sales in the middle shop. US shoe stores of this size pay 16 to 19% before taxes on wages (R4-003). This is not
   all of it: of the 8 shops at 19% or less, half the hours earn more in all 8.
3. **Only the margin on a lost sale is lost.** A dollar of wages saved by halving the hours costs 27 cents of sales in the middle shop. It would have
   to cost about two dollars before the cut is a mistake.

**It may be partly true of real shops.** What no source here measures is what stops owners from cutting:

1. Work that is not selling: cleaning, the window, the till, the stock room. Here nothing waits but boxes. R2-047 says that the good of more hours comes
   through tidier stock.
2. A shop that needs two people for safety or for lunch, and an owner who has a life. Here the owner covers every hour that nobody is paid for.
3. People whose hours are cut leave sooner. Here nobody does.
4. A name for good service that takes years to build. Here a shopper whom nobody helped can stay away for weeks (`lost_shoppers`), and visits hardly
   moved in a year.

**None of these was added to make the rule lose.** Each would be a number chosen for a result. Until shop owners say what holds them back, **no advice on
staff hours should be judged with this simulator**, and a policy that cuts hours must not be read as good.

## These six beside `floor_staff` and `owner_time`

One of each pair has to go. The checks lane decides, and until then both are here and a run that asks for both is refused.

| | These six | The other two |
| --- | --- | --- |
| Everybody home costs sales, 6 or more on the team | -43.7% | -11.5% |
| Family shops, with nobody to send home | Nothing changes | The floor is cut all the same: 11/3 loses 38% of its units and saves nothing |
| Hours of the staff and the owner are written down | Yes, in `shifts` | No |
| Who is good, new or gone changes what is sold | Yes | Only how many can be helped |
| Units against no staff rule, middle shop | -9.9% | -3.2% |
| Nobody free, middle shop | 5.2% | 5.1% |
| Bills paid on the due day, middle shop | 83% | 99% |
| Longest gap without an owner action, middle shop | 3 days | 2 days |
| Settings to keep right | 6 | 2 |

We would keep these six, for the first four rows. We built them, so somebody else should weigh it. `owner_evenings` was only ever run with
`busy_floor`, and `owner_time` with `floor_staff`, so **this trial does not say which of those two is better alone.**

## The numbers

Every range, with why, is in the six papers. In short, by class:

| Class | Numbers |
| --- | --- |
| Outside evidence, from other kinds of shops | Missed shifts 1.5 to 8% (R7-081, R7-082). A place becomes free 0.1 to 0.8 times a year (R7-080, R7-085, R7-091). 14 to 56 days until somebody new begins (R2-050). How far sellers are apart, 0.15 to 0.3 (R2-034). A first day at 40 to 80% (R2-036, R7-089, R7-095). Half of the rest learned in 20 to 90 days (R2-036, R7-095). Mistakes 1.5 to 3 times as likely on a full floor (R1, section 2.2), 1.2 to 2 times by somebody new (R1-105) |
| A stand-in | An hour costs $15 to $28 (R4-065, R4-080). The owner is on the floor 40 to 95% of the open hours (R7-050, R7-051, R7-054). The owner is away 0 to about 30 days a year (R7-051) |
| Our assumption, held against evidence | 7 to 18 minutes with a shopper for shoes (R2-031). Patience of 10 to 60 minutes on average (R2-070) |
| Our assumption | All else: minutes for clothes, who helps themselves, the most of a week that goes to shoppers (25 to 70%), help that gets shorter when many wait, shift lengths, how well an owner plans, who covers for whom, all of `boxes_wait` and all of `owner_evenings`. R1 looked for the time from the door to the shelf and found nothing usable |
| Founder or owner answer | None yet |

No range was changed after the runs above were seen. Before them two faults were corrected that showed as too large a loss: a weak team was counted as weak
twice, and shops with little staff had as many people to help as shops with much.

## What was checked

- The whole suite at `da41d21`: 6,065 passed, 6 skipped, 2 failed. One was our test's list of tables that may be empty (mended, that file passes). The
  other was the machine running out of memory, and that file passes alone. The whole suite was not run again after that change to a test.
- `reconcile`, which checks that stock and money add up, finds nothing wrong in 16 shops (seeds 7 and 11) over 364 days with all six and the joined
  settings on.
- Planted mistakes, before the branches were joined: 42 of 44 were caught. Not repeated since.

## What we did not get to

- The rule that nearly always wins, and the weak reaction to hours.
- Two people never help one shopper together, and nobody takes two shoppers at once.
- Nobody helps the owner with the evening's work, so large shops whose owner has short evenings pile it up.
- Owners do not put off what is unpleasant for longer (R7-056).
- With `stock_costs` on, taking in stock costs money there and minutes here. Nobody has checked that the two fit each other.
- `realism/gate.py`: its "missed" does not count who left because nobody was free. `audit/paired.py` counts `walked_out` and not `not_served`. Both belong
  to other lanes.
- Newness adds a few mistakes a year on top of a shop's usual number.
- `One more person` was measured with 4 hours in one place of the week. The evidence's "+5 to +25% in a true peak hour" (R2-081) is about that hour, and we
  did not cut our table down to it.

## For the founders

1. What keeps an owner from cutting hours? The answers of three or four owners would tell which of the four reasons above to build.
2. May a model read the roster (`shifts`)?
