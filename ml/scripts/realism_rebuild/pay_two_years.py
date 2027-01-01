"""A diagnostic, not a setting: who closes in two years, with the owner's pay and the first day's
money changed one at a time.

    uv run python /path/to/pay_two_years.py OUT.jsonl [--seeds 42,7,101,606] [--shops 4]
                                            [--days 728] [--jobs 6]

Run from ml/ of a checkout of the base that has REBUILT. `owner_pay=false` stops the pay and also
sets the first day's money by older rules (see pay_only.py). Four arms, the same shops in each:

    as it is   nothing changed
    switch     owner_pay=false: no pay, and the other first day's money
    no pay     the pay is 0 and nothing that is over goes home. The first day's money is unchanged
    money      the pay is kept. The first day's money is what the switch gives

Every run is a process of its own, and a row is written as soon as it is done. A second call does
only what is missing. Nothing in the simulator is changed.
"""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
from multiprocessing import get_context
from pathlib import Path

ARMS = ("as it is", "switch", "no pay", "money")


def live(job: tuple[str, int, int, int]) -> dict[str, object]:
    from jambo_ml.simulate import assembly
    from jambo_ml.simulate.audit import paired
    from jambo_ml.simulate.audit.dice import REBUILT

    arm, seed, index, days = job
    off = replace(REBUILT, owner_pay=False)
    options = off if arm == "switch" else REBUILT

    def in_the_bank(chosen: assembly.WorldOptions) -> int:
        scenario = assembly.world_store(seed, index, paired.FIRST_DAY, days, chosen)
        return scenario.back_office.opening_cash

    if arm == "no pay":
        theirs = assembly.owner_pay
        assembly.owner_pay = lambda *a: replace(theirs(*a), pay_cents=0, home_on=())
    if arm == "money":
        wanted = in_the_bank(off)
        # What is added or taken after the rule is the same whatever the rule says.
        assembly.opening_cents = lambda *a, **k: 0
        rest = in_the_bank(options)
        assembly.opening_cents = lambda *a, **k: wanted - rest
        if in_the_bank(options) != wanted:
            raise ValueError(f"{job}: the first day's money is not the switch's")
    first = in_the_bank(options)
    row = paired.one_shop((seed, index, days, options))
    return {"arm": arm, "first_day_cash": first, **row}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("out", type=Path)
    parser.add_argument("--seeds", default="42,7,101,606")
    parser.add_argument("--shops", type=int, default=4)
    parser.add_argument("--days", type=int, default=728)
    parser.add_argument("--jobs", type=int, default=6)
    given = parser.parse_args()
    given.out.parent.mkdir(parents=True, exist_ok=True)
    had = given.out.read_text().splitlines() if given.out.exists() else []
    done = {(r["arm"], r["seed"], r["index"]) for r in map(json.loads, had)}
    jobs = [
        (arm, int(seed), index, given.days)
        for seed in given.seeds.split(",")
        for index in range(given.shops)
        for arm in ARMS
        if (arm, int(seed), index) not in done
    ]
    with (
        ProcessPoolExecutor(
            given.jobs, mp_context=get_context("spawn"), max_tasks_per_child=1
        ) as pool,
        given.out.open("a") as out,
    ):
        for future in as_completed([pool.submit(live, job) for job in jobs]):
            out.write(json.dumps(future.result()) + "\n")
            out.flush()
    print("rows", len(given.out.read_text().splitlines()))


if __name__ == "__main__":
    main()
