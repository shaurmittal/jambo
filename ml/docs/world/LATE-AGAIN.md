# A large brand that is paid late, and then late again

`world/late_again.py`, off. Connected by `trial/late-again-runtime.diff`, which goes on top of `trial/opening-bills-runtime.diff`. Ishnoor's answer of 2 January 2027 to question 43. Large brands
only. Small ones are as before (`pays_first`).

## Why

`PAYING-LATE.md` found that it cost a shop nothing to pay its largest brand a month late, not even six times. Ishnoor
says what really happens, and that the second time is another matter than the first.

## What it does

| | The first time | The second time, within one to two years |
| --- | --- | --- |
| Until 20 to 40 days late | Nothing but reminders | The same |
| After that | Boxes that are ready stay there. New orders are cash on delivery | The same |
| The bill is paid | **All is as before** | **Cash on delivery for 90 to 210 more days without a late bill** |
| Shoes that every shop wants | As before | 4 to 8 of 10 orders for them go to other shops in that time |
| A season's order that is ready | Waits for the money | **Cancelled** once it has waited 20 to 60 days |
| 15 to 60 days later still not paid | No orders at all | The same |

Half of the large brands also add 1 to 1.5 of 100 on the first of every month, for bills that are a month late or more.

## What is Ishnoor's and what is mine

- **His:** about 30 days, nothing lost the first time, off terms the second time, 3 to 6 months and more to get them
  back, last in line for scarce shoes, season's orders held or cancelled, and a fee of 1 to 1.5 of 100 a month that
  *may* be charged. The ranges lie around his numbers.
- **Mine, OUR ASSUMPTION:** that half of the brands charge, that they remember a slip for 365 to 730 days, that 15 of
  100 styles are scarce, how many of those go to others, and when a season's order is cancelled.
- **Today's large brand is stricter at first and kinder later.** It holds boxes after 3 to 20 days, and gives the days
  to pay back after 30 to 180 days whether it was the first time or the sixth. Both change.

## What it costs a shop

24 older shops of seeds 7, 11, 23 and 42 that have a large brand, 480 days, each against itself (`7e45c777` with the patch, computed once, 2 January 2027). Their largest large brand is not paid for 45 days on end, once, twice or four times, 70 days apart. The bills are kept back on purpose, whatever is in the bank. In brackets 90 of 100.

| | Once | Twice | Four times |
| --- | ---: | ---: | ---: |
| Cash on delivery at that brand, of 100 days | 3 | 16 | 40 |
| Answers "none left", all shops together | 6 | 207 | 329 |
| Pairs of that brand sold, middle shop | 0.0% | -0.1% (-0.5 to 0) | -1.2% (-2.3 to 0) |
| All sales, middle shop | 0.0% | 0.0% (-0.1 to 0) | -0.1% (-0.4 to 0) |
| Goods and money at the end, of a year's sales | 0.0 | 0.0 (-0.2 to 0) | -0.1 (-0.3 to 0) |
| Shops that closed, 4 without | 4 | 4 | 4 |

**The brand now does what Ishnoor says, and a shop that has money hardly feels it.** It pays at the door and sells the same. Before this rule being late cost nothing either, so the lesson "pay late, it is free" would still be there for a shop with money. What the trial does not show is a shop that is short, for which days to pay are what keeps it open. 20 of the 24 stayed open all along, so most of these had money.

## What is hidden

The rule, and how often the brand has counted. What a shop sees: the boxes, the fee as a bill, the answer "none left",
and that it has to pay on delivery.

## What is not done

- An owner does not know this rule, and does not pay earlier because of it. Who was hurt once probably would.
- A lower limit instead of cash on delivery, and a part to pay when ordering. Ishnoor names both.

Tests: `tests/world/test_late_again.py`. Seventeen mistakes were planted. One was missed, and a check was added for it.
