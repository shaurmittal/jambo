# What a shop keeps of the requests it could not meet

Without this an owner learns of a missed request in one case only: the record said there was a unit and the shelf had none (`found_empty_on`). Somebody who asks for a size that the record says is gone is told no, and nothing of it reaches anybody. Three audits found this (register issues RB-014 and RB-015, Agent 2's N-3, Agent 3's "the owner hears nothing").

A real shop is between hearing nothing and hearing everything. This setting puts it there, and says plainly how little of the range is measured.

**The settings are `owner_hears` and `request_books`, both off by default.** The code is `world/hearing.py`. The runtime's part is `StoreRun._hear` in `core/store_run.py`.

## How it works

- **Only a wish that was said aloud can be heard.** A shopper who asks for a size and does not leave with it was heard by whoever served them. That is also so when they took another size instead. Who saw that their shoe was not on the wall and left, or took another without a word, is heard by nobody (`on_the_wall`).
- **Told.** The owner comes to know of a part of these requests, because they stood there or were told later. Nothing is written. The owner has it in mind for one to four weeks and then forgets it.
- **Written.** A few shops keep a book: a want list, a missed-sale sheet beside the till. A small part of the requests is written into it, with the day and the item. That is the observed table `request_notes`. The owner reads their own book, so what is written counts for as long as they look back.
- **A busy day keeps less.** On a day with more requests than the shop's usual one, both shares fall. A quiet day adds nothing: nobody hears more than what was said.
- **The owner acts on what comes up again.** One to three requests for the same size have to be in mind before they count. Then the owner treats them as sales that were lost, but only where that says more than the sales do. The pace over the days in stock already makes up for an empty shelf, and adding requests to it would count the same people twice. So the owner takes the higher of two paces: sales over the days in stock, or sales and requests over all the days.

## The numbers, and where each comes from

Classes are those of `docs/realism-rebuild/evidence/README.md`. "Our assumption" means no source has the number.

| What | Range | Class | Why this range |
| --- | --- | --- | --- |
| Shops that keep a book (`KEEPS_A_BOOK`) | 15 of 100 | measured-adjacent | Of about 150 motorcycle dealers, 14 in 100 logged one lost sale or more for every 100 counter invoices, in a trade whose software has a button for it (R7-020, read second-hand, 2007). Shoe shops have no such button. 33 episodes of a podcast for independent shoe shop owners never mention writing requests down (R7-031). A trade deck for outdoor shops teaches the list (R3-108), so some do |
| Of what was said and missed, how much a shop with a book writes (`WRITES`) | 3 to 30 of 100, half of the shops under 10 | retailer-estimate | Untrained car parts counters logged about a fifth of what their trainer expects (R7-021). The trade body calls steady logging one of its hardest problems and names forgetting and workload (R7-022, R7-023) |
| Of the rest, how much the owner comes to know (`TELLS`) | 10 to 80 of 100, most often 40 | our assumption | Nobody has measured it. An owner who serves most shoppers hears most. One with staff on the floor hears what they pass on. The range is wide on purpose |
| How much a busy day takes away (`BUSY_POWER`) | Twice as busy keeps 35 to 71 of 100 of the usual share | our assumption | Workload is the reason the trade gives for not logging (R7-022). The size is ours |
| How long the owner has in mind what was only said (`REMEMBERS_DAYS`) | 7 to 28 days | our assumption | |
| Requests for one size before they count (`ACTS_FROM`) | 1 to 3 | anecdote | One toy-shop owner's rule is three requests in a week or two, **for goods the shop does not carry at all** (R7-025). Nothing was found about a missing size of a shoe the shop does carry, which is what this number is used for. Parts software waits for demand in two or three different months (R7-026) |

**What a busy day is:** the day's number of requests over the mean of the shop's last 28 open days. It is a stand-in. The staff package of the rebuild (WP-05) is to replace it with requests for each person on the floor.

## What the runtime does

1. **`WorldOptions.owner_hears`**, off by default. `resolved["owner_hears"]` holds what the shop drew. `request_books` replaces the share of shops with a book: 1 gives every shop one, to ask what a book is worth where there is one. A shop that has a book at a small share has the same book at every larger one.
2. **After each wish is answered** (`StoreRun._hear`): when the first choice was not what they left with, the shop's ears are asked once. "written" adds a line to `request_notes` and a hidden row. "told" adds a hidden row only. Both reach the owner's view (`Visible.heard_units`).
3. **The owner's own plan** (`WorldBackOffice._decide`) goes by `Snapshot.with_what_was_heard`: under the owner's own rule, and with `advice_adoption` in the plan of their own that advice is set against. The lines go to the world's whole buying policy, so with `first_buys_by_sales` a first buy can move too. Counts and markdowns can as well, where they go by how fast an item sells.
4. **Dice:** `hearing-v1/` for the shop, `heard-v1/` for each request. A request meets the same luck in every run.
5. **A line of the book has the day and the item.** Its time is the close of that day and its name is its own number, so nothing in it says who asked or when in the day.
6. **Tables:** observed `request_notes` and hidden `heard_requests`, each with a file only in a run that has a row. **No export has `request_notes`** until the founders decide whether a model may read it.

Hearing changes what the shop knows and nothing that happens in it. Under a buying rule that does not read it, every sale, order and posting is the same row with the same number. A test holds that.

## Three assistants to compare, and one that is not real

`buying_rule` has three new values. All keep six weeks of stock and differ only in the pace they believe.

| Rule | What it reads | What it stands for |
| --- | --- | --- |
| `assist_sales` | Sales, over the days the record said there was stock | An assistant that has the till and nothing else |
| `assist_requests` | The same, and the shop's book of missed requests | The same assistant in a shop that keeps a book, however thin |
| `assist_truth` | What everybody truly came for | **A diagnostic. No shop, owner or product can know this.** It says what a perfect log would be worth at most |

Under `assist_truth` the scenario says `knows_every_wish`, and the owner's view answers `wanted_units`. In every other run that question raises an error.

## What it does not do

- **Nobody asks for what the shop does not carry.** A real book is mostly that: a brand, a width, a colour the shop never had. Shoppers here only want what is in the shop's catalog.
- **A note is always right.** No wrong size, no "the brown boot" without a size.
- **Staff do not differ.** One share for the shop, whoever is on the floor.
- **A book does not fade or start.** A shop that keeps one keeps it all run long, at one share.
- **The owner does not tell a request from a sale that would have happened.** Some who ask would not have bought. Here a spoken first choice is somebody who wanted it at that price.

## What would settle the open numbers

A two-week tick sheet in one shop: asked, had it, offered something else, bought, left, written down, owner told. That gives `TELLS` and `WRITES` for one shop. Five shops would give a range.
