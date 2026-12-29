"""Independent matched annual counts for core_styles at 97aa2cc. Run from ml."""

import argparse
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from multiprocessing import get_context
from pathlib import Path

from recount import FLAGS, SEEDS, compare, read_run

from jambo_ml.simulate import assembly
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.storage.parquet import run_to_disk

ROOT = Path("data/recheck/core")


def check_source() -> None:
    root = Path(assembly.__file__).parent
    expected = {
        "assembly.py": "ee082ad992ad90286d4809ed196f09176c50ed3124306100276b417808a06a8d",
        "assembly_back_office.py": (
            "3541b3e916ba80935861823301f6df02a27943f19d1e93b6da7f6d6aebaedb7d"
        ),
        "world/core_styles.py": "0a9d6691231040cd1c8a873271cf28e578587836725adcfd4b76403421ccd836",
    }
    for name, digest in expected.items():
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Use 97aa2cc for the core trial. Different source in {name}")


def produce(task: tuple[int, int, bool]) -> str:
    seed, index, on = task
    label = f"s{seed}-i{index}-core{int(on)}"
    folder = ROOT / label
    opts = WorldOptions(**dict.fromkeys(FLAGS, True), careful_refills=True, core_styles=on)
    if not (folder / "manifest.json").exists():
        run_to_disk(
            run_id=label,
            seed=seed,
            scenarios=[world_store(seed, index, date(2026, 1, 5), 365, opts)],
            root=ROOT,
            code_revision="97aa2cc",
        )
    return label


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stores", type=int, default=32)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--from-index", type=int, default=0)
    args = parser.parse_args()
    if not 0 <= args.from_index < args.stores <= 32:
        parser.error("Choose a store range within the first 32")
    check_source()
    ROOT.mkdir(exist_ok=True, parents=True)
    left, right = {}, {}
    with ProcessPoolExecutor(args.jobs, mp_context=get_context("spawn")) as pool:
        for i in range(args.from_index, args.stores):
            tasks = [(seed, i, arm) for seed in SEEDS for arm in (False, True)]
            for (seed, index, arm), name in zip(tasks, pool.map(produce, tasks), strict=True):
                rows = read_run(ROOT / name)
                assert len(rows) == 1 and f"store-{index}" in rows
                (right if arm else left)[seed, index] = rows[f"store-{index}"]
                print(name, flush=True)
            print(json.dumps(compare(left, right)), flush=True)


if __name__ == "__main__":
    main()
