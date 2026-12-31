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

### Running now

| What | Who | Output |
| --- | --- | --- |
| Baseline seeds 7 and 11 (6 runs each) | background batch in the runs worktree | `…-runs/ml/data/rebuild/summaries/b7_*`, `b11_*` |
| Limited room, `tight_space` (RB-002, RB-096) | agent, worktree `../jambo-rr-space`, branch `shaurya/rr-space` | commit on that branch |
| Leftovers that age (RB-006) | agent, worktree `../jambo-rr-ageing`, branch `shaurya/rr-ageing` | commit on that branch |
| The two rebuild branches compared, with a trial merge | agent, read-only | its report |
| WP-05 staff and attention | Safari, branch `shaurya/rr-staff` | overlaps `floor_staff` and `owner_time` on the other branch |
| Sizes | Chrome, branch `shaurya/world` | a pure rule, not wired |

### Next

1. When the baseline batch ends: the whole test suite on this branch (one heavy job at a time).
2. Paired runs of `REBUILT` on seeds 42, 7 and 11: markdowns on and off; prices times 0.8 and 1.25; stock times 1.5 and 0.7 with `stock_is_bought`; the missed-demand test of the brief (owner alone, `assist_sales`, `assist_requests` with every shop keeping a book, `assist_truth` as a labelled diagnostic), each at full obedience and with `advice_adoption`.
3. Act on the comparison: propose on issue #1 which rule to keep for each overlap, and port what only this side has.
4. Fill the register's dispositions. Write the list of newly found issues, the before-and-after report, the readiness table and the founder handoff.
5. An audit of the rebuilt world by an agent that built none of it.

## Failed checks and open questions

- **For both founders: which branch does everything come together on?** Recommended: `ishnoor/realism-rebuild`.
- **For both founders: may a model read a shop's book of missed requests?** Until answered, no export has the table `request_notes`.
- A bank balance below zero costs a shop nothing. With `stock_is_bought` a shop can begin there. The scorecard counts those evenings (`days_below_zero`), and no interest is charged.
- `ruff format` was run over `scripts/` while the register agent was still writing there. Nothing was lost, but do not format another agent's folder.
