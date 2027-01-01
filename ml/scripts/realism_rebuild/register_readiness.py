"""Write `docs/realism-rebuild/04-readiness-by-task.md` from the register.

    python3 ml/scripts/realism_rebuild/register_readiness.py

The issues and the counts come from `issues.jsonl`. The worst fault and the verdict of each task are
written by hand below, and have to be read again when the register changes. Run it after
`register_build.py`. `register_check.py` fails if the page is older than the register.
"""

from __future__ import annotations

# ruff: noqa: E501, ANN001, ANN201 -- mostly lines of prose, and small helpers.
from collections import Counter

from register_build import REGISTER, WORDS, load, table

PAGE = REGISTER.parent / "04-readiness-by-task.md"

# Task, the word for it in `affected_decisions`, the worst open fault, and what a result is worth today.
TASKS = [
    (
        "Demand forecasting",
        "demand",
        "Half sizes and separate runs are wired now (`size_runs`), and no run has set a size curve against a measured one (RB-042, RB-043). On the first evening of a run the owner marks down a quarter to six tenths of the stock, which bends the first months of every sales history (NF-83, mended on a branch that is not joined).",
        "Trust it to show that a forecaster runs on tables with stockouts, returns and late entries, and to rank methods in this world only. Do not trust any error figure, any claim about sizes, or any claim that a method learned what weather, price or a hot shoe does.",
    ),
    (
        "Replenishment",
        "replenishment",
        "Obeyed in full, the base's adviser loses to the simulated owner on seed 42 (in 7 shops of 12 at cost, 10 once the leftover is valued) and is even on seed 7: it does not know what an order costs (NF-81). A plain rule that keeps six weeks of stock beats the owner of the rebuilt world in 13 of 16 shops on two sets of seeds (`11-stress-tests.md`). Earlier, on the joined base: it beats the base's owner on both seeds at cost and gains nothing once the leftover is sold up. On the rebuild lane's own line the same rule gains on two seeds and is even on a third. Neither owner was measured against a person (RB-075).",
        "Trust the direction that three times the stock no longer pays (seeds 42, 7, 101 and 202), and that an owner stops taking advice that loses. Do not trust any figure for what a rule, an adviser or a request book is worth: the answer changes with the seed, the depth and how the leftover is valued, and beating or losing to this owner proves nothing.",
    ),
    (
        "Seasonal buying",
        "seasonal purchasing",
        "The owner never chooses a style (RB-084), a brand gives nothing for ordering early (RB-047, joined and not connected), and nobody asks for what the shop does not carry (NF-05). A shop opens on the first day holding a third to six tenths of its shoes out of season (NF-83).",
        "Trust nothing about what to buy, because the question cannot be asked. A result on how deep to buy says only what happens with a random range, whole sizes and orders by the single pair.",
    ),
    (
        "Dead stock",
        "deadstock",
        "An item ages by the larger of two losses now (`carry_over`, `next_versions`), and both rates are guesses (RB-006). Old stock has one way out, a bulk buyer (RB-050). Two thirds of what the owner marks down as too much would have sold at the full price (NF-84), so most of what looks dead here is not.",
        "A list of slow items can be checked against this world's hidden truth, and that check can be trusted. Do not trust what acting on it is worth: that turns on an ageing rate somebody guessed.",
    ),
    (
        "Markdowns",
        "markdown and clearance",
        "Never marking down still earns a little more: 0.7 and 0.8 points of sales in the middle of 16 shops, two sets of seeds (`11-stress-tests.md`). It was 3.5. The owner cuts every pair of a shoe when a third are too many (NF-84). An offer brings nobody in off the street (RB-086).",
        "Trust that a markdown can pay and can cost, by shop. Do not trust a gain of a point or two: an adviser that always said no would still look slightly good.",
    ),
    (
        "Offers and campaigns",
        "supplier offers",
        "Brands offer shoes whose season is over (`closeouts`, RB-049), and only shoes the shop already has. Booking early earns nothing (RB-047), nothing can be sent back (RB-050), no brand has a price floor (RB-051), and a sale brings nobody in off the street (RB-086).",
        "Trust that an offer, its deadline and its broken sizes are there to read. Do not trust what taking one is worth: depth, sizes and how often are our assumptions, and a cheap pair left over is valued at the full list cost.",
    ),
    (
        "Stock reconciliation",
        "reconciliation",
        "A count is always exactly right and costs no money (RB-031), and what a wrong record costs a shop has not been measured since the audits found it to be almost nothing (RB-033).",
        "Trust a check of whether a program finds the mess that was put into a file, with the messy-records command, against its answer file. Do not trust any value for counting more, or any rate of mess: all rates are guesses.",
    ),
    (
        "Cash and payments",
        "cash and payments",
        "A bank balance below zero is charged nothing and a balance earns nothing (NF-01). Money does run out: small shops reach zero and stop ordering (2 of 12 on seed 42, 9 of 12 on seed 7). What freeing cash by clearing stock is worth to a shop with money to spare cannot be read. Bills are paid in full, oldest first, with no choice (RB-057), and sales tax is not there (RB-055). On the base's seed 42 one shop stands at the edge and closes whichever way a setting is changed (NF-82).",
        "Two shops' books were summed by hand over 200 days and added up (the second audit); tests of the scorecard's valuations are on a branch that is not joined. Do not trust any advice on whom to pay, when, or how much is free for stock: running out of money has no price here, and the money of the tax office is not held.",
    ),
    (
        "Staffing",
        "staffing and owner workflow",
        "Sending everybody home gains over a point in 6 of 16 fresh shops and loses over one in 6. Halving the hours gains in 7 and loses in 1 (`11-stress-tests.md`). The owner's own hours have no price, and nobody leaves because their hours were cut. How sales go with hours is in the middle of what was found (`thin_floor`) and at the low end without it.",
        "Trust that the same cut can help one shop and ruin another. Do not score advice to cut hours without running it with `thin_floor` on and off, and without a price on the owner's time.",
    ),
    (
        "Evaluation (all of the above)",
        "forecasting benchmark",
        "Nobody has set the skill of the simulated owner (RB-075), so every score is a comparison with somebody invented. The scorecard is mended (card fees, closed shops: NF-63, NF-64) and the tables were made again on it. Most are still one seed and 12 shops, computed once, and a year of a run is not a year of a shop at rest: stock at cost ends between 0.3 and 2.7 times where it began.",
        "Trust a paired run to say whether a change moves anything in this world. Do not trust a score as a measure of a method, of an adviser, or of Jambo.",
    ),
]


def short(issues: list[dict]) -> str:
    return ", ".join(i["issue"] for i in issues) or "none"


def page() -> str:
    issues = load(REGISTER / "issues.jsonl")
    rows = []
    for name, word, worst, verdict in TASKS:
        mine = [i for i in issues if word in i["affected_decisions"]]
        if word == "forecasting benchmark":  # the work package of evaluation as well
            mine = [i for i in issues if i in mine or i["work_package"] == "WP-12"]
        first = [i for i in mine if i["severity"] in ("P0", "P1")]
        count = Counter(i["disposition"] for i in first)
        new = [i for i in mine if i["group"] == "newly-found"]
        rows.append(
            [
                f"**{name}**",
                f"P0: {short([i for i in first if i['severity'] == 'P0'])}. "
                f"P1: {short([i for i in first if i['severity'] == 'P1'])}",
                "<br>".join(f"{count[w]} {w}" for w in WORDS if count[w]),
                len(new) or "",
                worst,
                verdict,
            ]
        )
    first = [i for i in issues if i["severity"] in ("P0", "P1")]
    total = Counter(i["disposition"] for i in first)
    counts = ", ".join(f"{total[w]} {w}" for w in WORDS)
    return f"""# What the simulator can be used for today, task by task

Written Dec 31, 2026, and brought up to the joined base that night, from the register in `register/`. The issues and counts are put in by `register_readiness.py`. The two last columns are a judgement by whoever read the code and the papers. **No simulation was run for this page itself:** its figures are from the documents named below.

**In one line:** the simulator can test that software runs, and can show the direction of a change inside its own world. No task on this list is ready for a result that anybody should act on.

Of the {len(first)} P0 and P1 issues, {counts}. The words mean what `register/README.md` says. Since the branches were joined on Dec 31 most of what is experimental is on the base branch. Each issue's `where` still names the branch it was read on.

{table(["Task", "P0 and P1 issues that touch it", "Where they stand", "Newly found issues", "Worst open fault", "What a result could and could not be trusted for today"], rows)}

## How to read it

- **One issue can stand in several rows.** The rows do not add up to the total.
- **"Trust" here is about the simulated world.** Nothing measures how far that world is from a real shop, so no sentence above is about a real shop (UR-006).
- **The task list is the brief's.** Agent 3's list of nine in `docs/reality-audit/agent-3/15-ai-training-and-evaluation-risks.md` has payment priority as a task of its own and no staffing. Here payments are under cash.
- **The figures quoted come from documents on the branches:** `ml/docs/rebuild/PROGRESS.md` and `CONSOLIDATION.md` on `ishnoor/realism-rebuild` for the checks lane's runs, and `ml/docs/realism-rebuild/05-before-and-after.md` on `shaurya/realism-rebuild` for the rebuild lane's. Nobody repeated them for this page.

## What would change a verdict first

1. **Everything:** set the simulated owner's skill against a real owner's orders (RB-075). No code can replace that, and every comparison rests on it.
2. **Markdowns and dead stock:** join the mend of the first evening (NF-83), ask a retailer on how much excess they make a first cut (NF-84), and run markdowns again on three seeds. Wanted: one case in which clearing pays.
3. **Replenishment:** give the adviser what an order costs and the owner's order days (NF-81), count walk-outs as missed, and run the missed-demand test again with the seeds chosen beforehand.
4. **Staffing:** put a price on the owner's own hours, and let people leave when their hours are cut.
5. **Cash:** put a price on a balance below zero (NF-01).
"""


if __name__ == "__main__":
    PAGE.write_text(page(), encoding="utf-8")
    print(f"written to {PAGE}")
