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

### Running now

| What | Who | Output |
| --- | --- | --- |
| The rest of the rebuilt world's paired runs on seed 42, then seeds 7 and 11 (short) | background batch in the runs worktree | `…-runs/ml/data/rebuild/summaries/r42_*`, `r7_*`, `r11_*`; log `logs/rebuilt.log` |
| Ageing moved onto the base, with both ageing rules on the same shops | agent, worktree `../jambo-port-ageing` | commit on `shaurya/port-ageing` and a report |
| The patched price rule at five price levels on the base | background, worktree `../jambo-port-price` | scratch file, then the commit message of the push |

### Next

1. **Done for seed 42:** the before-and-after report, `05-before-and-after.md`, with the missed-demand test. In short: the request book added nothing to the till, and knowing every wish is worth about 2.6% of takings more than the till at 26 weeks. Add seeds 7 and 11 when `logs/rebuilt.log` says `ALL REBUILT DONE`.
2. Push `shaurya/port-price` once its paired run is read. Decide with the ageing builder's report what would make an owner's markdowns fall on seasonal leftovers, and build the smallest version.
3. The whole suite on the hand-over branches, one at a time, when the machine is free.
4. The before-and-after report, the founder handoff, and an audit of the result by an agent that built none of it.
5. Add N-54 to N-62 to the register on `shaurya/port-register`.

## Failed checks and open questions

- **For both founders: which branch does everything come together on?** Recommended: `ishnoor/realism-rebuild`.
- **For both founders: may a model read a shop's book of missed requests?** Until answered, no export has the table `request_notes`.
- A bank balance below zero costs a shop nothing. With `stock_is_bought` a shop can begin there. The scorecard counts those evenings (`days_below_zero`), and no interest is charged.
- `ruff format` was run over `scripts/` while the register agent was still writing there. Nothing was lost, but do not format another agent's folder.
