# Where the data can falter

28 Dec 2026, 17:05 IST. For the founders and for whoever trains a model. It collects what the lanes have found and measures nothing new. The numbers are from the linked documents. **What a fault would do to a model is our reasoning. No model has been trained, so none of it is tested.**

Passing our checks means that the stores differ and that the leaks we look for stay within their margins. It does not mean that they are like real ones.

## Must be fixed before the final data

From runs without `fixed_costs` and `lost_shoppers`. With those two the gate has not been run on 1,000 stores yet.

| What is wrong | How it could mislead a model | State |
| --- | --- | --- |
| **Shelves fill up.** From day 85, when the opening range has arrived, the median store still grows to 1.36 times by the end of the year ([HABITS](HABITS.md)) | It learns that old stock never leaves. Then it says too little about clearing, or orders less than a healthy store needs | The wiring lane found the cause: new styles come and old ones hardly leave. The world lane builds the fix |
| **Four of 1,040 stores are broken,** all short of money. Two busy ones open with too little for their size, and two slow ones have too wide a range for their few shoppers. With rent and lost shoppers there are more ([GATE](GATE.md)) | Such histories teach that shoppers are always turned away. They are few | The fix, `level_shelves`, is built (`shaurya/world`) and not wired. We measure it after that |
| **Very quiet stores have their range cut by a limit:** 73 of the 195 that expect under 30 requests a week ([GATE](GATE.md)) | The smallest shops look more alike than they should, and small independents are who Jambo is for | With the world lane |

## Known gaps, decided by both founders

Decided on 28 Dec 2026. Shaurya wrote it on issue #1 at 17:13, and at 17:39 passed on that Ishnoor agrees. **Two are built, and four are accepted for the first dataset and named in the data card.**

| What is wrong | How it could mislead a model | State |
| --- | --- | --- |
| **An item sells 1.9 times as often as in the 40 real stores,** and 24 of 128 stores are inside the real range of weeks without a sale. Before the wider shops it was 11.4 times ([HABITS](HABITS.md)) | Items that sell often are easier to forecast. Our own test then looks better than the real one | **Accepted.** Much better. The 40 stores are one chain, so we do not steer by them |
| **No owner cancels a late order** (only suppliers cancel), and 7% of boxes come over 30 days late ([OWNER-ANSWERS](OWNER-ANSWERS.md)) | It trusts that what is ordered will come | **Built,** not wired (`late_patience`) |
| **Nobody waits for their size,** and in half of the stores nobody takes another shoe | It reads every empty shelf as a sale lost, or as one that moved to another shoe, never as one that comes later | **Accepted.** Asked for |
| **Inside one shop all shoppers follow one rule.** No bargain hunters beside loyal customers | It may read a markdown wrongly: who came for the price, and who would have paid in full | **Built,** with people who try a shoe on and buy it online. `shopper_types` is not wired yet |
| **Every sale is of one item for itself.** No shoes and socks together | It cannot learn what sells together | **Accepted.** `baskets` has a written proposal, nothing is built, and it waits for Shaurya's session |
| **Habits are drawn apart from each other.** There is no careful or careless owner as a type | Real habits come in bundles. Ours hold mixtures that hardly exist, and too few of the usual ones | **Accepted.** Nobody has it |

## Traps in how a model is judged

1. **The daily score measures luck more than skill** (audit, T1). With the thirteen settings of that time a perfect forecast beat a rule of one line by only 6% to 12%. The daily score is not measured with the newest settings. The four-week score was added for this. **With the newest settings pure luck alone misses 39% to 49% of a size's four weeks, and the best simple rule 66% to 80%** (audit, A-LUCK, four seeds, without `lost_shoppers`). A model can only win what lies between. Read both scores.
2. **The share missed of those who came hides damage** when let-down shoppers stay away: 14.1% without and 14.2% with, and 17.1% when those kept at home count ([HABITS](HABITS.md)). Compare sales, or count them.
3. **The first 13 weeks are a start-up period,** with 23.3% missed against 14.1% over the whole run (without rent, wages and lost shoppers). Leave them out of training, or say what they are.
4. **Stores that close** end early. Leaving them out makes every rule look safer than it is.
5. **Averages hide small shops.** The busiest quarter of 128 stores has 71% of the requests (counted once). Give each result for quiet, middle and busy stores.
6. **A secret can leak from the records.** Payments are inside their margin on four seeds, now that the honest guess reads the bill (audit lane). Second choices are not settled. **A seed can be found by trying, so the final seeds have to be large and random** (audit, S1). The checks have to be run again on the final data.
7. **Two runs of one seed give the answers away.** Under two buying rules they name 31% to 38% of the shoppers who left with nothing, and 97% to 99% of the names are right (audit, 28 Dec 17:39). Never train on such a pair. `exports_that_share_a_seed` can refuse it, and nothing calls it yet, so the loader should.

## What no check of ours can find

- **What nobody thought of.** Nearly all ranges are the builders' assumptions. A thing that no one drew is missing from every store, and all our checks pass.
- **Whether the ranges are right.** One owner has answered, and one shop gives no range.
- **How it does on independents.** The 40 real stores are one chain. Only the blind test and the pilot stores can say.

## What the final quality check should do

1. The gate on 1,000 or more stores for each seed 42, 7, 11 and 23, and on the seeds that are trained on.
2. All leak checks on that same data, not on an earlier version.
3. The comparison with the 40 stores once more, as a report.
4. Every range and option against the owners' answers: can our stores do it at all?
5. This page again: each must-fix row fixed, and any new row fixed or accepted by both founders in writing.
6. Simple rules scored before any model, so that a good number means something.

**For the first model:** hold back whole stores and whole seeds, and one kind of store that training never sees, such as very quiet shops. If it fails there, it will fail on a real shop that is unlike ours.
