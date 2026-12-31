# A shop that can run out of room

Without this, stock takes no space. Any number of units fits into any shop, and a pair that is there is found the moment somebody asks. A shop that is given three times its stock then only sells more, and nothing pushes back. The audits found both halves of this (register issues RB-002 "A shop never runs out of room" and RB-096 "A pair that is in the shop is always found").

This setting gives each shop a room of its own. Above it a pair that is there is now and then not found, and the shopper is told no.

**The setting is `tight_space`, off by default.** The code is `world/tight_space.py`. The runtime's part is `StoreRun._is_found` in `core/store_run.py`.

## How it works

- **A shop has a comfortable number of units.** It is drawn once, for good. Up to that number nothing changes at all: every row of the run is the same as without the setting.
- **Above it, some pairs are not found.** When somebody asks for a size that is there, the staff may come back without it. The shopper is told no, exactly as if the shelf were empty. They take their next choice or leave.
- **The chance grows with how far over the shop is.** It is 0 at the comfortable number, grows in a straight line, and reaches the shop's worst at 1.2 to 2 times that number. Then it stays there.
- **The pair stays where it is.** The next shopper who asks for it has luck of their own.
- **Nobody in the shop knows.** The comfortable number and the pairs that were not found are hidden truth. The owner sees what they saw before: the record says there is one, and somebody left without it (`found_empty_on`). So the size may be counted the next day. Then the pair is there and the record was right.

## What the room goes by

This was the hard part. The room has to be known before the run, and it must not grow when a run gives the shop more stock (`stock_multiplier`).

**The choice:** the stock the shop was drawn to open with, or full shelves by the owner's own plan, whichever is more. Then times the shop's own headroom.

Full shelves are 20 weeks of the sales the owner expects. That number is not new. It is `SHELF_WEEKS` in `world/owner_pay.py`: an owner who opens with less than that has the money for the rest, and keeps it for stock. So it is what this world's owners already plan to fill their shelves with.

Why not the opening stock alone: a shop here opens with anything from 4 to 34 weeks of the sales its owner expects. The ones that open thin fill up afterwards. That is ordinary business and no sign that the shop is too small. In a whole year some shops hold 2.4 to 3.5 times their opening stock for most of the time (measured by the integrator on 12 shops, 365 days).

Seven other anchors were laid beside it. All of them were tried on the same 24 ordinary shops (`EVERYTHING`, seeds 42 and 7, 12 shops each, 120 days from Jan 5, 2026, three shops to a run). The shops' stock was looked at every ten days and at its highest day.

| Anchor | Shops ever over in an ordinary run | Over on most days | Over on day one with three times the stock | Of the 10 shops that open thin, over if they reach 2.4 times their opening |
| --- | --- | --- | --- | --- |
| Opening stock x 1.3 | 5 | 1 | 24 | 10 |
| Opening stock x headroom | 6 | 1 | 24 | 10 |
| 20 weeks of the plan x headroom | 5 | 3 | 16 | 2 |
| Sizes in the range x the usual depth x headroom | 10 | 10 | 20 | 7 |
| Rent x the usual units for each dollar x headroom | 8 | 7 | 20 | 7 |
| Opening or 13 weeks of the plan, the larger, x headroom | 3 | 1 | 21 | 5 |
| **Opening or 20 weeks of the plan, the larger, x headroom** | **2** | **0** | **16** | **2** |
| Opening or 26 weeks of the plan, the larger, x headroom | 0 | 0 | 14 | 0 |

"Open thin" means less than 13 weeks of the owner's plan on the first day.

- **The range says little about room here.** Shops hold from 1 to 34 units of each size on offer.
- **The rent says little either.** Shops hold from 0.17 to 2.4 units for each dollar of monthly rent, because the goods of one cost several times those of another. An owner of the building pays no rent at all, so that shop would have no room.
- **The plan alone is wrong for shops that open deep.** Some open with 25 to 34 weeks. They exist, so that stock fits somewhere.

**What this anchor does not give.** Three times the opening stock puts 16 of the 24 shops over their room, 14 of them by 1.4 times or more. It leaves 8 with room to spare. Those opened with 4 to 10 weeks of stock, and about three times the opening is what some such shops fill up to by themselves. No anchor can leave the ordinary run of such a shop alone and also call the same number of units too many. For these shops more opening stock is still free of this cost.

**What is not checked yet:** a whole year. These runs were 120 days. Shops that fill up slowly can be over later in the year, so the share of cramped shops is likely above 2 in 24.

## The numbers, and where each comes from

Classes are those of `docs/realism-rebuild/evidence/README.md`. "Our assumption" means no source has the number.

| What | Range | Class | Why this range |
| --- | --- | --- | --- |
| Full shelves (`SHELF_WEEKS`) | 20 weeks of the sales the owner expects | our assumption | Taken over from `owner_pay.py` and not chosen again here |
| That a shop's room follows that plan | The larger of the two | our assumption | No source ties a shop's space to its owner's plan. The table above is why |
| Comfortable over planned (`HEADROOM`) | 1.0 to 1.9, by ratio | our assumption, bounded by measured-adjacent | Comfortable is about 2.5 pairs for each gross square foot (R1-071), and chains keep 1.3 to 2.5 (R1-070, R1-096). 2.5 over those is 1.0 to 1.9. That planned stock is like the stock of those chains is our reading |
| Where the chance is at its worst (`FULL_AT`) | 1.2 to 2.0 times comfortable | our assumption, around one measured shop | One shoe shop of 10,000 pairs overflowed at 3.8 pairs for each square foot and fitted at 2.2 (R1-071). The research file reads that as comfortable to 2.5 and overflowing by 3.5 to 4, which is 1.4 to 1.6 times. One shop, so the range is wider |
| The worst chance (`AT_WORST`) | 3 to 16 of 100 pairs that are there and asked for, by ratio | our assumption, with a measured-adjacent ceiling | At one large chain 16 of 100 items that customers asked staff for were there and not found (R1-008). That was a large open-shelf shop of books and media, so it is the ceiling. The lower end is the research file's guess for a tidy shop (2 of 100) times its guess for passing the comfortable number (1.5), and both are guesses (R1-008, R1-049) |
| A straight line between the two | | our assumption | The chain study says that more stock raises the number of items nobody can find, and gives no shape (R1-049) |
| Nothing at all below the comfortable number | 0 | our assumption | A tidy shop also fails to find some, perhaps 2 of 100. That is another mechanism and is left out here, so this one can be measured alone |

## What it does to sales

Pairs of short runs, seed 42 (shops 5, 10 and 2) and seed 7 (shop 8), 120 days from Jan 5, 2026, `EVERYTHING` with only the two settings changed. The first three were picked because they are over their room with three times the stock. The last one is a shop that opens thin.

| Shop | Stock | Room | Units sold, off | Units sold, on | First choices missed, off | First choices missed, on | Not found |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 42 / 5 | ordinary | 6,532 | 3,586 | 3,586 | 381 | 381 | 0 |
| 42 / 5 | three times | 6,532 | 3,658 | 3,597 | 256 | 455 | 250 |
| 42 / 10 | ordinary | 10,275 | 5,779 | 5,779 | 763 | 763 | 0 |
| 42 / 10 | three times | 10,275 | 5,925 | 5,726 | 371 | 848 | 537 |
| 7 / 8 | ordinary | 924 | 455 | 447 | 191 | 200 | 7 |
| 7 / 8 | three times | 924 | 527 | 485 | 108 | 157 | 55 |
| 42 / 2 | ordinary | 22,326 | 8,144 | 8,144 | 3,660 | 3,660 | 0 |
| 42 / 2 | three times | 22,326 | 9,726 | 9,726 | 2,417 | 2,417 | 0 |

So it depends on the shop. With the setting on, three times the stock sells 11 units more in the first shop, 53 fewer in the second and 38 more in the third. In the fourth it sells 1,582 more and the setting does nothing. More stock still sells more in three of the four. That fits the one chain study, where more stock still raised sales overall (R1-049). What the extra stock costs is not in this table.

In the two larger shops about 3 in 10 of the pairs that were not found belonged to somebody who left with nothing (68 of 250 and 169 of 537). The others took another shoe. In the small shop it was 36 of 55.

## What the runtime does

1. **`WorldOptions.tight_space`**, off by default. `resolved["tight_space"]` has what the shop drew: `planned_units`, `headroom`, `full_at`, `at_worst` and `comfortable_units`. It goes by the opening stock before `stock_multiplier`, and not by the length of the run.
2. **The shop is counted once a day**, when somebody first asks for something. The boxes of the morning are in by then. All that is really there counts, also a new style that came before its first day on sale.
3. **`checkout`** asks the shop's stockroom (`StoreScenario.stockroom`) about each size that is there, best first, until one is found. It is never asked about a size that is not there.
4. **Dice:** `tight-space-v1/` for the shop, `not-found-v1/` for each request and size. A request meets the same luck in every run, and what a fuller shop finds an emptier one finds too.
5. **Table:** hidden `not_found`, with a file only in a run that has a row. A missed first choice without a row there was truly not in the shop.
6. **The run's report** (`measure.py`) has one more reason for a missed first choice, "There, and not found", in a run where it happened.

Two runs with another stock no longer hear the same requests on later days, because a shopper who was let down may come again or stay away.

## What it does not do

- **Nothing is refused or stored elsewhere.** Real owners rent a unit, use the basement or send boxes back (R1-076, R1-090). Here every box is taken in. The evidence says to do that above about 3.5 pairs for each square foot.
- **Room costs nothing.** No holding cost and no rent for more space. That is the other half of WP-01.
- **The owner never learns that the shop is full.** A real owner sees boxes on the floor and buys less. Here only the owner's ordinary rules hold them back.
- **Nobody works slower.** Boxes are put away as fast, and nobody waits longer for a pair (R1-071 and the research file ask for it).
- **Staff make no difference.** New staff misplace more, and training helped at one chain (R1-105). That belongs to the staff package.
- **A count always finds the pair.** A real count in a full shop misses some, and then the record is set too low.
- **One pair is as hard to find as five.** And a pair that was not found this morning is no harder to find this afternoon.
- **A shoe takes as much room as a shirt.** The room is in units, and goes by the shop's own plan, so a shop is only compared with itself.

## What would settle the open numbers

- **The room:** ask five owners how many pairs they have today, how many the shop holds at most, and what they did the last time it was more. With the square feet of floor and back room that gives the headroom.
- **The chance:** a two-week tick sheet in one shop: a size was asked for, the record said there was one, it was found or not, and it turned up later or not. Once in a usual week, and once in the week when the new season's boxes come in.
- **The plan:** the stock of a shop at the end of each month for a year, beside its weekly sales. That says whether 20 weeks is what full shelves are.
