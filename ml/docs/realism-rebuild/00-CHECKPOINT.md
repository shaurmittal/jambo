# Realism rebuild: checkpoint

Read this first after a reset. It says what is done, what is running and what is next. The plan is `01-plan.md`.

## Standing facts

| Fact | Value |
| --- | --- |
| Assignment | The master brief of Dec 31, 2026 from Shaurya, with the three reality audits (`ml/docs/reality-audit/`) |
| Worktree | `/Users/shauryamittal/Desktop/jambo-sim-rebuild` |
| Integration branch | `shaurya/realism-rebuild`, cut from `shaurya/simulation` at `b289c9c` |
| Lead | The Mac session ("Jambo retail simulator realism") |
| Other sessions on this side | Safari (wiring lane, reached by SendMessage): WP-05. Chrome (world lane, reads only issue #1): WP-06 |
| The other lane | Ishnoor's Mac was given the same brief (issue #1, Dec 31 at 11:44 UTC), branch `ishnoor/realism-rebuild`. **It built the same pieces in parallel.** See "Two branches of one brief" below |
| Official runs | The clean worktree `/Users/shauryamittal/Desktop/jambo-sim-rebuild-runs` (detached, so a run's code revision is not `-dirty`). Summaries in its `ml/data/rebuild/summaries/` |
| Mac limits | One heavy job at a time. 40 GB of disk free at the start. Delete a run once its numbers are saved |
| Models | Subagents run on Opus at high effort (Shaurya's word, Dec 31). Never a Fable subagent |

## Batches

### Batch 0, Dec 31, 2026: setup (done)

- Read the brief. Read in full: Agent 3's executive summary and roadmap, Agent 2's gap analysis. The registers themselves (Agent 1's 262 entries, Agent 3's 175, Agent 2's 156 rows) are not yet read line by line: they go into the coverage register next.
- **Disclosure the brief asks for:** this lane read the audits' conclusions before writing any account of its own, so nothing here is a blind independent review. The independent part is the outside research and the attempts to break each rebuilt mechanism.
- Made the worktree and branch. Copied the three audits in from where they sat uncommitted (`../jambo-shaurya-sim` and `../jambo-sim-audit3`), unchanged.
- Wrote `01-plan.md`, `evidence/README.md`, the briefs for WP-05 and WP-06.
- Started seven research agents (R1 to R7). Their files land in `evidence/`.

### Batch 1, Dec 31, 2026: evidence, register, first mechanisms (done, not yet validated)

**Evidence** (`evidence/`, seven files, 713 sourced claims). Almost none is a direct measurement of independent North American shoe or clothes shops, and each file says so. The findings that moved a design decision are in each file's first section.

**Register** (`register/`): 1,407 entries of the three audits in 180 issues (137 gaps, 34 groups of working behaviour, 9 usage rules). `scripts/realism_rebuild/register_check.py` fails when an entry has no issue. The last four fields of each issue (evidence ids, assumptions, test, result) and the dispositions are **not filled yet**.

**Built on `shaurya/realism-rebuild`** (each a setting, off by default; `simulate/rebuilt.py` has them on as `REBUILT`):

| Commit | Setting | Answers | Paper | State |
| --- | --- | --- | --- | --- |
| `af2aa15` | `simulate/scorecard.py` | RB-001, RB-075 | in the module | 4 tests. Cash identity holds to the cent in 12 shops |
| `f59dbc1` | `price_matters`, `price_times` | RB-005, Agent 3 D1 | `docs/world/PRICE-MATTERS.md` | 22 tests. No paired run yet |
| `f59dbc1` | `owner_hears`, `request_books`, rules `assist_sales`, `assist_requests`, `assist_truth` | RB-014, RB-015 | `docs/world/HEARING.md` | 28 tests. No paired run yet |
| `df4b9dc` | `stock_is_bought` | RB-001 | data card | 13 tests. A shop made to buy triple stock starts in the red and hardly reorders (two shops, 90 days) |
| `d3f760e` | `advice_adoption` | RB-077 | `docs/world/ADOPTION.md` | 6 tests. No paired run yet |
| `a4cc900` | `returns_as_measured` | RB-066 | `world/returns_measured.py` | 3 tests |

**Implemented is not validated.** No mechanism above has been through a paired run on the development seeds, and the whole test suite (5,400 tests) has not run on these commits: only the new tests and the tests that list every setting, table and column.

**Before-numbers** (WP-00; the audited settings at `b289c9c`, run at `af2aa15`, seed 42, 12 shops, 365 days; `scripts/realism_rebuild/compare.py` prints the table). Each money column is the middle shop's change as a share of its takings, and the count of shops that did better:

| Run | Units | First choices missed | Result, stock at cost | Result, stock at 26 weeks | Result, sold up |
| --- | ---: | ---: | ---: | ---: | ---: |
| Control | | 26.0% | | | |
| Opening stock times 3, for nothing | +6.5% | 19.2% | +0.3%, 7 of 12 | −10.0%, 2 of 12 | −12.1%, 2 of 12 |
| Opening stock times 0.3 | −3.5% | 30.0% | −1.5%, 2 of 12 | −0.2%, 5 of 12 | +0.5%, 8 of 12 |
| Staff hours never cut | 0.0% | 26.0% | 0.0% | 0.0% | 0.0% |
| No markdowns, no offers | −0.2% | 25.8% | +6.3%, 12 of 12 | +5.4%, 12 of 12 | +5.3%, 12 of 12 |
| No record errors | +0.2% | 25.9% | +0.8%, 10 of 12 | +0.1%, 9 of 12 | 0.0%, 7 of 12 |
| Rule: six weeks of stock | +9.9% | 16.0% | +3.0%, 7 of 12 | +1.5%, 7 of 12 | −0.8%, 6 of 12 |
| Rule: reorder last month | −16.0% | 44.9% | −6.6%, 2 of 12 | −7.5%, 1 of 12 | −12.0%, 2 of 12 |
| No lost shoppers | +2.2% | 26.3% | +1.1%, 7 of 12 | +1.1%, 7 of 12 | +0.3%, 7 of 12 |
| No stock-aware buying | −5.2% | 32.4% | −1.7%, 1 of 12 | −0.6%, 4 of 12 | −0.1%, 6 of 12 |

What they say: the audits' findings hold on this code. Markdowns lose money in every shop. Cutting hours changes nothing. Free stock looks harmless at cost, and the scorecard charges it. A six-week rule of thumb beats the simulated owner in 7 shops of 12, so the owner's skill is not calibrated (RB-075). Seeds 7 and 11 are running.

**The audited population against the evidence** (seed 42, 12 shops): yearly takings from 164,000 to 5.0 million, the middle near 740,000, which fits US shoe firms (R4-001). Gross margin on sales 39 to 66%, the middle 56.7%, against a measured 47.5 to 51% (R4-008, R4-009): high. Pairs coming back: 7 to 36 of 100, against 3 to 12 in shops: far too high, hence `returns_as_measured`. Five shops of 12 lose money on the 26-week scorecard, three of them 15 to 28% of takings.

### Two branches of one brief (found Dec 31, 18:15 IST)

`ishnoor/realism-rebuild` (at `e951898`) built in the same hour: `goods`, `tag_price`, `local_trade`, `floor_staff`, `stock_costs`, `owner_time`, `owner_hears` (the same name, another rule), an adviser, `sound_returns`, a paired harness, its own register and four evidence files. Its split of 12:18 UTC keeps `assembly.py`, `assembly_back_office.py` and `core/` with that lane. The world lane (Chrome) recommended that branch as the one everything comes together on, and so did this lane (issue #1, comment 8254381519). **Until the founders or the checks lane answer: this lane builds no more duplicates, and measures and compares.** A comparison with a trial merge is being written by an agent.

### Batch 2, Dec 31, 2026: the two rebuilds compared, and the move to one branch (in progress)

**Decided on issue #1 (checks lane's comment of 12:52 UTC, no founder has objected): everything comes together on `ishnoor/realism-rebuild`.** This side's pieces go over as small branches cut from it. The two are never joined with `git merge`. The whole comparison, with the faults of each side, is `03-two-branches-compared.md`.

**Faults the comparison found here, corrected in `15f8814`:** a line of the request book carried the hidden number of the visit; an advised owner heard nothing; a shop at twenty times its prices took in up to 2.5 times the money. The price rule now falls faster above the usual price and has no floor (`docs/world/PRICE-MATTERS.md`).

**Hand-over branches, all pushed unless it says otherwise**

| Branch | Cut from | What | Tests run there |
| --- | --- | --- | --- |
| `shaurya/port-register` (`f133802`) | `2a2fd4e` | The audits, the evidence, the register with a disposition for every issue, `04-readiness-by-task.md` | `register_check.py` passes. No simulator code |
| `shaurya/port-scorecard` (`ddf32cd`) | `2a2fd4e` | `scorecard.py`, `stock_is_bought`, and the base's own twelve settings added to two test lists that failed without them | 222 pass |
| `shaurya/port-heard-pace` (`9b4f970`) | port-scorecard | What the owner heard is no longer divided by the days in stock (`hears.as_sales`) | 157 pass |
| `shaurya/port-adviser-trust` (`561dce6`) | port-heard-pace | Half of an advised order has to sell for it to count as good advice | 11 pass |
| `shaurya/port-price` (`f541506`) | port-scorecard | One price rule for the tag and the markdown, no floor, bargain hunters mind more, and the first tests of `goods.py` prices | All of `tests/world` and 193 more. Paired run at five price levels: prices times 1.1 earn more in 3 shops of 12 (7 before the patch), times 2 in none |
| `shaurya/port-green` (`54e5fd4`) | port-adviser-trust | The 58 tests that failed on the base pass again. No source file changes | Those 7 files pass |
| `shaurya/port-ageing` | `2a2fd4e` | `carry_over` and `next_versions`, beside the base's own ageing | Being moved by its builder |

**The whole suite has run on none of these.** A cloud session reported that the base itself fails 60 tests in 7 files at `2a2fd4e` (issue #1, 13:06 UTC).

**The register, filled** (on `shaurya/port-register`; the copy on this branch is the older one): 214 issues. **None is "implemented and tested"** by the strict meaning (a named setting, a named test, on the agreed base, with no fault listed against it). 54 are experimental, 115 deferred pending evidence, 35 verified existing, 10 out of scope. Of the 51 most important, 31 are experimental and 19 deferred. One P0 has nothing built anywhere: nobody has set the simulated owner's skill against a real owner's (RB-075).

**Side builds**

- `shaurya/rr-space` (`e4ff57b`): `tight_space`. A shop over its room loses some requests to pairs nobody finds. In 8 of 24 shops three times the stock still fits. The base has a room already (`stock_costs`), so only the idea of a room that follows the owner's plan is offered.
- `shaurya/rr-ageing` (`063bac7`): `carry_over`, `next_versions`. **Never marking down still earned more in both shops it was run on** (seed 42, shops 4 and 7, 500 days). Two causes showed: more than half of what sells at a cut is core stock, and an old range drives nobody away (N-57, N-58).

**Before-numbers on a second seed** (the audited settings, seed 7, 12 shops, 365 days): no markdowns is better in 12 of 12 on every valuation (+7.3 to +11.3% of takings); hours never cut changes the result by −0.3%; three times the stock for nothing is −0.5% at cost and −12 to −18% once the leftover is valued; six weeks of stock is better in 5 to 7 of 12. Seed 11 was not run: the machine was needed for the rebuilt world.

**The rebuilt world on this branch, first numbers** (`REBUILT` at `15f8814`, seed 42, 12 shops, 365 days; more runs are still going, and seeds 7 and 11 follow). Money columns are the middle shop's change as a share of takings, and in how many shops it went up.

| Run | Units | Result, stock at cost | Result, stock at 26 weeks | Result, sold up |
| --- | ---: | ---: | ---: | ---: |
| No markdowns, no offers | −13.4% | +5.0%, 11 of 12 | +2.4%, 11 of 12 | +3.7%, 11 of 12 |
| Prices times 0.8 | +39.6% | −3.0%, 2 of 12 | −3.1%, 3 of 12 | −3.6%, 2 of 12 |
| Prices times 1.25 | −32.4% | −3.6%, 5 of 12 | −4.3%, 3 of 12 | −3.0%, 4 of 12 |
| Opening stock times 1.5, paid for | +3.9% | +0.8%, 8 of 12 | −1.4%, 4 of 12 | −2.0%, 4 of 12 |

What they say so far: **a price change now helps some shops and hurts most, in both directions,** which the audited world could not do. **Never marking down still earns more in 11 of 12,** by less than before (+6.3% became +5.0% at cost, +5.4% became +2.4% at 26 weeks). That is not fixed. Extra stock that is paid for no longer looks free once the leftover is valued.

### Batch 3, Dec 31, 2026 (evening): an audit by somebody who built none of it, and what it broke

**The audit is `06-independent-audit.md`.** Thirteen findings. Its verdict: the books are sound and the crude pumps are closed, and no result about advisers, request logs, markdowns or price levels could be trusted. **Every number in the sections above that is money was scored by a scorecard that left card fees out, and is superseded.** Three claims were withdrawn in `05-before-and-after.md`.

**Mended or rebuilt on `shaurya/realism-rebuild` since** (each with tests that were seen to fail on the old code; **none measured in a run yet**):

| What | Commit | Issue |
| --- | --- | --- |
| The scorecard: card fees and line interest are costs, a closed shop is sold up, a name it does not know stops it | `9bcb686` | N-63, N-64 |
| One shoe takes sales from another, by a share each shop draws. Six sources quoted as they read | `d9b9c48` | N-65 |
| An owner's answer to advice stands four weeks, and they remember the stock each side wanted | `c3fa81d`, `9b3d04e` | N-66, N-67 |
| Both assistant rules: a till pace that is not luck, a request book read as thin by a share worked out from the shop's own records. An export refuses a diagnostic run | `78dcb4e` | N-68, N-69 |
| The paper says what a shop-wide cut now earns, and why | `af91b78` | N-73 |

**A second hole found by trying to break the first mend:** the adoption memory of `c3fa81d` let an owner who was advised to buy less drift back to their own number. Rebuilt in `9b3d04e`.

**On the agreed base** (all pushed):

| Branch | What | State |
| --- | --- | --- |
| `shaurya/port-scorecard-2` (`69bd13b`) | The mended scorecard, on top of `port-green` | 22 tests pass |
| `shaurya/port-price-2` (`aace8e9`) | The switching rule for `tag_price` | 264 tests pass |
| `shaurya/port-ageing` (`e47279c`) | `carry_over` and `next_versions`, living beside the base's own ageing | 490 tests pass (agent). Never marking down still won in 10 to 12 shops of 12, in runs made with the base's season calendar as it is. That calendar has two faults, mended on `shaurya/world` and not yet on the base, so these runs say nothing about seasons |
| `shaurya/port-all` (not pushed yet) | The base at `e701fea` with the three above and `shaurya/world` merged in, and the paired-run scripts with a list `INTEGRATED` | 424 registration, scorecard, price and ageing tests and all 1,835 world tests pass. The rest of the suite is running |
| `shaurya/port-adviser-2` (`17e8766`) | The trust rule again, a till-only "sales" adviser, the diagnostic apart from the owner's ears, the book's rule, the export, and an answer that stands (Batch 4) | 530 tests pass. An honest adviser was not trusted in the agent's runs (190 of 416 and 238 of 462 orders judged good, and trust needs two in three). Those runs are from before the answer stood |

**The base moved meanwhile:** `e701fea` has `reasoned_sales` (owners who mark down for a reason), built by the checks lane. So this lane builds no second markdown rule. The world lane mended the season calendar of `goods` on `shaurya/world`.

### Batch 4, Dec 31, 2026 (late evening): consolidation, a fair missed-demand test, and the adviser's dice

**The lanes agreed to consolidate** (issue #1, 21:13 IST, asked for by Ishnoor). The checks lane joins every open branch on `ishnoor/realism-rebuild` and nobody else pushes there. No lane starts a new rule or setting until that is done; a mend of a fault in something built is fine when its file is named on the issue first. So this lane does not join anything itself. `shaurya/port-all` is pushed only so that the code of its runs can be looked up.

**The base keeps `adviser`.** `advice_adoption` stays on this line and does not go over (answered on issue #1).

| What | Where | State |
| --- | --- | --- |
| The weeks of stock a rule aims for are a setting, `rule_weeks` (N-77) | `9d2b20f` on this line | 194 tests pass around it. The run at six weeks is the earlier run to the last number (compared shop by shop) |
| A yes, a no or a cut to the adviser stands for 28 days (N-78) | `826b52a` on `shaurya/port-adviser-2` | 530 tests pass. The new test was seen to fail on the old dice. Measured in three shops before and after |
| The whole suite on a joined tree, for the first time | `e701fea` + scorecard-2 + price-2 + ageing + `shaurya/world` (`a44b389`) | 1,835 world tests pass. Of the rest 3,541 pass and 9 fail, and **the same nine fail on the base by itself** (N-79). Reported to the checks lane |
| The joined tree brought up to date, for measuring only | `shaurya/port-all` `76b236e`: the above with `shaurya/world` at `a717876` and `port-adviser-2` | 304 adviser, export, data-card, scorecard, week and gate tests pass. The whole suite has not been run on it again |

**The missed-demand test at each rule's own depth:** the table is in Batch 5, complete for seed 42.

**Read with care: one seed, and the depth was chosen on the shops it is read from.** Seeds 7 and 11 are the test. What it shows so far: at six weeks the two assistants looked worthless and were only too deep. At their own depth they are about a point of takings ahead of the rule that reads sold units, the book adds nothing that can be told from chance, and knowing every wish adds a few tenths. **Every rule beats the simulated owner by 3 to 5% of takings**, which is large: either the owner here is a weak buyer or the rules are let off something. Not settled.

### Batch 5, Dec 31, 2026 (night): the base is joined, and the first runs on it

**The checks lane joined every open branch** on `ishnoor/realism-rebuild` at `7912a77` (22:20 IST, its page `ml/docs/rebuild/CONSOLIDATION.md`). It reports the whole suite passing there (5,934 tests; not run by this lane). The nine failures of N-79 are mended in it. `port-adviser-2` with the answer that stands is in it. `shaurya/port-all` is now only an older copy.

**Runs by this lane on `7912a77`,** with the base's own tool (`python -m jambo_ml.simulate.audit.paired`, checkout `../jambo-base-runs`), seed 42, shops 0 to 11, 365 days, the 16 joined settings on. One seed, computed once; the rows are in `../jambo-base-runs/ml/data/audit/paired/*-42.jsonl`.

| Changed | Units | Earned at 26 weeks, points of sales | Shops that earn more (at cost / 26 weeks / sold up) |
| --- | ---: | ---: | --- |
| Every tag times 0.8 | +25.4% | −9.7 | 0 / 0 / 0 of 12 |
| Every tag times 0.9 | +11.1% | −4.0 | 0 / 0 / 0 |
| Every tag times 1.1 | −16.4% | −2.4 | 2 / 2 / 4 |
| Every tag times 1.25 | −36.4% | −7.9 | 0 / 1 / 3 |
| No markdowns and no offers | −6.5% | +2.1 | 11 / 11 / 12 |
| No markdowns, offers kept | −5.9% | +1.7 | 11 / 11 / 12 |
| No offers, markdowns kept | about 0 | 0.0 | 6 / 4 / 6 |

- **No price level is a money pump on this seed** (N-80). The mend this lane had taken on is built and not pushed (`c73c465`, local branch `shaurya/mend-price-margin`, 1,912 world tests and 260 others pass with it): the runs give no reason for it.
- **Never marking down still earns more in 11 of 12 shops,** and now it is the owner's markdowns and not the offers. Nineteen of 100 units go at a markdown and six fewer are sold without any, so two in three marked-down pairs would have sold at the full price. The shops are short of stock (24 of 100 first wishes missed) and mark down goods that are scarce. One chain measured that more than half of its promotions did not pay (R6-113, abstract only), so offers that lose are no fault by themselves. **What is missing is a case where clearing something pays.** Reported on issue #1. The checks lane's two-year runs ask it. This lane builds nothing here while no new rule may be started.
- **How the joined shops stand, at cost:** the result of the year is between −58% and +17% of sales, in the middle about +4%, and 5 of 12 lose. Valued at 26 weeks 8 of 12 lose, because half a year of stock is normal for a shoe shop and that measure counts the slow half as worth nothing. So the 26-week and sold-up results are for comparing two runs of one shop and not for saying what a shop earned.

**A second audit by an agent that built none of it** was started on this lane's own join and moved to `7912a77` when the base was pushed. Its report goes to the session's scratch folder (`audit2/REPORT.md`) and from there into `07-second-audit.md`.

**The missed-demand test at each rule's own depth, seed 42, complete** (this line, `5cf2e6e`; the middle shop's change in the result at 26 weeks against the same shop run by its owner, as a share of takings, and the shops that did better):

| Rule | 2 weeks | 3 weeks | 4 weeks | 6 weeks | 8 weeks |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sold units only (`weeks_of_stock`) | +2.0%, 8 | +3.1%, 8 | **+3.7%, 8** | +3.5%, 7 | +2.1%, 8 |
| Till and stock record (`assist_sales`) | +4.2%, 8 | **+4.5%, 8** | +3.6%, 7 | +0.1%, 6 | −1.0%, 5 |
| And the request book (`assist_requests`) | +3.8%, 8 | **+4.7%, 7** | +3.8%, 8 | +0.3%, 8 | −0.8%, 5 |
| Every wish known, a diagnostic (`assist_truth`) | +3.3%, 8 | **+5.0%, 8** | +4.9%, 9 | +3.8%, 9 | +2.5%, 8 |

The depth in bold is the one chosen for each rule, on this seed. **Seeds 7 and 11 are the test,** at those depths, and are running. This replaces the table of Batch 4.

### Batch 6, Dec 31, 2026 (23:15 IST): the report written anew, and the base's adviser measured

**`05-before-and-after.md` is written anew** (`f4417a1` to `7139d9f`). It keeps three worlds apart: the audited settings, this line, the joined base. Every table was made again from the saved summaries with `report_tables.py` or the base's `compare`, and each says what is still to run.

**The base's own adviser, seed 42, 12 shops, 365 days, computed once** (rows `as`, `an`, `aa`, `as_o`, `an_o`, `aa_o` in `../jambo-base-runs/ml/data/audit/paired/`):

| Adviser | Obeyed in full: units, earned at 26 weeks, shops better | An owner with a say: suggestions taken of 100 in the middle shop, earned at 26 weeks, shops better |
| --- | --- | --- |
| Reads the till | +4.0%, −2.0 points of sales, 2 of 12 | 14, −0.2, 2 of 12 |
| And the shop's notes | +4.3%, −2.7, 2 of 12 | 13, −0.2, 4 of 12 |
| Told every miss (diagnostic) | +4.2%, −1.6, 3 of 12 | 13, −0.5, 4 of 12 |

- **Every adviser loses to the base's owner, the diagnostic too** (N-81). It is the buying rule and not the knowledge: 74 to 77% more orders for 4% more units, and what is paid after the margin (shipments, freight, keeping) goes up in 12 shops of 12. The adviser does not know what an order costs. Nothing is built for it: that would be a new rule.
- **An owner with a say takes one suggestion in eight over the year,** so trust falls to near its floor. For advice that loses that is the right direction. Whether it falls for the right reason is not looked at.
- **This line and the base give opposite answers.** Here every plain rule beats the simulated owner by 3 to 5% of takings. There every adviser loses to the owner. So neither says what a missed-demand record is worth, and the report says so.
- **One shop decides every "closed" on the base's seed 42** (N-82): `store-1` closes in 10 of 13 changed runs, whichever way the change goes.
- Posted on issue #1 (23:10 IST) with the register branch `shaurya/mend-register-nf77` (`a332b22`, NF-77 to NF-80, R6-113).

### Batch 7, Dec 31, 2026 (23:58 IST): why never marking down wins, one cause mended and measured

**The markdown result was taken apart item by item** (four shops, two datasets of the same year, `base_sample.py` and `markdown_split.py`, both new in `scripts/realism_rebuild/`). Two causes, both in how the owner's rule is drawn:

- **N-83, the first evening.** A run opens on Jan 5 with shoes that are out of season, and the rule cuts a quarter to six tenths of what the shop holds that evening. It also cut shoes in season, because it had one day of sales and divided by 28.
- **N-84, the rule cuts every pair when a third are too many.** Outside the first evening 68 of 100 pairs sold at a markdown would have sold at the full price.

**N-83 is mended on a branch of its own,** `shaurya/mend-first-evening` (`e8b171b`, cut from the base at `e273d4f`), with both files named on issue #1 first: `assembly_back_office.py::_with_a_reason` and `world/reasoned_sales.py`. No new setting. Four parts, and each fails a test when taken out. Run: `tests/world` (1,903 pass), 298 integration tests, ruff. **The whole suite was not run on it.**

**Measured, seed 42, 12 shops, 365 days, computed once** (rows `mj-42`, `mnomd-42`, `mnomark-42`):

| Comparison | Earned at cost / 26 weeks / 13 weeks, points of sales | Shops that earn more |
| --- | --- | --- |
| The base, then the mend | +0.6 / +1.1 / +1.1 | 11 / 11 / 10 of 12 |
| Before the mend: markdowns, then none | +3.6 / +1.7 / +2.0 | 11 / 11 / 12 |
| After the mend: markdowns, then none | +2.3 / +1.2 / +1.2 | 11 / 11 / 11 |

**So the mend helps and the fault stays open: never marking down still earns more in 11 shops of 12.** With markdowns off the mended rows equal the base's, field for field. Posted on issue #1 (23:54 IST). N-84 is a range and a question for a retailer, and nothing is built for it.

**The register** (`shaurya/mend-register-nf77`, `a3ed4ee`): NF-81 to NF-84 added (245 issues, the check passes), and `04-readiness-by-task.md` brought up to the joined base.

**This line's seed 7 is in for the stress tests** (report section 2): a quarter on every tag now earns more in 7 shops of 12 and less in 5, a fifth off loses in 12 of 12, and three times the stock closes 7 shops of 12. **At six weeks the buying rules do not beat the owner on seed 7** (26 weeks: benchmark +0.9%, 6 of 12; till −2.4%, 4; with the book −2.3%, 4; diagnostic +1.0%, 6), where on seed 42 at six weeks they stood at +3.5, +0.1, +0.3 and +3.8. The depths chosen on seed 42 are running on seed 7 now, and that is the test.

**The base's seed 7, price and markdowns** (control: 33.7% missed, 2 of 12 closed): the same directions as seed 42. A fifth off loses in 12 of 12 and a tenth off in 12 of 12 at cost; a tenth on earns more in 4 of 12, a quarter on in 3; no markdowns and no offers earns more in 10 of 12 (+7.7 / +4.8 points). A shop that takes 525,000 dollars closes under all four price levels, lower and higher, and stays open in the control (N-82 again).

### Running now

| What | Who | Output |
| --- | --- | --- |
| This line's seed 7 (the rebuilt world, then the depth runs), then seed 11 with the audited world. One run at a time, four workers | one background queue (`all_seeds4.sh` in the session's scratch folder) | `…-runs/ml/data/rebuild/summaries/` (code `5cf2e6e`) |
| The base, seed 7: price level, markdowns, the six adviser runs. Two workers | `base_runs.sh 7 …` | `../jambo-base-runs/ml/data/audit/paired/*-7.jsonl` (base `7912a77`) |
| The base, seeds 42 and 7: a plain rule in place of the owner (`buying_rule` `weeks_of_stock` and `last_month`), the brief's benchmarks. Starts when the line above ends | `base_bench.sh` in the scratch folder | `ws-*.jsonl`, `lm-*.jsonl` there |
| The second audit, on the joined base | an agent, checkout `../jambo-audit2` | `audit2/REPORT.md` in the session's scratch folder |
| Two four-shop datasets on the mended code, with and without markdowns, to see on which shoes a markdown pays | `base_sample.py` in `../jambo-port-price` | the session's scratch folder (`md/mc`, `md/mn`) |

### Next

1. Read seeds 7 and 11 as they end, at the depths chosen on seed 42, and put them in the report. Then the owner with a say at those depths.
2. Read the base's seed 7 and the plain-rule benchmarks. If a plain rule beats the base's owner too, the owner's skill is the open question on both lines (RB-075).
3. Read the second audit, write it up as `07-second-audit.md`, and mend what it finds that is this lane's (file named on issue #1 first).
4. N-81, N-82 and the audit's findings into the register on `shaurya/mend-register-nf77`, and `04-readiness-by-task.md` brought up to the joined base.
5. The founder handoff.

## Failed checks and open questions

- **For both founders: which branch does everything come together on?** Recommended: `ishnoor/realism-rebuild`.
- **For both founders: may a model read a shop's book of missed requests?** Until answered, no export has the table `request_notes`.
- A bank balance below zero costs a shop nothing. With `stock_is_bought` a shop can begin there. The scorecard counts those evenings (`days_below_zero`), and no interest is charged.
- `ruff format` was run over `scripts/` while the register agent was still writing there. Nothing was lost, but do not format another agent's folder.
