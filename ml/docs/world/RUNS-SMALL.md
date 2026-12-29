# Shoes that run small or large

Without this a 9 is a 9 in every shoe. All styles of a shop sell the same sizes, and what does not fit comes back by chance, no more of one shoe than of another. [`exchanges`](EXCHANGES.md) says it already: "No shoe runs small or large. That is what an owner would most like to hear."

**The setting is `runs_small`, off by default and not wired yet.** The code is `world/runs_small.py`. It works best with `exchanges`, which gives the other size.

## How it works

- **Some styles run small and fewer run large,** for all their colours and for good.
- **Of the people who want such a style many need the size beside their own.** The others are fine in their own.
- **Most of them find out in the shop** and ask for the size that fits. So the style sells larger or smaller sizes than all others.
- **The rest pay for their own size,** and most of those are back within two weeks for the other.
- **Which shoe somebody wants never changes,** nor how many come.
- **Where the shop has no such size of the shoe,** they take their own and make do.

| What | Range | Why this range |
| --- | --- | --- |
| Styles that run small or large (`OFF_SIZE`) | Shoes 25 of 100, clothes 35 | Ishnoor for shoes, our assumption for clothes |
| Of those, small (`SMALL`) | 70 of 100 | Our assumption. Small is what people complain of |
| Of who wants such a style, who needs the other size (`NEED_THE_OTHER`) | 30 to 90 of 100, by style | Our assumption. Half a size off hits some feet and not others |
| Of those, who finds out before they pay (`FIND_OUT`) | 50 to 95 of 100, by shop | Our assumption. In a shop you try it on, and good staff say so |
| Of the others, who comes back (`COME_BACK`) | 50 to 100 of 100, by shop | Our assumption. The rest keep what does not fit |
| Within how many days (`WITHIN_DAYS`) | 1 to 14 | Our assumption |

**Ishnoor on 30 December: 2 to 3 of 10 styles run small or large.** That is what `OFF_SIZE` has for shoes. No founder has seen the other numbers.

## What it does

32 stores (seeds 42, 7, 11 and 23, 480 days), everything on, at `30cddd8`, computed once. Of 5,185 styles 1,098 run small and 467 large.

| | Without | With |
| --- | ---: | ---: |
| Average size sold of the styles that run small (steps up from the shop's smallest) | 2.51 | **2.73** |
| Of those that run large | 2.52 | **2.33** |
| Of all others | 2.54 | 2.55 |
| Returned of 100 sold: runs small | 10.9 | **15.0** |
| Runs large | 13.5 | **18.3** |
| All others | 11.1 | 11.3 |
| All together | 11.3 | 12.6 |
| Exchanges for another size | 11,459 | 16,320 |
| First choices missed, average store | 36.2% | 36.1% |
| Units sold | 444,967 | 448,468 |
| Shops that close | 5 | 5 |

- **So the data now holds a reason for a return.** Four or five more of 100 pairs of such a style come back, and they come back for the same neighbouring size.
- **The first choices missed do not move,** because the size that somebody asks for after trying one on counts as their wish.
- **Ten of the 32 shops take nothing back.** There the wrong size stays with whoever bought it.
- **Three small shops move by 10 to 14 of 100 sold, up and down.** The others move by 4 at most.

## What the runtime has to change to switch it on

1. **`WorldOptions.runs_small`,** off by default. `resolved["runs_small"]` holds `fits(...)` of the styles that are off, and `fitting(...)`. Both are hidden.
2. **In `WorldDemand._shoppers`,** for each request and each second wish, before `next_size` and after the choice: `asks_for(seed, store_id, fitting, fits[style], visit_id, first_choice, beside)`. `size` takes the place of `first_choice`, and leaves the alternatives if it is among them. With `back_after_days` that takes the place of `return_after_days`. Ask by the visit and not by the request, so that one person has one foot all day.
3. **In `WorldExchanges.asks_instead`:** whoever has a `back_for` and brings back their own size asks for that one, before any other rule. Whoever took something else that day goes by the old rule. `asks_for` gives the same answer when it is asked again, so nothing has to be remembered.
4. **A shop that swaps no size** gives the money back, or nothing at a final sale, as now.
5. **What people wanted** (gate row 6, `truth.py`) is the size they asked for. For whoever found out that is the size that fits.
6. **Dice:** `runs-small-v1/`, `fitting-v1/` and `fitting-shopper-v1/`. No two shops share any.

## What it does not do

- **The owner does not learn it.** A refill goes by what each size sells, so it follows by itself. A first buy, or a buy for a season, still goes by the sizes that the whole shop sells.
- **The staff do not learn it either,** and nobody puts a note on the shelf.
- **No brand runs small as a whole.** In life many do.
- **There are no half sizes,** so "half a size small" is some people a whole size up.
- **Nobody walks out** because the right size is not there and they do not trust the other. They do what anybody does whose size is gone.
