# An adviser, and the owner who listens to it

Settings: `adviser`, which can be given in code only, and `always_follows`. Off unless asked for. The code is `world/adviser.py`, and `_take_advice` in `assembly_back_office.py` joins it to the owner's evening.

On an evening on which the owner has time for the stock, an adviser puts at most five suggestions before them: refill this size by so many, or do not buy what you were going to. The owner approves, changes, puts off or skips each one. It is a plain rule and no model, and it is not what Jambo will be. It is there to ask what better information is worth in the same shop with the same owner.

**No number here was measured in a shop.** Each is our assumption, unless it says otherwise.

## Who knows what

| | What it goes by |
| --- | --- |
| The owner | The records, and what they heard (`owner_hears`), taken for a part of a sale |
| `sales` | The records: what sold, what is there, what is on order. Nothing that anybody said |
| `notes` | The same, and the shop's request notes. Every such shop then keeps a notebook |
| `all-requests` | The same, and everybody who did not get their first choice. No shop could know that. It is a diagnosis and never a method |

**The adviser reads the till, and not the owner's head.** An owner who heard that somebody wanted a size reckons with a bit more than it sold. That bit is taken off again before any adviser reads the line. Until Dec 31, 2026 it was taken off only when there were notes to read, so the `sales` adviser was given sales that were partly hearsay (an audit found it). What it still sees of the owner is their own order of the evening, because it speaks to that.

**What the adviser knows and what the owner hears are two things.** With `all-requests` the run tells the adviser of every first choice that nobody got (`tell_the_adviser`), and nobody else: the owner hears what they would have heard, and the shop's notebook is the one it would have had. An owner who skips every suggestion orders the same with `sales` and with `all-requests`, and a test holds that. Until Dec 31, 2026 the diagnosis also gave the owner perfect ears, so it mixed a better adviser with a better-informed owner, and **what was measured with it before is about both.** It still needs `owner_hears`, so that every arm of a comparison has the same owner.

Even `all-requests` does not know everything: a second wish that nobody spoke of is not in it, and neither is a wish for a shoe that was on the wall in no size. So it is not the most that information could be worth.

**A run with `all-requests` is never exported.** Its orders are sized by what no shop can know and look like any other shop's, so a model could learn hidden wishes from them. `export.py` refuses the whole run, also when only one of its stores had that adviser. The manifest marks such a store with `diagnostic`. To compare what the advisers are worth, read the run itself with `truth.py` and the scorecard.

## How the adviser reckons a pace

The code is `paces` in `world/adviser.py`. A day with a size in stock shows all who wanted it, by the till. A day without shows only the share c of them that somebody wrote down, so it is worth c of a day:

    pace = (sold + notes) / (days in stock + c x days out of stock)

- **`sales` reads no notes,** so its c is 0 and its pace is what sold over the days in stock. `notes` and `all-requests` use the line as it is.
- **The shop does not know c, so it is reckoned** from the shop's own records alone. The paces of the till, times the days each size was gone, say how many came in vain. c is the notes over that number, for the whole shop together. It begins at a half (one note more, two people more), and is never under 0.02 or over 1. With `all-requests` c is 1, because that adviser is told of everybody.
- **Little evidence is not taken at its word.** Each size begins at the pace of its shoe, as if one sale had been seen at that pace already, and each shoe begins at the shop's. A pair sold on the one day a size was there does not make 28 a month.
- **Days in stock are the evenings with something on the record, and the days on which the last pair went.** Until this was put in, that pair was a sale on no day at all.
- **Days out of stock begin** no earlier than the run, the launch or the season. An empty shelf before that turned nobody away.

### What was wrong before

The pace was the higher of two: what sold over the days in stock, and what sold and was asked for over all 28 days. With one in ten written down the second is nearly always the lower, so the notes were thrown away just where they were thin. On seeds 42 and 7 they moved the pace in 3 to 27% of the cases in which there were notes on a size, by shop. A size that nobody asked for in all the weeks it was gone also never got a lower pace. An audit of the first version found it on Dec 31, 2026.

### What it does

Seeds 42 and 7, 4 shops each, 240 days from Jan 5, 2026, the audit's settings with the nine of the rebuild on and `always_follows`. Computed once on Dec 31, 2026. Each number is against the same shop without an adviser: first the trading result with leftover stock valued at 26 weeks, as a share of takings, and then the change in the share of wishes missed, in points. `one line` is `sales` with a pace that reads no stock record: what sold over all the days. It is not in the code.

| | Written down | `sales` | `notes` | `all-requests` | one line |
| --- | --- | --- | --- | --- | --- |
| Seed 42, shop 0 | 7% | −3.6%, −5.0 | −1.9%, −6.1 | −6.0%, −5.5 | −2.3%, −4.7 |
| shop 1 | 5% | −3.4%, +2.1 | −3.1%, +3.0 | −1.9%, +0.7 | −0.1%, +0.1 |
| shop 2 | 9% | +0.2%, −5.4 | +0.7%, −5.0 | +2.1%, −6.0 | +2.0%, −3.6 |
| shop 3 | 10% | +1.6%, −3.1 | +1.2%, −3.4 | +1.0%, −1.8 | +1.2%, −1.6 |
| Seed 7, shop 0 | 13% | +10.6%, −16.6 | +10.8%, −16.6 | +10.8%, −16.8 | +9.3%, −14.5 |
| shop 1 | 15% | +0.6%, −5.5 | +0.6%, −6.0 | +1.0%, −5.4 | +0.4%, −4.3 |
| shop 2 | 10% | 0.0%, 0.0 | −0.4%, −0.2 | +1.2%, −1.4 | +0.8%, −1.8 |
| shop 3 | 7% | −5.1%, −0.8 | −4.9%, −2.0 | −1.0%, −4.1 | −0.8%, −4.6 |

**The notes add little here, and it cannot be told from chance.** Against `sales` they are worth +0.2% of takings in the median shop, from −0.4% to +1.7%. It is as little where 3 to 7% is written down (+0.1%, from −0.4% to +2.7%), and little where 54 to 78% is (+0.2%, from −3.1% to +2.2%). Knowing everybody is worth +0.8% in the median shop, from −2.3% to +4.1%. In such a run one other order early on moves the whole year: counting the day on which the last pair went, a small thing, moved the result of `sales` by up to 1.1%. So **eight shops show how it works and not how much it is worth.**

Three reasons, the first two by how it is built and the third measured:

- c is reckoned from the till's own paces, so the notes hardly change how much the shop buys in all. They only say which of the sizes that were gone were missed most.
- Five suggestions an evening, whole packs, the wait and the money left decide more than the last tenth of a pace.
- The notes are nearer to the truth, but not by much. Set against what people really came for in the 28 days before, the size-by-size error is 0.69 of all wishes with the till and 0.67 with the notes. For sizes that were gone more than half the time it is 0.81 and 0.74.

**The one-line pace is still the better one for money.** It did better than `sales` in five shops of eight and worse in three, and by 1.2% of takings on average. The pace by days in stock misses fewer wishes in five of the eight, and buys too much for it. Against the truth of the 28 days before it is 31% too high in the median shop, where one line is 13% too low. For sizes that were gone more than half the time it is the other way round: 16% too high, and 67% too low. One reason was measured in six shops: 3 to 30% of what they sold went to somebody who had come for something else. The till counts them, and with the shelf full they would have bought their own size. No till can tell them apart. **It was left so.** To take the one-line pace because eight shops did better with it would be choosing the rule by its score.

Against the pace before this one, `sales` did no better in money: between −2.8% and +0.5% by shop. What was mended is what the notes are used for, not what the adviser earns.

## What the owner does with a suggestion

They begin by following 25 to 75% of the suggestions, which is an estimate from other fields (EM-036 and EM-037 in `docs/rebuild/evidence/money.md`). That share is their trust. It goes up by 0.03 with advice that turned out well and down by 0.06 with advice that did not, and stays between 0.05 and 0.95. So trust holds only while more than two in three judgements are good. With `always_follows` they do everything, which no owner does.

**A yes or a no to a size stands for four weeks.** A skipped size may come back after five days, and the owner then says the same again, unless their trust has moved past how hard they are to win for that size. Each size's four weeks begin on a day of their own. What the owner cut is not brought up again for four weeks either. Four weeks is our choice and no measurement.

Before Dec 31, 2026 the owner threw new dice every time a size came back, so a no was a delay of five days. Measured in three shops over 240 days (seed 42 shops 0 and 5, seed 7 shop 3, adviser `notes`, computed once): the owners said yes to 19 to 31% of refill suggestions on the first ask and to 38 to 56% in the end, and of the sizes they refused first and were asked about again they took 39 to 49% later. With the answer standing it is 17 to 22% on the first ask, 33 to 35% in the end, and 21 to 26% taken later. What is left is by design: a suggestion they put off, and a size that still needs stock when its four weeks are over. Of 72 suggestions the owners cut, the rest came back within ten days for 48 and more was taken for 39. Now none comes back in that time.

## What the owner looks back on

The code is `world/looks_back.py`. The owner uses the stock record, the till, the boxes that were booked in, their own orders, and what they were told. Two kinds of advice leave something to look back on.

**They ordered more on the adviser's word.** Did those units sell?

- **The clock starts on the morning the units came in,** and runs for 35 days. An empty size cannot sell before its box is there. A receipt names its order, so the owner always knows the day and there is no need to guess it. When a second box brings more of the units, the clock starts again.
- **Only sales that those units made possible count.** A sale is served by what lies in the shop, the oldest order first: what was there on the evening of the advice, what was ordered before it, and then this order. Within the order the part the owner wanted anyway goes first, then the adviser's, and last what was put on top because the brand sends no less. Three sold beside forty that were there already say nothing for six more. An older order that is not there yet serves nobody.
- **No sale counts for two orders,** because it takes a unit off one of them.
- **Half of the units that came is enough,** and one is the least. Units that never came are left out, and an order that was called off teaches nothing.

**They ordered less on its word, or nothing.** Was it missed? The 35 days start on the day the units would have come.

- **The size never ran out:** the advice was good.
- **It ran out and was missed:** the advice was bad. The owner reckons how many they missed: those they were told of on evenings when it was gone, or what the size sold on a day it was there times the evenings it was gone, whichever is more. Half of what they left out is enough.
- **It ran out, and less than that was missed:** they cannot tell, and learn nothing. The same when they gave the shoe up themselves.
- They ask it once at a time for a size. Otherwise one full shelf would earn the adviser trust every evening.

### What was wrong before

A sale of the size within 35 days of the evening of the order was a success, whether the units had come or forty were there already. So a refill of an empty size failed while its box was on the road, and an adviser that added to what was overstocked always did well. "Do not buy" was never judged at all. An audit measured both on Dec 31, 2026. The stories in `tests/world/test_looks_back.py` are those cases, and told to the old rule the seven about orders all come out wrong.

### What it does

Seeds 42 and 7, 4 shops each, 240 days from Jan 5, 2026, the audit's settings with the nine of the rebuild on. Computed once on Dec 31, 2026, before the adviser's pace was changed. **These numbers are also from before a yes or a no stood for four weeks** (see above). They have not been run again, so whether an honest adviser keeps its trust now is not known. `silly` orders one more pack of the five sellers with the most stock, every evening. `never` is against everything the owner wants to order. Neither is in the code. Trust is that of the first and the last evening. Money is the trading result with leftover stock valued at 26 weeks, against the same shop without an adviser, as a share of its takings.

| | Trust, old rule | Trust, new rule | Orders judged good | Result, old rule | Result, new rule |
| --- | --- | --- | --- | --- | --- |
| **`sales`**, seed 42, shop 0 | 0.34 to 0.05 | 0.34 to 0.08 | 20 of 37 | +0.3% | +1.2% |
| shop 1 | 0.51 to 0.05 | 0.51 to 0.05 | 14 of 48 | −5.0% | −4.3% |
| shop 2 | 0.66 to 0.20 | 0.66 to 0.11 | 70 of 123 | +1.8% | +1.9% |
| shop 3 | 0.64 to 0.20 | 0.64 to 0.17 | 23 of 52 | +0.8% | +0.7% |
| seed 7, shop 0 | 0.51 to 0.11 | 0.51 to 0.63 | 42 of 61 | +0.8% | +0.6% |
| shop 1 | 0.33 to 0.08 | 0.33 to 0.26 | 56 of 93 | −0.2% | 0.0% |
| shop 3 | 0.44 to 0.29 | 0.44 to 0.17 | 27 of 53 | −1.7% | −3.1% |
| **`silly`**, seed 42, shop 0 | 0.34 to 0.95 | 0.34 to 0.05 | 6 of 34 | −7.1% | −0.4% |
| shop 1 | 0.51 to 0.84 | 0.51 to 0.05 | 0 of 11 | +0.4% | +0.4% |
| shop 2 | 0.66 to 0.65 | 0.66 to 0.05 | 2 of 70 | −5.8% | −0.5% |
| shop 3 | 0.64 to 0.95 | 0.64 to 0.05 | 0 of 51 | −11.7% | −2.7% |
| seed 7, shop 0 | 0.51 to 0.95 | 0.51 to 0.08 | 5 of 50 | −3.1% | +0.2% |
| shop 1 | 0.33 to 0.11 | 0.33 to 0.05 | 1 of 44 | −1.2% | −0.5% |
| shop 3 | 0.44 to 0.95 | 0.44 to 0.08 | 2 of 31 | −2.5% | +0.8% |

Shop 2 of seed 7 is left out: it never had money for any of the advice, so nothing was ordered on it and trust never moved.

- **The silly adviser is found out** in all seven shops, within 90 days in five and within 210 in the slowest, and costs a shop 2.7% at most where it cost 11.7%.
- **The real one is not trusted either, in most shops.** About half of its orders turn out well (252 of 467), and trust needs two in three. Nothing was changed to make that better. It is what the rule makes of an adviser that is right about half the time by this measure, with sizes that sell a pair a month and packs of two to eight.
- **`never` is judged by the other half of the rule:** 120 good, 89 bad, and 251 times the owner could not tell. It ended with less trust than it began in 7 shops of 8. In one of them (seed 42, shop 3) it kept 0.57 of its 0.64 while the shop sold 1.8% fewer units, because by the records 14 of the 22 things it could judge were not missed.

**With the pace of today** the picture is the same (the same shops, computed once on Dec 31, 2026). `sales` had 190 of 416 orders judged good and `notes` 238 of 462. Both ended under 0.40 in every shop where anything was ordered on advice. `silly` ended at 0.05 in all seven of those, and cost 4.8% of takings at most.

### What it does not do

- **Advice they skipped is not judged.** An owner may well notice that a size ran out after they had been warned. Ours does not.
- **A sale at a markdown counts like any other.**
- **The adviser hardly ever says "do not buy".** It says so of a size with more than 150 days of stock that the owner still wants to order. In the runs of `sales` and `notes` above none was followed and then judged, so that half of the rule was seen at work with `never` only.
