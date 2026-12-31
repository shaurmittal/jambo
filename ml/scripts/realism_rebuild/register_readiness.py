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
        "No shop wears the new sizes: half sizes and men's, women's and children's runs are written and not wired (RB-042, RB-043). A size here still sells far too often.",
        "Trust it to show that a forecaster runs on tables with stockouts, returns and late entries, and to rank methods in this world only. Do not trust any error figure, any claim about sizes, or any claim that a method learned what weather, price or a hot shoe does.",
    ),
    (
        "Replenishment",
        "replenishment",
        "On the base branch what the owner heard is counted as sales and then divided by the days in stock, so an empty size looks many times faster than it is (RB-014, mended on shaurya/port-heard-pace). An adviser is trusted for the wrong reasons (NF-70, being mended). The owner that every rule is compared with loses to a one-line rule in 7 of 12 shops (RB-075).",
        "Trust the direction that three times the stock no longer pays, on the four seeds it was run on. Do not trust any figure for how much a rule or an adviser earns, or for what a request book is worth: those runs were set aside or their claims withdrawn (NF-68, NF-71), and beating this owner proves nothing.",
    ),
    (
        "Seasonal buying",
        "seasonal purchasing",
        "The owner never chooses a style (RB-084), a brand gives nothing for ordering early (RB-047, written and not wired), and nobody asks for what the shop does not carry (NF-05).",
        "Trust nothing about what to buy, because the question cannot be asked. A result on how deep to buy says only what happens with a random range, whole sizes and orders by the single pair.",
    ),
    (
        "Dead stock",
        "deadstock",
        "Two rules for ageing exist, and runs on the same shops could not tell them apart (RB-006). Old stock has one way out, a bulk buyer (RB-050). Swaps and returns are written and not wired.",
        "A list of slow items can be checked against this world's hidden truth, and that check can be trusted. Do not trust what acting on it is worth: that turns on an ageing rate somebody guessed.",
    ),
    (
        "Markdowns",
        "markdown and clearance",
        "Never marking down still earns more: in 10 of 12 shops, 12 of 12, 9 of 10 over two years, and 30 of 36 on three fresh seeds, with the base branch's rules against it switched on (RB-005). On the base a sale that never ends pays by the rule alone (NF-72).",
        "Trust nothing. An adviser that always said no would win, and in a real shop that advice does harm.",
    ),
    (
        "Offers and campaigns",
        "supplier offers",
        "No supplier ever makes an offer in a run (RB-049): the rules are written on `cloud/messy-records` and nothing calls them, no brand has a price floor (RB-051), and a sale brings nobody in off the street (RB-086).",
        "Trust nothing, and report nothing. The situation does not happen in a run, on any branch.",
    ),
    (
        "Stock reconciliation",
        "reconciliation",
        "A count is always exactly right and costs no money (RB-031), and what a wrong record costs a shop has not been measured since the audits found it to be almost nothing (RB-033).",
        "Trust a check of whether a program finds the mess that was put into a file, on the messy-records branch, against its answer file. Do not trust any value for counting more, or any rate of mess: all rates are guesses.",
    ),
    (
        "Cash and payments",
        "cash and payments",
        "A bank balance below zero costs nothing (NF-01), bills are paid in full, oldest first, with no choice (RB-057), and sales tax is not there (RB-055).",
        "The books are built to add up, and tests on the branches hold them to it. Do not trust any advice on whom to pay, when, or how much is free for stock: running out of money has no price here, and the money of the tax office is not held.",
    ),
    (
        "Staffing",
        "staffing and owner workflow",
        "Two systems of staff exist with different rules, and no paired run has compared them (RB-024, RB-025). The comparison tool leaves shoppers who walk out of its missed sales.",
        "Trust only what the code says: in both, fewer hours lose shoppers. No document reports how many sales an hour is worth, so no result on staffing can be reported.",
    ),
    (
        "Evaluation (all of the above)",
        "forecasting benchmark",
        "Nobody has set the skill of the simulated owner (RB-075), so every score is a comparison with somebody invented, and most were made on one seed and 12 shops or fewer. Every table of the scorecard so far leaves out card fees and is kind to shops that closed (NF-63, NF-64). That is mended, and no table has been made again.",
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

Written Dec 31, 2026, from the register in `register/`. The issues and counts are put in by `register_readiness.py`. The two last columns are a judgement by whoever read the code and the papers. **No simulation was run for this page.**

**In one line:** the simulator can test that software runs, and can show the direction of a change inside its own world. No task on this list is ready for a result that anybody should act on.

Of the {len(first)} P0 and P1 issues, {counts}. The words mean what `register/README.md` says. Most of what is experimental is not on the base branch, or exists twice.

{table(["Task", "P0 and P1 issues that touch it", "Where they stand", "Newly found issues", "Worst open fault", "What a result could and could not be trusted for today"], rows)}

## How to read it

- **One issue can stand in several rows.** The rows do not add up to the total.
- **"Trust" here is about the simulated world.** Nothing measures how far that world is from a real shop, so no sentence above is about a real shop (UR-006).
- **The task list is the brief's.** Agent 3's list of nine in `docs/reality-audit/agent-3/15-ai-training-and-evaluation-risks.md` has payment priority as a task of its own and no staffing. Here payments are under cash.
- **The figures quoted come from documents on the branches:** `ml/docs/rebuild/PROGRESS.md` on `ishnoor/realism-rebuild` for the markdown and stock runs, and `ml/docs/world/CARRY-OVER.md` on `shaurya/port-ageing` for the two ageing rules. Nobody repeated them for this page.

## What would change a verdict first

1. **Replenishment:** bring the mended pace to the base, finish the adviser's trust rule and its three arms, count walk-outs as missed, and run the adviser again on several seeds.
2. **Dead stock and markdowns:** keep one way to age goods, and run markdowns again with one shoe taking sales from another, `reasoned_sales`, and the mended scorecard and season calendar. Two causes why never marking down still wins are named in `03-two-branches-compared.md`.
3. **Demand:** wire the size runs.
4. **Cash:** put a price on a balance below zero.
5. **Everything:** set the simulated owner's skill against a real owner's orders. No code can replace that.
"""


if __name__ == "__main__":
    PAGE.write_text(page(), encoding="utf-8")
    print(f"written to {PAGE}")
