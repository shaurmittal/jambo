# Last year's shoes, and a core shoe's next version

Without this a seasonal shoe comes back every year as if it were new. A pair left over at the end of a season loses only time: a year later it is wanted as much as in its first season. Two audits found it (register issue RB-006), and it is one reason why waiting beat marking down in 12 shops of 12 (RB-005). A core shoe never met its next version either (RB-102).

**The settings are `carry_over` and `next_versions`, both off by default.** The code is `world/carry_over.py`. The runtime's part is in `world_store` and `WorldDemand._wishes` in `assembly.py`, and `_reckons_with` in `assembly_back_office.py`.

**Nobody has measured ageing for shoes.** Every number below is our assumption. Some lean on a figure from another trade.

## What was there before

Measured on Dec 31, 2026, from the hidden weights of 12 shops (seed 42, the settings `EVERYTHING`). There are no dice in it, and trends, price moods and stopped shoes are left out. "First season" is the first one a run sees.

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
| What the old model keeps (`OLD_KEEPS`) | 0.25 to 0.75 | our assumption | The old version is sold at 15 to 35% off, and later at 40 to 50% (R6-085, anecdote). At the likeliest elasticity of [`price_matters`](PRICE-MATTERS.md), 1.8, a shoe that needs such a cut to sell as before is wanted 0.75 to 0.29 times as much at its old price. That is our working and no measurement |

## What the runtime does

1. **`WorldOptions.carry_over`** needs `core_styles`. `resolved["carry_over"]` holds the shop's two draws and, under `keeps`, the part of every seasonal item. A fad has 1 there.
2. **`WorldOptions.next_versions`** needs `core_styles` and `collections`. `resolved["next_versions"]` names each style that is replaced, by which, from which day, and what it keeps. The day can be after the run's last one, as with collections.
3. **Both are hidden truth.** They are in the private manifest and in no observed table.
4. **The shoppers get `AgeingSeasons`,** which are the shop's seasons with the losses in them. The owner gets the seasons without.
5. **The owner's buys for a season that comes back** are the usual ones times the rule of thumb, near the season and months ahead. Markdowns, refills and what is dropped go by the same rules as before.
6. **Dice:** `carry-over-v1/` for the shop, `carry-over-item-v1/` for each item, `next-versions-v1/` for the shop's share and `next-version-v1/` for each new style. A next version goes by what came before it, so a run is the beginning of any longer one.

## What it did in two shops

Seed 42, shops 4 (footwear, about 1,800 visits a week) and 7 (apparel, about 1,600), 500 days from Jan 5, 2026, `EVERYTHING` with `price_matters`. Two shops show that the link works. They say nothing about how large the effect is in general. "Back" is from three weeks before the second season on.

| Seasonal items that are back | Shop 4, off | Shop 4, on | Shop 7, off | Shop 7, on |
| --- | --- | --- | --- | --- |
| First choices in season, not a classic | 8,672 | 4,054 | 2,271 | 896 |
| First choices in season, a classic | 11,288 | 11,421 | 1,662 | 1,554 |
| Units bought, not a classic | 9,214 | 4,087 | 2,631 | 1,518 |
| Units left on the last day, not a classic | 5,766 | 5,689 | 1,411 | 1,556 |
| Units sold, not a classic | 10,701 | 5,021 | 2,636 | 1,057 |
| Units left on the last day, a classic | 8,945 | 8,516 | 790 | 605 |

- **As many of last year's shoes are left, though the shop bought about half as many.** They sell half as fast or less. That is the cost of waiting.
- **The shop as a whole hardly notices.** The margin on what was sold, before returns, fell by 0.1% in shop 4 and by 0.7% in shop 7, because the shoppers took other shoes.
- **Never marking down still wins.** With markdowns and campaigns off that margin was 8.9% higher in shop 4 and 17.2% higher in shop 7 with `carry_over` on, and 8.9% and 17.6% with it off. What was left at cost was larger without markdowns, but by much less than that.
- **Where the markdowns go says why.** About 3 in 10 core pairs were sold below the full price, and core pairs were 52% of all that was sold at a cut in shop 4 and 70% in shop 7. A core shoe loses nothing by waiting, so a cut on it gives money away. This setting makes waiting cost something for last year's shoes. It does not make an owner choose better what to mark down.
- **`next_versions` did next to nothing here.** Three core styles of shop 4 were replaced, all in the last 45 days of the run, and four of shop 7. With it on as well, that margin moved by -0.4% and +0.2%. A paired run of it needs more shops with many collections.

## Does "a season begins at the full price" still make sense?

The owner puts every seasonal shoe back to the full price on the first day of its season, whatever was left (`_review` in `assembly_back_office.py`).

- **For a classic it does.** It is what the trade calls pack and hold: put it away and bring it out next year.
- **For the rest it is one owner's habit and not every owner's.** Last year's colour goes back to the full price beside the new one, and the owner waits 20 to 180 quiet days again before they mark it down. That can be most of the season.
- **It was left as it is.** The owner does not know which shoe is a classic, so the rule uses nothing hidden. A draw per owner, back to the full price or not, would be better. Nobody has been asked how many do.

## What it does not do

- **Nobody stays away because the range is old.** Shoppers go to other shoes in the shop. A shop full of last year's shoes is asked for as much as one with new ones. So an old range costs the leftover pairs and no customers, which is kinder than life. `range_pull` could carry it.
- **Right after its first season a leftover is wanted as much as without the setting,** 3 to 30% of what it was in its season.
- **Within a season nothing fades** but a fad. A missing size does not make the others less wanted (R6-078).
- **A next version is a shoe like any other.** It does not inherit how wanted the old one was, its price or its name, and the owner's guess about it is as blind as for any new shoe.
- **The old model can still be ordered,** and nobody warns the shop. A real brand does both: it stops the old one and says so beforehand.
- **Other sellers do not clear the old model.** In life its price falls everywhere at once.
- **`seasonal_sells_out` does not know of it.** A brand has as much left of last year's model as of a new one.
- **Boxes do not spoil** and nothing is charged for holding stock. Neither belongs here.

## What would settle the open numbers

- **From one shop's till, two years or more:** the units of each seasonal style in its first and in its second season, counting only weeks with a full size run at the full price. That gives `CLASSICS` and both parts for one shop. Five shops would give a range.
- **From the owner:** "Take ten seasonal styles that were left over last year. How many sold like new this year, and how many did you have to give away?" And: "When last year's boots come out again, what is on the tag?"
- **For a next version:** the weekly sales of one running shoe from three months before its next version to six months after, with its price.
