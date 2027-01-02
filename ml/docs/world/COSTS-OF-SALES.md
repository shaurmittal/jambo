# Rent and staff as shares of what a shop sells

Without this both are shares of what the owner hopes to keep once the goods are paid for ([FIXED-COSTS.md](FIXED-COSTS.md)). Our shops sell less than their owners hope, so the middle shop paid 25 of every 100 dollars it sold for rent. No shop can.

**The founders' numbers (Ishnoor, 29 December, for both founders):** rent takes 5 to 12 of 100 dollars sold, and staff 15 to 25. Some shops are outside. The shops are a mix of shops that exist already and new openings, and most exist.

**The setting is `costs_of_sales`, off by default and not wired yet.** The code is `world/costs_of_sales.py`.

## How it works

- **A shop that exists already pays a rent that fits what a shop like it sells.** Its lease was signed long ago.
- **The owner of a new opening signed for the sales they hope for:** their own guess at how many will ask, with nobody sent away. That can be far too much.
- **Staff is hired as one goes,** so in every shop it fits what a shop like it sells.
- **Only the rent and the wages change.** The day of the rent, the payday, the owner's own money and all else stay as they were drawn.

| What | Range | Where it comes from |
| --- | --- | --- |
| Rent, of what is sold (`RENT`) | 5 to 12 of 100 | The founders |
| Staff, of what is sold (`STAFF`) | 15 to 25 of 100 | The founders |
| Draws that are inside the range (`INSIDE`) | 95 of 100, as many below as above | Our assumption. Fewer finished shops are inside, since one sells more than the usual shop and another less |
| Shops that are new openings (`NEW_OPENINGS`) | 10 to 30 of 100, drawn once for a run | The founders said mostly existing ones. The range is the audit lane's proposal |
| Owners who own the building (`NO_RENT`) | 10 of 100 | Our assumption, as before |
| Shops where only the family works (`NO_STAFF`) | 10 of 100, and 25 before | Our assumption. With 25 a quarter of the shops would be outside the founders' range |
| What a usual shop sells of all that is asked for (`SELLS`) | 62 of 100 | Seen in 32 finished shops of our own. In the middle it was 61, and 65 in those that stayed open |

## What it does

32 stores (seeds 42, 7, 11 and 23, 480 days), with all that was wired in `49f309a` and `order_days` on, computed once. 24 of them exist already and 8 are new openings.

| | Without | With |
| --- | ---: | ---: |
| Rent of 100 dollars sold, middle existing shop that pays one | 24 | **7** |
| The same for new openings | 42 | **17** |
| Staff of 100 dollars sold, middle existing shop that pays any | 20 | 20 |
| Shops with a rent of 5 to 12, of those that pay one | 2 of 28 | **18 of 30** |
| Shops with staff of 15 to 25, of those that pay any | 6 of 23 | **15 of 29** |
| What the middle shop keeps of 100 dollars, before the owner's pay | 0 | **15** |
| Shops that lose money, without the owner's pay | 16 | **11** |
| Shops that close | 7 | **2** |
| First choices missed, average store | 38.6% | **35.3%** |
| Units sold in all stores | 421,513 | 471,963 |
| What the owners take home, all together | $4.1M | $8.7M |

- **The middle is where the founders put it. The edges are still wide:** 4 of 10 shops are outside for rent, and half for staff. Our shops differ a lot in how much they sell of what they are asked for: from about a third to all of it. One draw before the first day cannot know that.
- **Few shops close now, perhaps too few.** Both that close exist already, which is 0.8 of 10. The founders said 1.1 to 1.4 of 10 for shops that exist and 1.6 to 2.7 or more for new openings, and none of the 8 new ones closes. 32 shops are too few to say more. **I did not move anything to get there.** A new opening has only a high rent so far. What else makes it one is the next piece.
- **One shop does worse:** seed 11, store 2 closes on day 105. It had no staff to pay before. Now it pays 67 of 100 dollars for staff, because it sells far less than a shop like it usually does.

**My first try,** with 70 and not 62 for `SELLS`, 80 for `INSIDE`, and staff by the owner's hopes too, gave 9 for rent and 24 for staff in the middle existing shop, and 6 shops closed. I changed it because the founders' numbers are of what is *sold*.

## What the runtime has to change to switch it on

`trial/costs-of-sales-runtime.diff` is the copy that I ran.

1. **`WorldOptions.costs_of_sales`,** off by default. It needs `fixed_costs`.
2. **Right after `fixed_costs(...)`** in `assembly.py`: `costs = costs_of_sales(seed, store, costs, opening, keep, habits=...)`. Everything that comes after takes the new `costs`: the reserve in the bank, the owner's pay and the efforts of `rescues`.
3. **`resolved["costs_of_sales"]`:** `{"new_opening": is_new_opening(seed, store_id)}`. It is hidden. The rent and the wages in the manifest are the new ones.
4. **Dice:** `new-openings-v1/`, `new-opening-v1/`, `costs-of-sales-v1/`.

## What it does not do

- **A new opening differs from the others only by its rent.** It has as many regulars as any shop, and its owner knows as much.
- **Loans still go by what the owner hopes to keep** (`other_costs.py`).
- **The rent still says something about how busy a shop is,** as FIXED-COSTS.md says, and in a shop that exists already more than before: it now follows the true number of visits and not the owner's guess. Keep it out of what a model sees until the founders have thought about it.

## Bills that are neither rent nor staff (`overheads`, 1 January 2027)

Off by default. Energy, insurance, the phone, software, the accountant and advertising had no bill. They were inside the shares above, and since the rents are about
right they sat in the wages: over 24 shops of the rebuilt world the middle established shop that pays wages paid about 26 of 100 dollars sold to its staff. Small Canadian shoe and
clothing shops pay 17 to 20 for labour and 20 to 23 for everything else (EM-002, EM-004). The founders' 15 to 25 for staff is of what a shop is planned to sell, and shops of
the rebuilt world sell about a quarter less than that.

With the setting they are one bill on the first of the month, 2 to 9% of what the shop usually sells, likeliest 5%. It comes off the wages, so a shop with
staff is no dearer in all, but for one with so few paid hours that the wages cannot hold it (at least 60 of 100 of them stay): two of 16 shops paid about 5,000 dollars a year more.
A family shop pays it on top, and `sound_shops` allows for that in its rent. **The 2 to 9% is of planned sales.** Of what was really sold it was over 9% in 4 of 16 shops, at most 21%. Nobody can cut it, and an owner reckons with it. **The share is our assumption:** it is what is left of those 20 to 23 when rent,
cards, freight and the keeping of stock are paid. No source for small shoe shops was found (R4-066, R4-076 and R4-077 have pieces of it).

## A rent that a landlord would take (`real_rent` in `sound_shops.py`, 2 January 2027)

Only with `price_levels`, so every run without it stays as it was. The independent checker found rents of 1 to 2 of 100 dollars sold in older shops that ask little. `sound_shops` shrinks the rent and the staff by one factor until the goods can carry them. Then the keeping of stock and the repairs come off the rent too. The checks lane asked for a floor.

The rent now ends at 4 to 7 of 100 dollars sold at the least, and at 2 to 4 in a cheap place. Each shop draws its own, so there is no line on which many shops sit. What it goes up by comes off the staff, down to 8 of 100, and the rest is the owner's.

| Older shops with rent and staff, 16 towns, of 100 dollars that a shop like it sells | Rent before | Rent now | Staff before | Staff now |
| --- | ---: | ---: | ---: | ---: |
| All 74, the middle one | 5.3 | 6.3 | 15.0 | 14.4 |
| All 74, the lowest tenth | 1.4 | 4.2 | 8.9 | 8.0 |
| 7 cheap places, the middle one | 0.8 | 3.3 | 8.8 | 8.0 |

Computed once, on paper: no shop was run. **The founders said 5 to 12 for rent and 15 to 25 for staff, and the middle shop is at the low end of both.** The floor is theirs at the low end. The two ranges around it and the 8 for the staff are our assumption.

**Not mended, and worth a thought:** even with no reason, a shop that asks little has little staff. An older shop that lives on a thin margin must have low costs, or it would not be old. So the low costs are the reason, and only their split was wrong.
