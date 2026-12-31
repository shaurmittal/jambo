# Core styles all year, seasonal ones once

Without this setting an owner refills every style by the same rule until it is dropped. Ishnoor's answers of 28 December 2026 are
different: "keep in mind the core (evergreen) shoe reordering is different from seasonal ordering", "out of 10 styles, ~40% are
core. exceptions are always there", and seasonal ones are "mostly bought once before the season, exceptions are always there".

**It is off by default.** The code is `world/core_styles.py`. It works with `careful_refills` and without.

## How it works

1. **Every style is really core or seasonal,** for all its colours and sizes, and it never changes. A shoe that sells steadily is more
   likely to be core than a fad or one with a best time of the year. The owner has an opinion about each, and is sometimes wrong.
2. **A core style is refilled all year** by the rule the store has, careful or not.
3. **A seasonal item has one season a year.** It begins on the date it went on sale. An item that is there from the run's first day has
   it around the time it sells best, or at any time of the year if it has none.
4. **Shoppers want a really seasonal item in full in its season and little outside it.** The wish fades over three weeks and comes back
   over three weeks. The number of shoppers does not change: out of season they ask for other shoes.
5. **It is bought for the season as a whole,** early enough to be there about two weeks before. It is what the store sells of that size in a
   day, times the days of the season, times how much of that the owner dares to buy, and by the owner's belief in the style. What
   is there already is taken off. Sales from outside an item's season do not count for it. For an item whose season was over before the run
   began, or that was always there, what the owner remembers of its last season goes before the belief. The first buy of a new collection is
   sized in the same way.
6. **A store that opens in the middle of a season** buys once for the rest of it, as soon as the owner can tell what sells. Nobody
   buys for the last two weeks. So does an owner whose first buy of a new item came before they knew what its size sells.
7. **After that nothing is refilled,** but for the exceptions. They are seasonal items that have sold fast for a while in their season, by
   the proof of [careful refills](CAREFUL-REFILLS.md), which every owner has here. One that sold fast and then sold out is among them. Of those a share, drawn per store, is refilled
   like a core one, by how it is selling, as long as the box comes two weeks before the end of the season.
8. **A season begins at the full price,** whatever was left of the last one, and no more is bought of what is being sold off. An owner
   who looks at the range judges a seasonal item in its season and by it. Out of season they go by the last one they saw, and never drop what
   they have ordered for the next, also when that is only a part. An owner who looks only on the day of the one collection a year never judges what
   has its season from that day.
9. **A season counts as bought when the owner has ordered all they wanted for it,** or has enough. What the money did not cover, or the
   supplier cancelled, is ordered again as soon as it can be, for the days that are left. What is left after the season is sold, marked down or cleared by the
   settings that do so for everything.

10. **An owner remembers the seasons they saw.** When a season is over they look at what the item sold on the evenings on which a size of it
    was there, against what a size of the other items sold in the same months. It is all in the store's own records, and it takes the
    place of what they remembered or believed before. The less there was to see, the more the old idea counts.

11. **An owner finds out that a style they took for seasonal sells all year.** From three weeks after its season to three weeks before the next, they set
    what it sells at the full price, with no campaign on it, against what it would have sold in its season. Once that would be 8 units, half of them is enough, and the style
    is core from then on. A quiet store takes longer, and one that is sold out finds out nothing. The 8 and the half are our assumptions.
    They can be wrong, and then they stay wrong.

12. **The store opens with little of what is out of season.** Within each size the opening units go to items by how wanted the owner thinks they are on the first
    day. Each line that would open with something keeps one, as old stock. The units of a size do not change.

## What an owner draws

| What | Range | Drawn | Whose number |
| --- | --- | --- | --- |
| Styles that are core | 10 to 80% | 35% is likeliest, 42% on average | **About 40% is Ishnoor's.** The range is our assumption |
| How often a steady style is core | Its odds are 4 times those of another | The same everywhere | Our assumption |
| How often the owner is wrong about a style | 0 to 20% | Evenly | Our assumption |
| How wanted a seasonal item is out of its season | 3 to 30% of in it | Low is likelier | Our assumption. Ishnoor was asked |
| Length of a season | 90 to 210 days | Evenly | Our assumption |
| How much of the season is bought | 50 to 110% | Evenly | Our assumption. Some owners would rather sell out |
| How well the owner remembers how an item sold last season | A correlation of 0.7 to 0.97 with how wanted it really is | Evenly | Our assumption. Their eye for a style they never had is 0 to 0.9. It is told against the average of the range they had, because what a store sells of a size is an average too |
| Seasonal items that sell fast and are refilled | 5 to 75% | 30% is likeliest, 37% on average | **30 to 40% is Ishnoor's.** The range is our assumption |

## What it does not do

- **Stock for a new season that comes early sells at the old markdown** until the season begins, about two weeks at most.
- **The audit tool `ceiling.py` refuses such a run.** It works out demand again and knows no seasons of styles. `luck.py` does.
- **The opening stock is as large as it was,** also of a store that opens in the middle of a season. Only what it is made of changes.
- **A shoe of a new collection comes back a year later,** unless the owner drops it. A real owner would often take the next model.
  It is wanted as much as in its first season. [`carry_over`](CARRY-OVER.md) makes it last year's model.
- **Nobody finds out the other mistake,** a seasonal style taken for core. It is refilled by what it sells, so its orders shrink by themselves.
- **A missed first choice is not always a customer who hears "not in your size".** Shoppers here go on wanting a seasonal shoe that is
  sold out in every size, and in a real shop it would not be on show any more. That is most of the misses in a season.
  [`on_the_wall`](ON-THE-WALL.md) mends it.
