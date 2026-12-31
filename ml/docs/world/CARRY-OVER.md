# Last year's shoes, and a core shoe's next version

Without this a seasonal shoe comes back every year as if it were new. A pair left over at the end of a season loses only time: a year later it is wanted as much as in its first season. Two audits found it (register issue RB-006), and it is one reason why waiting beat marking down in 12 shops of 12 (RB-005). A core shoe never met its next version either (RB-102).

**The settings are `carry_over` and `next_versions`, both off by default.** The code is `world/carry_over.py`. The runtime's part is in `world_store` and `WorldDemand._wishes` in `assembly.py`, `Goods.draws` in `world/goods.py`, and `_reckons_with` in `assembly_back_office.py`.

**Nobody has measured ageing for shoes.** Every number below is our assumption. Some lean on a figure from another trade. The ids R6-… are lines in `docs/realism-rebuild/evidence/`, and the register issues RB-… are beside it. Both are on the branch `shaurya/port-register` and come to this one with it.

## What was there before

**Without `goods`.** What `goods` does is [further down](#together-with-goods). Measured on Dec 31, 2026, on the branch `shaurya/rr-ageing`, from the hidden weights of 12 shops (seed 42, the settings `EVERYTHING`). There are no dice in it, and trends, price moods and stopped shoes are left out. "First season" is the first one a run sees.

| A seasonal shoe that is | Items | Wanted out of season, against its first season | Wanted in its second season, against its first |
| --- | --- | --- | --- |
| steady in its season (`basic`) | 256 | 0.11 (0.09 to 0.28) | **1.00** (1.00 to 1.00) |
| best at one time of the year (`seasonal`) | 229 | 0.07 (0.01 to 0.27) | **1.00** (0.98 to 1.00) |
| slow to start (`slow_start`) | 263 | 0.18 (0.10 to 0.41) | **1.23** (1.00 to 2.54) |
| a fad (`fad`) | 315 | 0.03 (0.00 to 0.14) | 0.12 (0.02 to 0.85) |

The middle item, and in brackets the lowest and the highest tenth.

So only a fad was ever last year's model. A core shoe never changes by itself, except by its shape: a core shoe that starts slowly grows, and one that is a fad fades. One loss was there already: with `supplier_stock` fewer people want a shoe once its supplier has stopped it.

## How it works

### Last year's model (`carry_over`)

- **Each time its season comes back, a seasonal shoe is wanted a part of what it was the season before.** At a part of 0.5 it is wanted half as much in its second season and a quarter as much in its third.
- **Every item draws its own part.** An item is a style in a colour. A classic boot comes back nearly as it was. The colour of a year is hardly asked for again. How many of a shop's seasonal items are classics is the shop's own draw.
- **It counts from three weeks before the season,** when the wish for the shoe begins to come back. Until then a leftover is wanted as it was without the setting, which out of season is little.
- **A shoe that was always there** is new in the season that is on at the run's first day. If that season is over, it is new in the last one. So what lies there out of season on the first morning is a leftover, and the run's first season is its second.
- **A core shoe loses nothing.** There is no blanket decay. The evidence asks for that: age alone is unproven for core shoes (section 2.7 of `R6-demand-price-and-seasons.md`).
- **A fad loses nothing on top.** It fades by the day already, mostly by more than this.
- **A stopped shoe loses once.** Its supplier stopped it because there is a newer one, and that is also why it is last year's model. The larger of the two losses counts, and not both.

### The next version (`next_versions`)

- **Some of the core styles that a collection brings are the next version of a core style that the shop has,** from the same brand. The old one has been out for 300 days at least, or was always there.
- **From that day on the old one is wanted much less,** for good. It keeps its price and its place on the shelf until the owner does something.
- **A shop without collections never sees one.**

### Together with `goods`

[`goods`](../../src/jambo_ml/simulate/world/goods.py) has an ageing of its own, and it answers a part of the same question.

| | `goods` (`_age`) | `carry_over` |
| --- | --- | --- |
| Which items | Every item that is not core, fads too | The same, without fads |
| How much | One draw per shop, 0.35 to 0.85 a year | One draw per item, 0.1 to 1 each time a season comes back |
| From when | 180 days after its season began, in season and out | Three weeks before its next season |
| How it goes on | A little every day, and it stops after three more years | In steps, once a year, without an end |
| What the shoppers do | Fewer ask for anything at all | They ask for another shoe |
| What the owner knows | Nothing | A rule of thumb |

**An item has one loss by age: the larger of the two, on every day, and never both.** `Goods.draws` takes the smaller of the two parts. So:

- **With `goods` on, last year's model also costs the shop shoppers.** The loss is counted where `goods` counts its own. The seasons then say only when a shoe is wanted, and nothing of its age.
- **A core shoe whose next version came** is counted there too.
- **A stopped shoe has the largest of the three losses.** That holds with `carry_over` on. With it off, `goods` and `supplier_stock` multiply as they did.
- **A fad still fades twice with `goods` on:** by its shape and by `_age`. `carry_over` does not change that.
- **With `carry_over` off, `goods` does what it did,** to the last row.

### What the owner knows

- **The owner does not know how a shoe carries over.** Their own list of seasons does not have it. A test holds that.
- **They have a rule of thumb.** Everybody in the trade knows that last year's shoes sell less. So an owner who buys for a season that comes back reckons with a part of the last one, the same part for every shoe. It is drawn and not worked out from the truth. Some owners think that nothing changes.
- **They learn the rest from what sells.** After the season they remember what the shoe did in it, as before.
- **Nobody tells them of a next version.** They see it in the sales, and their refills shrink with those.

Without the rule of thumb every owner would buy a full second season of a shoe that sells half. That would fill the shelves with leftovers of our own making.

## The numbers, and where each comes from

Classes are those of `docs/realism-rebuild/evidence/README.md`.

| What | Range | Class | Why this range |
| --- | --- | --- | --- |
| Seasonal items that are classics (`CLASSICS`) | 10 to 70 of 100, most often 35, one value per shop | our assumption | A comfort shop and a fashion shop differ, and nobody has counted. With the two rows below, an average seasonal item keeps 0.40 to 0.72 of the wish, by shop. Packaged goods keep about 0.70 a year (R6-088, measured-adjacent), and clothes at a fashion chain less (R6-089, measured-adjacent, about age and not about its size) |
| What a classic keeps each time (`CLASSIC_KEEPS`) | 0.75 to 1 | our assumption | From a little better than packaged goods to no loss |
| What any other item keeps (`FASHION_KEEPS`) | 0.1 to 0.6 | our assumption | Below packaged goods. Wide on purpose |
| What the owner reckons with (`OWNER_RECKONS`) | 0.4 to 1, one value per shop | our assumption | About the range of what shops really see, so owners are wrong both ways |
| New core styles that are a next version (`REPLACES`) | 0 to 60 of 100, one value per shop | our assumption | Running shoes get a new version about every 12 months (R6-085, anecdote, no page checked in full). Most other shoes do not |
| How long a model lives at least (`LIVES_DAYS`) | 300 days | our assumption | The low end of the 10 to 18 months suggested beside R6-085 |
| What the old model keeps (`OLD_KEEPS`) | 0.25 to 0.75 | our assumption | The old version is sold at 15 to 35% off, and later at 40 to 50% (R6-085, anecdote). At an elasticity of 1.8 a shoe that needs such a cut to sell as before is wanted 0.75 to 0.29 times as much at its old price. At 2.2, the likeliest in `goods.py`, it is 0.70 to 0.22. That is our working and no measurement |

## What the runtime does

1. **`WorldOptions.carry_over`** needs `core_styles`. `resolved["carry_over"]` holds the shop's two draws and, under `keeps`, the part of every seasonal item. A fad has 1 there.
2. **`WorldOptions.next_versions`** needs `core_styles` and `collections`. `resolved["next_versions"]` names each style that is replaced, by which, from which day, and what it keeps. The day can be after the run's last one, as with collections.
3. **Both are hidden truth.** They are in the private manifest and in no observed table.
4. **The shoppers get `AgeingSeasons`,** which are the shop's seasons with the losses in them. With `goods` they are also `Goods.last_years`. The owner gets the seasons without.
5. **The owner's buys for a season that comes back** are the usual ones times the rule of thumb, near the season and months ahead. Markdowns, refills and what is dropped go by the same rules as before.
6. **Dice:** `carry-over-v1/` for the shop, `carry-over-item-v1/` for each item, `next-versions-v1/` for the shop's share and `next-version-v1/` for each new style. A next version goes by what came before it, so a run is the beginning of any longer one.

## What it changes: marking down still does not pay

Measured on December 31, 2026, on made-up shops. None of it is validated against a real one. Seeds 42 and 7, 12 shops each, 500 days, with `EVERYTHING` and `goods tag_price local_trade floor_staff stock_costs owner_time owner_hears sound_returns sound_shops`. Each shop ran twice: with its owner's markdowns and campaigns, and with neither. The table counts the shops of 12 that earned more with neither.

| Ageing | At cost, seed 42 | At cost, seed 7 | Old stock at 30%, seed 42 | Old stock at 30%, seed 7 |
| --- | --- | --- | --- | --- |
| Neither | 10 | 10 | 11 | 8 |
| `goods` alone | 11 | 12 | 8 | 10 |
| `carry_over` alone | 11 | 11 | 10 | 11 |
| Both, the larger loss | 12 | 11 | 8 | 9 |

- **An owner who never marks down still earns more in most shops, with or without ageing.** In the middle shop it is 2 to 5% of sales. Two seeds of 12 shops cannot tell the four rows apart.
- **"Earned"** is sales less refunds, plus what a clearing brought in, less every bill, plus the change in stock at cost. In the last two columns, stock with no sale for 90 days counts at 30% of cost, which is our assumption.
- **What that leaves out:** the owner's own pay, what a leftover would really fetch, and what happens after day 500. A seasonal shoe counts as old out of season. A loan is no income, while paying it back is a bill. Some shops closed in one of the two runs, and so had fewer days.
- **Ageing did not leave more stock behind.** We expected 5 to 20% more seasonal shoes left at the end, classics aside. With both there were 3% fewer than with neither on seed 42 and 19% fewer on seed 7. The shops also sold 11 and 14% less.
- **"`carry_over` alone"** was made in a script outside this folder, by setting `A_YEAR_LATER` in `goods.py` to 1. There is no setting for it.

## Does "a season begins at the full price" still make sense?

The owner puts every seasonal shoe back to the full price on the first day of its season, whatever was left (`_review` in `assembly_back_office.py`).

- **For a classic it does.** It is what the trade calls pack and hold: put it away and bring it out next year.
- **For the rest it is one owner's habit and not every owner's.** Last year's colour goes back to the full price beside the new one, and the owner waits 20 to 180 quiet days again before they mark it down. That can be most of the season.
- **It was left as it is.** The owner does not know which shoe is a classic, so the rule uses nothing hidden. A draw per owner, back to the full price or not, would be better. Nobody has been asked how many do.

## What it does not do

- **Without `goods` nobody stays away because the range is old.** Shoppers go to other shoes in the shop. A shop full of last year's shoes is asked for as much as one with new ones. So an old range costs the leftover pairs and no customers, which is kinder than life.
- **The year does not move with the weather.** `goods` moves a season by days or weeks. A shoe is last year's model from the usual date on.
- **Right after its first season a leftover is wanted as much as without the setting,** 3 to 30% of what it was in its season.
- **Within a season nothing fades** but a fad. A missing size does not make the others less wanted (R6-078).
- **A next version is a shoe like any other.** It does not inherit how wanted the old one was, its price or its name, and the owner's guess about it is as blind as for any new shoe.
- **The old model can still be ordered,** and nobody warns the shop. A real brand does both: it stops the old one and says so beforehand.
- **Other sellers do not clear the old model.** In life its price falls everywhere at once.
- **`seasonal_sells_out` does not know of it.** A brand has as much left of last year's model as of a new one.
- **Boxes do not spoil,** and what it costs to keep them is `stock_costs`. Neither belongs here.

## What would settle the open numbers

- **From one shop's till, two years or more:** the units of each seasonal style in its first and in its second season, counting only weeks with a full size run at the full price. That gives `CLASSICS` and both parts for one shop. Five shops would give a range.
- **From the owner:** "Take ten seasonal styles that were left over last year. How many sold like new this year, and how many did you have to give away?" And: "When last year's boots come out again, what is on the tag?"
- **For a next version:** the weekly sales of one running shoe from three months before its next version to six months after, with its price.
