"""Require complete matching runs and verify every store twice before pooling."""

import argparse
import json
from dataclasses import asdict

from core_pairs import ROOT, WorldOptions, check_source
from recount import FLAGS, SEEDS, START, Count, compare, read_run
from verify import tally


def validated(seed: int, index: int, arm: int) -> Count:
    label = f"s{seed}-i{index}-core{arm}"
    folder = ROOT / label
    manifest = json.loads((folder / "manifest.json").read_text())
    [store] = manifest["scenario"]["stores"]
    source = store["source"]
    wanted = asdict(
        WorldOptions(**dict.fromkeys(FLAGS, True), careful_refills=True, core_styles=bool(arm))
    )
    if not (
        manifest["code_revision"] == "97aa2cc"
        and manifest["run_id"] == label
        and manifest["seed"] == source["seed"] == seed
        and source["index"] == index
        and store["store_id"] == f"store-{index}"
        and store["days"] == 365
        and store["first_day"] == START.isoformat()
        and source["options"] == wanted
    ):
        raise ValueError(f"Unexpected run settings for {label}")
    result = read_run(folder)
    if set(result) != {store["store_id"]} or result != tally(folder):
        raise ValueError(f"Store or count disagreement in {label}")
    return result[store["store_id"]]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--stores", type=int, choices=range(1, 33), default=32)
    n = p.parse_args().stores
    check_source()
    left, right = {}, {}
    for i in range(n):
        for seed in SEEDS:
            for arm, rows in enumerate((left, right)):
                rows[seed, i] = validated(seed, i, arm)
            print("Verified", seed, i, flush=True)
    for seed in SEEDS:
        print(
            seed,
            json.dumps(
                compare(*[{k: v for k, v in a.items() if k[0] == seed} for a in (left, right)])
            ),
        )
    print("All", json.dumps(compare(left, right)))
    for rows in (left, right):
        print(
            "Requests, missed",
            sum(v.requested for v in rows.values()),
            sum(v.missed for v in rows.values()),
        )
    print("Lower sales", sum(right[k].sold < left[k].sold for k in left))


if __name__ == "__main__":
    main()
