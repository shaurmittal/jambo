# What is really random from store to store

Asked for by Ishnoor on 28 Dec 2026: no training before the data has real domain randomisation. The gate asks whether stores differ. This asks the other question: **which numbers are the same in every store?** A model can learn such a number by heart, and a real store will have another one.

Read from the data card, the code, and the settings of 4,000 stores (four runs with the twelve settings, code `61af02f`). All of these numbers are assumptions, as the data card says.

## What no store does at all

More important than any number below, because no wider range of numbers can create it. Found by a separate reader, and the first one confirmed by us.

1. **No store gets a new collection.** Every style is launched by day 60 of a run (6 March), and nothing is launched after that. Nothing is ever taken out of the range either. Real clothing and shoe shops change with each season.
2. **No owner gives up on an item.** The owner keeps at least one of every established size in stock for good, except while it is marked down (`merchant.py`, `keep_stocked`).
3. **No shopper buys two things.** Every sale is one unit, and there are no baskets.
4. **No store is cheap or expensive.** Every store draws its prices from one range: cost $5 to $120, sold at 1.35 to 3.5 times that.
5. **No store pays rent or wages.** Cash only pays for stock, which matters for every decision about money.
6. **No shopper stays away after an empty shelf.** Lost sales never cost later visits.

## The same in every store

Ordered by how much we think a wrong value would mislead a model. That order is a judgement and not a measurement.

| What | The one value | Why it matters |
| --- | --- | --- |
| How unequal styles are | One spread for how wanted a style is (lognormal, 1.1) | It decides how much the best sellers sell and how slow the slow ones are. Every store draws its hits and flops from the same spread. How styles age does differ by store |
| Late, split and cancelled deliveries | 25% late by 1 to 28 days, 20% in two parts, 5% of last parts cancelled | How long goods take is most of a reorder decision. The "trouble" of a supplier comes on top and differs: 25% to 47% of orders are late |
| When an owner marks down | After 60 days without a sale, kept until the stock is gone | A model can learn "60 days" instead of learning when to mark down |
| How the owner looks at sales | The last 28 days | Every owner has the same memory. Past orders then give the past away in one way only |
| How often there is a campaign decision | Every 28 days | A beat that is the same in all stores |
| Trends | In the half of stores that have them: every 14 days, one of eight groups, with one set of factors | The same beat and size of a trend everywhere |
| Shocks and closed days | 2.5% of days with 0.1, 2 or 6 times the visits, 0.8% closed | Every store is equally unlucky |
| Mistakes in receipts | 3% of deliveries, by 1 or 2 units | On or off per store, but never more or less often |
| Returns that can be sold again | 90% | The same quality of returns in shoes and in clothing |
| Time to pay suppliers | 30 days, except for cartons | Cash follows the same calendar everywhere |
| How much an owner orders | One formula: 1.3 times the wait, plus a margin of 1.3 times a square root | Past orders give demand away in one way only |
| The mood for cheap or dear goods | Every 91 days one of four values for a region | The same beat everywhere, also where trends are off |
| What owners do when an item is quiet | Counts after 28 days, with one definition of quiet | One habit for all owners |

## Random, but with few choices

Three or four values each. A model can learn that nothing lies between them: delivery times (7, 14 or 28 days), packs (1, 6 or 12), days between reviews (1, 3, 7 or 14), cash kept back (0%, 10% or 30%), markdown depth (0%, 15%, 25% or 40%), theft (three rates), evenings an owner skips (0%, 10% or 35%), the first buy (1, 2 or 4 packs), what a holiday or the weather does (four each), and a supplier's trouble (three levels). Packs are cut to suit a small store, so 2, 3 and 4 occur as well.

## Random over a whole range

Visits, how many visitors ask for something, the range per store, sizes and returns. Also these, where a store has them at all: seasons (two thirds of stores), busier or quieter weekends, taking something else (half) and the reaction to markdowns (half). Prices and costs vary by style and not by store.

## What we propose

1. **First the new collections and the owner who drops an item.** They change what a year in a store looks like, and may close a part of the largest gap.
2. **Draw the fixed numbers per store, or per supplier for deliveries,** behind one switch that is off by default. The first four rows matter most to us.
3. **Use a range and not a list** where the real thing is a number, such as days to deliver.
4. **How wide?** Until owners answer ([`OWNER-QUESTIONS.md`](OWNER-QUESTIONS.md)), wide enough that nobody would call the ends impossible, and marked as our assumption. None of it may come from the real test data.
5. **Keep the current values inside the ranges,** so that today's stores stay possible.

**What this cannot show:** whether more randomness makes a model better on a real store. Only a trained model on real data can show that. Too much of it has a price as well: stores that nobody would recognise.

## How we follow it

```
uv run python -m jambo_ml.simulate.realism.fixed --runs <run folder> ...
```

It lists every number that a run records and that has one value, or only a few, over all stores. In the first three runs with 27% flat weekends, eight recorded numbers have one value. **It reads the manifest only.** Most numbers of the table above are in the code and not in the manifest, so it cannot see them yet. When one of them is drawn per store, please record the draw under `resolved`. Then this list shows it, and the gate can get a row for it.

The third leak audit (`ml/docs/leak-audit-2026-12-28.md`) lists fourteen habits, found by attacking an export. Five are not in our lists above: the opening stock tells a store's demand level on day one, a supplier's credits always take the same number of days, a delivery in parts always has exactly two, trouble moves a supplier's whole fortnight by one number of days, and prices do not end in .99.
