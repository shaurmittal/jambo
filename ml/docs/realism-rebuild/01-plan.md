# Realism rebuild: the plan

Shaurya gave this lane the master brief "Jambo retail simulator: research, rebuild and validation" on Dec 31, 2026, with the three reality audits (Agent 1's assumption register, Agent 2's independent reality audit, Agent 3's adversarial challenge). The audits are in `ml/docs/reality-audit/` on this branch. They describe commit `b289c9c` with the `EVERYTHING` settings.

The aim is a simulated shop in which a commercially poor decision can hurt, a good one can help, and the same decision can win in one situation and lose in another. Nothing here trains a model, opens a reserved dataset or changes what data may be used for.

## Where the work happens

| What | Where |
| --- | --- |
| Integration branch | `shaurya/realism-rebuild`, cut from `shaurya/simulation` at `b289c9c` |
| Each work package | Its own branch cut from the integration branch, named `shaurya/rr-<package>` |
| This folder | `ml/docs/realism-rebuild/`: plan, checkpoint, registers, evidence, briefs, reports |
| Scripts that make every number in the reports | `ml/scripts/realism_rebuild/` (tracked, so a result can be repeated) |
| Generated runs | `ml/data/rebuild/` (git-ignored; summarise, then delete) |

Ishnoor's Mac lane was given the same brief on the same day (issue #1, Dec 31 at 11:44 UTC) and works on `ishnoor/realism-rebuild`. The split proposed there: this side builds the mechanisms in the world and the wiring; that side builds the evaluation and its protections (section "The other lane"). Until both founders say otherwise, a package here does not touch `simulate/realism/` or `simulate/audit/`.

## Rules every package keeps

1. **A new rule is a setting in `WorldOptions`, off by default.** Both reference fingerprints stay where they are. The rebuilt world is one named list of settings, `REBUILT`, in `simulate/rebuilt.py` (it starts from the audit lane's `EVERYTHING`).
2. **Build the link, then prove it moves something.** A package is not done when its tests pass. It is done when a paired run (same shops, same seeds, one thing changed) shows the effect in the generated data, and the opposite case has been run too: the extra salesperson who only adds cost on a quiet morning, the markdown that wastes margin on a basic that would have sold anyway.
3. **Never hard-code which action wins.** A rule changes costs, capacities, information or shoppers' responses. Which decision is better must fall out of the shop's situation.
4. **No number without its class.** Each new number is written in the package's assumptions table with one of: a founder's or owner's answer, outside evidence (the claim id in `evidence/`), a proxy from another market, or our assumption. Draw from a range when the evidence is a range. Do not tune a number to make a result look right.
5. **The owner may use only what `Visible` shows** and what it wrote down on earlier evenings. A new piece of owner knowledge (what staff told them) is a separate, labelled history: it is not the hidden truth and not the system's records.
6. **Hidden truth never reaches an export.** A new hidden table gets its row in the data card and its leak test.
7. **One heavy job at a time on the Mac.** Cloud sessions run their own measurements. Measure on the four development seeds (42, 7, 11, 23); say how many shops and which seeds beside every number.
8. **Report what happened**, including a result that goes against the package. An effect that turns out small is a finding, not a failure to hide.
9. Never reset, stash, clean or force-push. Nothing goes to `main`. Say on issue #1 what you start, what you finish and from which commit.

## The work packages

"Audit items" names the main findings each answers. The complete mapping of every audit entry to a package or to "verified as it is" is the coverage register (`register/`), which is being built.

| Package | What it builds | Audit items | Lane | State |
| --- | --- | --- | --- | --- |
| WP-00 Baseline | Reproduce Agent 3's paired runs at `b289c9c` on seed 42 and on fresh seeds; keep the numbers as the "before" | A3 doc 11, 14 | Mac | Starting |
| WP-01 Stock costs and space | Holding cost charged inside the run, a stockroom limit, what happens over the limit, opening stock charged the same way in every comparison | A3 P0-3, F2; A2 R-005, R-152 | Mac | Next |
| WP-02 Ageing and markdowns | Stock loses selling power with age and season end; a markdown frees cash and space that are worth something; price level changes how many buy; both discounting and waiting can win | A3 P0-4, P1-9, F1, F8; A2 R-196 | Mac | After WP-01 |
| WP-03 What the owner hears | Staff tell the owner about some missed requests; a partial request log; the worked missed-demand test of the brief's section 6 | A3 P0-5, F4; A2 R-084 | Mac | After WP-01 |
| WP-04 Shops that could exist | Shop traits drawn together (place, kind, size, rent, staff, owner pay); no shop that was never a business, or it is marked | A3 P0-6, F10; A2 R-001, R-006 | Mac | Open |
| WP-05 Staff and attention | People on the floor per hour, a limit to how many shoppers each serves, conversion that falls when the floor is short; absence and leaving; mistakes and receiving delays tied to busy days; an owner with limited evenings whose unfinished tasks carry forward | A3 P1-4, P1-5, F3, F5; A2 F-3, F-4, F-6, F-7 | Safari (wiring) | Brief written |
| WP-06 Product kinds, seasons, weather | Kinds of product, trade seasons on the calendar shared by all shops, weather in spells that moves what sells and not only how many come | A3 P1-1, P1-2, F9; A2 F-2, R-103, R-105 | Chrome (world) | Brief written |
| WP-07 Sizes | Half sizes, widths, separate runs, no flat size curve | A3 P2-5; A2 F-1 | Chrome (world), after WP-06 | Open |
| WP-08 Suppliers who offer | Pre-season discount, early-payment discount, dating, closeouts, returns to vendor, price floors, rationed hits, dropped accounts; a cost per order and an order header | A3 P1-3, P1-8, P2-10, P2-11; A2 F-8, R-125, R-171 | Open | Open |
| WP-09 Cash like a person | Sales tax held and remitted, the missing overheads, part payments and choosing whom to pay, the credit line, card money arriving later, surprise bills | A3 P1-7; A2 R-215 to R-222 | Open | Open |
| WP-10 Customers who come back | Regulars and a replacement cycle, good service bringing visits, special orders, return rates from shop evidence, big days with a cause | A3 P1-10, P1-11, P2-1, P2-2, P2-7; A2 F-5 | Open | Open |
| WP-11 Messy records | The "misc" key, duplicate and re-used codes, a system change mid-history, stock as today's number only, levels of digitisation | A3 P1-6; A2 F-9, R-240 to R-249 | Proposed for Ishnoor's lane | Open |
| WP-12 Evaluation | Paired-run harness, the comparison policies (do nothing, weeks of stock, calibrated owner, partial adoption), the four histories, leak tests, readiness table | Brief sections 6 and 7; A3 doc 15 | Proposed for Ishnoor's lane | Open |

## The other lane

The proposal put on issue #1: Ishnoor's lane keeps what its folders already own (the checks and the audit: `simulate/realism/`, `simulate/audit/`) and takes WP-11 and WP-12, plus the reconciled register if it has started one. This side takes WP-01 to WP-10. Outside research is done on both sides without waiting: two independent sets of sources are worth having. If that lane has already begun a package listed for this side, the one that started first keeps it and the other says so on the issue.

## What "done" means for the whole rebuild

The brief's own list: the working simulator with tests and a command that makes a sample dataset; the reconciled audit register, the evidence register and the list of newly found issues; a before-and-after report; a readiness table per use (software testing, training, forecasting, decision evaluation); and a short handoff for the founders. `00-CHECKPOINT.md` says how far each is.
