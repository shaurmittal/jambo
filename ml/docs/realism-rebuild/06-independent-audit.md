# An audit of the rebuild by somebody who built none of it

Dec 31, 2026. The brief asks that the rebuilt simulator be audited again before anybody calls it done. An agent that had built no part of it was told to break it: find a silly plan that wins, a leak, a double charge, a claim the code cannot carry, a test that tests nothing. It could change no file. This is its report, shortened, and what was done about each finding.

**Its verdict:** the cash books are sound and the crudest pumps are closed, so the simulator can be used to find bugs and to compare mechanisms. **No result about advisers, request logs, markdowns or price levels can be trusted today.** The trust rule, the rule that reads the request book, the missing competition between shoes and what the scorecard left out each move the answer by as much as the effects that were reported.

## What it looked at, and how

- **A** is `shaurya/realism-rebuild` at `4dcc665`. **C** is `shaurya/port-green` at `54e5fd4` (the hand-over patches on the agreed base). **P** is `shaurya/port-price` at `f541506`.
- "Run" means run by the auditor in memory: seed 42, shops 0 to 3, 240 days, unless it says otherwise. Money is each shop's change as a share of that shop's control takings. **Four shops on one seed show a mechanism, not a size.**
- "Rule count" is 2,000 drawn shops, the first wish only, no run.
- Its scripts are on the Mac that ran it, in a scratch folder, and are not in the repository.

## Findings, worst first

| # | Where | What is wrong | How it is known | State on Dec 31 |
| --- | --- | --- | --- | --- |
| 1 | C, `adviser.py` `Listener.looks_back` | **The mended trust rule rewards the wrong adviser.** A sale of that size in the 35 days after the order is a success, whether the ordered units had arrived or 40 were on the shelf already. A useful refill is for an empty size, which cannot sell until the box comes. An adviser that adds a pack of what is overstocked always "succeeds". Trust of the real adviser fell to 0.05 to 0.20 in 4 shops of 4, and of a silly one rose to 0.65 to 0.95 while it cost the shop up to 11.8% | Run | **Open. The first mend (`561dce6`) did not mend it.** Being rebuilt on `shaurya/port-adviser-2` (N-70) |
| 2 | A, `assist_requests` | **"The request book added nothing" is a property of the rule, not of the world.** The rule takes the higher of two paces, so even a book with every spoken miss in it adds nothing. The same thin notes, each line divided by the shop's writing share, got most of what the diagnostic gets (+0.6, +10.9, 0.0, +0.6 at 26 weeks) | Run. Its scaled rule used the hidden writing share | **Claim withdrawn. Rule rebuilt** (`78dcb4e`, N-68): the share written is worked out from the shop's own records. Not measured yet |
| 3 | A, the missed-demand table | **"Knowing every wish is worth 2.6%" mostly measures a fault in the till-only rule.** The one-line rule, which reads no requests, earns +4.5% where the diagnostic earns +5.0%. Against the best till-only rule the gap is 0.5 points. 2.6 is a difference of two medians, not a median of paired differences. "It does not sell more" contradicts the table. And the diagnostic is no upper bound: second wishes that nobody speaks never reach it | Read in the table and the code | **Claim withdrawn. Till rule rebuilt** in the same commit (N-68). Not measured yet |
| 4 | A and P, `choice.py` | **No shoe ever takes a sale from another.** The chance to buy is scaled by the same sum that shares out the choice. With 10 of 21 styles at 40% off, asks for those rose 178% and asks for the full-price rest moved by 0.00% | Run on A | **Built, not validated** (`d9b9c48` on A, `shaurya/port-price-2` on the base, N-65). The share that is new is our assumption |
| 5 | P, `goods.py` `asked_factor` | **A sale sign that never comes down is a money pump.** The bargain is worked out against the full tag for ever. "5% off for ever" earns more gross profit in 95 shops of 100 by the rule alone | Rule count, and a run with the function patched | Open. Reported to the lane that owns the rule |
| 6 | A and C, `scorecard.py` | **Card fees are in none of the four results.** Everything from "bank" was taken for financing. Fees are billed as `bank/cards` and are 1.0 to 3.3% of takings: the size of the effects reported | Run | **Mended** (`9bcb686`, and `shaurya/port-scorecard-2` on the base, N-63). A test adds the bills up from the file |
| 7 | A and C, the scorecard and `compare.py` | **A bankrupt shop can score better than a healthy one.** With ten times the stock a shop that closed on Mar 10 scores +4.1% at cost | Run | **Mended** in the same commit (N-64) |
| 8 | A, `adoption.py` | **An owner who "follows half the advice" follows 98% of it within a week.** New dice every evening, and the rule repeats what was not taken | Run on the functions | **Built, not validated** (`c3fa81d`, N-66). Mending it showed a second form of the same fault, also built (N-67) |
| 9 | A, `returns_as_measured` | **It does not give the measured rate.** The older fit rule and the returner types come on top: a shop drawn at 4.3% returns 7.2%. A final-sale shop returns nothing and its manifest says 4.9% | Run | Open. The base branch has a return rule of its own, and this one is not moved over |
| 10 | A and C, `export.py` | **A diagnostic run exports like any other,** with every wish inside its purchase orders (and on C inside `advice_given` and `request_notes`) | Run | **Mended on A** (`78dcb4e`, N-69). On the base it is part of `shaurya/port-adviser-2` |
| 11 | C, `assembly_back_office.py` | **The "sales only" adviser is fed what the owner heard** (its list differed on 16% and 5% of evenings in two shops). And the `all-requests` arm also gives the owner perfect ears, so it mixes a better adviser with a better-informed owner | Run and read | Being mended on `shaurya/port-adviser-2` (N-71) |
| 12 | A and P | **Which price is right is a drawn constant with no tie to the shop's margin.** On A a 10% cut earns more in 55 shops of 100 by the rule alone, and the paper printed only the rises. An owner could find out which kind of shop they have only by a deliberate test of 5 to 67 weeks | Rule count and arithmetic | Open. Said in the paper now |
| 13 | A, `_hear` | **One miss is often heard and also sold:** 12 to 65% of the lines heard were shoppers who then bought a substitute | Run | Kept. A real want book has this too. Said in the paper |

## Papers against their sources

About 35 cited ids were checked. Most are fair. These were not, and each was corrected in its paper on Dec 31, 2026 (`d9b9c48`):

- **R7-001:** the 61% and 46% are of country managers, not store managers.
- **R7-004:** an average stayed below 70% after one intervention. It is no ceiling.
- **R2-020:** 5% of sales returned is the middle firm, brands included. The same source gives 7% for independent shops with many brands, which is this population.
- **R6-073 and R6-077:** "gained 4 to 6%" joined a measured 6% of clearance revenue with a modelled 4%.
- **R6-023:** 20% of sales, in a simulated study. Not 20% of shoppers.
- **R7-025:** the three-requests habit is about goods a shop did not carry, not a missing size.

## Tests that test nothing

The auditor broke copies of A's code and ran four test files against them.

- **The scorecard without rent and wages:** all five of its tests pass. They restate the formula and check only the cash. **Mended:** a new test adds the bills up from the file, and was seen to fail with card fees left out.
- **Markdowns that never reach the shoppers:** all pass.
- **A diagnostic that counts every wish three times:** all pass. **Mended:** a new test counts what the rule is told against the hidden first wishes.
- Caught: throwing away every advised refill.

## What held up

- **The books explain the bank to the cent** in every run it made, with stock times 0, 3 and 10 on A, and on C with nine rebuild settings, an adviser, and bought stock times 0.3 and 3.
- **Opening with no stock loses in 4 shops of 4.**
- **Absurdly high prices, and a tag put up and cut back, win nothing** by either price rule. A sign with next to nothing off moves nobody on P.
- **`as_sales` no longer inflates the pace.**
- **The diagnostic's numbers cannot be reached** unless the diagnostic rule is on. The lines of A's request book carry no visitor and no clock time. Hidden draws stay in the private manifest.
- **Known and still true:** never marking down wins in 4 of 4.

## What it did not get to

No whole-shop run of 100% off, or of a book stuffed on one busy day. The price pump was not run with staff and stock costs on. Not every pair of settings. The tests of C and P were read and not broken. One seed throughout.
