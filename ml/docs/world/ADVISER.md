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

Even `all-requests` does not know everything: a second wish that nobody spoke of is not in it.

**A run with `all-requests` is never exported.** Its orders are sized by what no shop can know and look like any other shop's, so a model could learn hidden wishes from them. `export.py` refuses the whole run, also when only one of its stores had that adviser. The manifest marks such a store with `diagnostic`. To compare what the advisers are worth, read the run itself with `truth.py` and the scorecard.

## What the owner does with a suggestion

They begin by following 25 to 75% of the suggestions, which is an estimate from other fields (EM-036 and EM-037 in `docs/rebuild/evidence/money.md`). That share is their trust. It goes up by 0.03 with advice that turned out well and down by 0.06 with advice that did not, and stays between 0.05 and 0.95. So trust holds only while more than two in three judgements are good. With `always_follows` they do everything, which no owner does.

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

Seeds 42 and 7, 4 shops each, 240 days from Jan 5, 2026, the audit's settings with the nine of the rebuild on. Computed once on Dec 31, 2026, before the adviser's pace was changed (below). `silly` orders one more pack of the five sellers with the most stock, every evening. `never` is against everything the owner wants to order. Neither is in the code. Trust is that of the first and the last evening. Money is the trading result with leftover stock valued at 26 weeks, against the same shop without an adviser, as a share of its takings.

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

### What it does not do

- **Advice they skipped is not judged.** An owner may well notice that a size ran out after they had been warned. Ours does not.
- **A sale at a markdown counts like any other.**
- **The adviser hardly ever says "do not buy".** It says so of a size with more than 150 days of stock that the owner still wants to order. In the runs of `sales` and `notes` above none was followed and then judged, so that half of the rule was seen at work with `never` only.
