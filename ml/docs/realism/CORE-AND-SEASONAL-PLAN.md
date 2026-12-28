# Core and seasonal shoes: a plan for rules 3 and 4

Written on 28 December 2026, 22:55 IST, by the checks lane on Ishnoor's Mac. **Nothing of it is built or measured.** Rules 1 and
2 are built (`careful_refills`, branch `ishnoor/wire-careful-refills`).

**Ishnoor's words:** "keep in mind the core (evergreen) shoe reordering is different from seasonal ordering", "out of 10
styles, ~40% are core. exceptions are always there", and on seasonal shoes "mostly bought once before the season, exceptions
are always there".

## What the code has today (read at `cad3466`)

- **Demand already has kinds.** Each style in a colour is basic, a fad, a slow start or seasonal (`world/lifecycle.py`). A seasonal
  one has a day of the year on which it sells best. This is hidden, and no owner acts on it.
- **Every owner refills every shoe by one rule,** until `range_drops` drops it.
- **A first buy lasts until the first refill can be there,** and not for a season.
- **A store opens with one to a few of each size** of nearly everything, whatever the shoe is.

## What we would build: one setting, off by default

1. **The owner calls each style core or seasonal.** About 4 of 10 are core, and each store draws its own share around that. The
   owner has an eye for it: a basic shoe is more likely to be called core, and a seasonal one or a fad less likely. They are
   sometimes wrong. It is the owner's private view, in a hidden place like their other opinions.
2. **A core style** is refilled all year by the rule the store has now, careful or not.
3. **A seasonal style has a season.** For a new collection it begins on the day it goes on sale. For the shoes a store opens with it
   comes back every year on a date of its own, before the shoe's best day where it has one. How long it is, is drawn per store.
4. **It is bought once, for the season.** That one buy is as deep as the owner thinks the season will take, from what the store sells
   and not from what will happen.
5. **Exceptions are drawn per store:** the share of seasonal styles that are refilled during the season after all. In most stores
   it is small, in some it is none and in a few it is large.
6. **After the season nothing is ordered** until the owner buys for the next one. What is left is sold, marked down or cleared by the
   settings that exist.

## What can go wrong

- **A store in the middle of a season on day one.** With one pair of each size and no refills it would sell out in days. Its
  seasonal shoes have to open with what is left of a season's buy, and its bank with what that cost.
- **A store without collections** (one in five) would lose six shoes in ten for good if a season never came back. So it has to.
- **Money.** A season's buy is a big bill at once. Supplier credit and the rent decide whether a store survives it. Count the stores
  that close and that break, with and without.
- **A leak.** How deep a season's buy is may follow from what the owner knew, and never from how the season will go. The cloud
  session writes a check for this.
- **What sells out stays sold out,** so missed shoppers go up on purpose. The share of stores over 30% needs watching.

## Order of work

The owner's view and the season first, as pure functions with tests. Then the one buy. Then the opening stock and the cash. Then
four seeds against `careful_refills` alone, 128 stores, and the leak check.

## Added at 23:30 IST: shoppers need the season too

The owner's side is built on `ishnoor/wire-core-styles` (`20f55c1`), without a change to the opening stock: a store in the middle of a season
buys once for the rest of it. 9 of 32 stores broke, because shoppers go on asking for a seasonal shoe all year. So, still under the one
setting `core_styles`:

1. **What a style really is comes first, and the owner's opinion after it.** About 4 in 10 styles are really core, by a share drawn per
   store. The owner calls a style wrong with a chance of their own, from never to about 1 in 5. Today it is the other way round: the
   opinion leans on the shape of the demand.
2. **A really seasonal style is wanted in full in its season and little outside it.** How little is drawn per store, around what Ishnoor
   says (asked at 23:16). It rises and falls over about three weeks, so that no date gives the season away.
3. **The number of shoppers stays.** The weight of a style only decides which shoe is asked for, so in winter more of them ask for winter
   shoes and core ones.
4. **Where:** `weight` and `range_appeal` in `world/lifecycle.py`, and the place in `world/choice.py` that calls them. The season's dates are
   those of `season_begins` in `world/core_styles.py`, the same for shopper and owner.
5. **The audit tools that work demand out again** (`luck.py`, `ceiling.py`) refuse such a run until they know of it, as they did with
   `shopper_types`.
6. **Then measure again:** the same 32 stores, and 128 if they look right. No number is changed to make them look right.

## Looked up on 29 December, 00:15 IST: how often a shoe shop does not have the size

**No page we found gives the number we need:** of all shoppers who ask for one shoe in one size, how many hear that it is not there. We read
search summaries and not the full papers. Nothing in the simulator was changed for any of it.

| What it says | Source | What it cannot tell us |
| --- | --- | --- |
| 65% of 1,006 US footwear shoppers gave up a purchase because their size was out of stock, about as many as over the price (67%) | [AlixPartners and FDRA, spring 2026](https://www.alixpartners.com/newsroom/alixpartners-spring-2026-footwear-survey/) | It counts people to whom it happened, and not how often |
| Of the demand that meets an empty shelf, about 28% is lost, in 217 stores of a sportswear chain | [MSOM 2023](https://ideas.repec.org/a/inm/ormsom/v25y2023i2p468-488.html) | How often the shelf is empty |
| At least 25% of the demand for a missing size goes to the size next to it | [Akchen and Caro](https://discovery.ucl.ac.uk/id/eprint/10220174/1/Akchen_Caro_On-Size-Substitution.pdf) | The same |

So a third of first choices missed is not shown to be wrong and not shown to be right. Ishnoor's own estimate is the best we can get, and he
is asked: "out of 10 shoppers who ask for a certain shoe in their size, how many hear that it is not there?"
