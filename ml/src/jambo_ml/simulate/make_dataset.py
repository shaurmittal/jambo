"""The command that makes the final dataset: many runs, each from a seed of its own.

    uv run python -m jambo_ml.simulate.make_dataset plan --name first \\
        --split train=40 --split validation=5 --split test=5 \\
        --stores 80 --days 480 --first-day 2026-01-05 --store-range ...
    uv run python -m jambo_ml.simulate.make_dataset make --name first --jobs 8
    uv run python -m jambo_ml.simulate.make_dataset check --name first --runs 3
    uv run python -m jambo_ml.simulate.make_dataset report --name first

The numbers and the settings are the founders'. plan draws one seed of 128 random bits for each
run and puts each run in one split, so no seed is ever on two sides. Then a dataset is one folder
in ml/data/synthetic_v1/, which git ignores:

    <name>/private/plan.json                      the seeds, and what came of each run
    <name>/private/runs/run-001/                  a whole run, with the hidden layer
    <name>/exports/index.json                     the splits and the days that are not scored
    <name>/exports/<split>/part-001/              what the stores of one run could see

**A model gets the exports and never the private folder.** With a seed and this code anybody can
make the hidden layer again. So no command prints a seed, no folder is named after one, and only
the plan and the private runs have them. A training script calls exports_of, which refuses a
dataset that is unfinished, was changed, or has one seed twice.

make can be stopped at any moment and started again. It writes the plan after each run.
"""

import argparse
import fcntl
import json
import platform
import re
import secrets
import shutil
import subprocess
import sys
from collections import Counter
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from datetime import date, timedelta
from hashlib import file_digest, sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Final

from jambo_ml.leaderboard import current_commit
from jambo_ml.simulate.assembly import WorldOptions
from jambo_ml.simulate.export import (
    RUNS_DIR,
    export_run,
    exports_that_share_a_seed,
)
from jambo_ml.simulate.generate import (
    Settings,
    add_settings,
    make_in_a_fresh_process,
    make_with_reports,
    settings_given,
)
from jambo_ml.simulate.storage.parquet import read_manifest, run_fingerprint

SEED_BITS: Final = 128

# A store finds its feet in its first days (.claude/rules/ml.md), so they are not scored.
START_UP_DAYS: Final = 90

# How much disk a run needs is taken from the largest one so far, and a quarter more. Before the
# first run it is this guess per store and day: 32 wide stores took 24,000 bytes on Dec 28, 2026.
FIRST_GUESS_BYTES: Final = 40_000
MORE_THAN_THE_LARGEST: Final = 1.25
KEEP_FREE_GB: Final = 5.0

_WORD: Final = re.compile(r"[a-z][a-z0-9-]*")
_ABOUT_THE_PLAN: Final = (
    "PRIVATE. This file has the seeds of a generated dataset. Whoever has a seed can make the "
    "hidden layer again. Never commit it, show it or give it to a model."
)
_ABOUT_THE_INDEX: Final = (
    "This is generated data. No row describes a real store. Do not train or test on the first "
    "start_up_days of any store. Every part has a store-0, and those are different stores. "
    "Load a split with exports_of in jambo_ml.simulate.make_dataset."
)


@dataclass(frozen=True)
class Split:
    """The exports of one split, and from which day on they count."""

    folders: tuple[Path, ...]
    start_up_days: int  # neither trained on nor tested on
    first_scored_day: date


# --- For whoever loads the data ---


def exports_of(dataset: Path, split: str) -> Split:
    """The exports of one split, after checking the whole dataset. It reads nothing private.

    It raises a ValueError when a run is still to be made, when an export is missing or was
    changed, and when two exports of any split share a seed.

    Every run has a store-0. So a store is known by its export and its store_id together, and
    putting two exports in one table by store_id alone would mix up two different stores.
    """
    exports = dataset / "exports"
    index = _read(exports / "index.json") if (exports / "index.json").is_file() else None
    if index is None or not index["finished"]:
        raise ValueError(f"{dataset.name} is not finished. Run make until every run is made")
    if split not in index["splits"]:
        raise ValueError(f"There is no split {split!r}, only {', '.join(sorted(index['splits']))}")
    for name, parts in index["splits"].items():
        for part in parts:
            folder = exports / name / part["part"]
            if not folder.is_dir():
                raise ValueError(f"{name}/{part['part']} is missing")
            if _code_of_files(folder) != part["files"]:
                raise ValueError(f"{name}/{part['part']} was changed after it was made")
    folders = {
        name: tuple(exports / name / part["part"] for part in parts)
        for name, parts in index["splits"].items()
    }
    _refuse_shared_seeds([folder for part in folders.values() for folder in part])
    days = index["start_up_days"]
    first_day = date.fromisoformat(index["first_day"])
    return Split(folders[split], days, first_day + timedelta(days=days))


def _code_of_files(folder: Path) -> str:
    """A code for the bytes of an export. It reads 50 large exports in a minute or so, where the
    export's own fingerprint, which goes through every value, takes most of an hour.
    """
    whole = sha256()
    for path in sorted(folder.rglob("*")):
        if path.is_file():
            with path.open("rb") as file:
                code = file_digest(file, "sha256").hexdigest()
            whole.update(f"{path.relative_to(folder).as_posix()} {code}\n".encode())
    return whole.hexdigest()


def _refuse_shared_seeds(exports: Sequence[Path]) -> None:
    groups = exports_that_share_a_seed(exports)
    if groups:
        names = "; ".join(" and ".join("/".join(p.parts[-4:]) for p in group) for group in groups)
        raise ValueError(f"These exports share a seed, and give each other's secrets away: {names}")


# --- The plan ---


def make_plan(
    folder: Path,
    splits: Mapping[str, int],
    *,
    stores: int,
    days: int,
    first_day: date,
    options: WorldOptions,
    start_up_days: int = START_UP_DAYS,
) -> dict[str, object]:
    """Draw the seeds, once, and write the plan of a new dataset."""
    if folder.exists():
        raise ValueError(f"{folder} already exists, and a plan is never replaced")
    commit = _clean_commit()
    _refuse_what_git_would_commit(folder)
    runs = []
    seeds: set[int] = set()
    for split, count in splits.items():
        for number in range(1, count + 1):
            seed = _draw_seed()
            while seed in seeds:
                seed = _draw_seed()
            seeds.add(seed)
            runs.append(
                {
                    "name": f"run-{len(runs) + 1:03}",
                    "split": split,
                    "part": f"part-{number:03}",
                    "seed": str(seed),  # as text: not every reader of JSON has numbers this long
                    "made": None,
                }
            )
    plan: dict[str, object] = {
        "about": _ABOUT_THE_PLAN,
        "commit": commit,
        "python_version": platform.python_version(),
        "stores": stores,
        "days": days,
        "first_day": first_day.isoformat(),
        "start_up_days": start_up_days,
        "options": asdict(options),
        "runs": runs,
    }
    plan["seal"] = _seal(plan)
    (folder / "private").mkdir(parents=True, mode=0o700)
    _write_plan(folder, plan)
    return plan


def _draw_seed() -> int:
    """128 random bits from the computer's own source, the first of them 1 so that all are used."""
    return secrets.randbits(SEED_BITS - 1) | 1 << (SEED_BITS - 1)


def _seal(plan: Mapping[str, object]) -> str:
    """A code for all of a plan that never changes. It shows an edit, by accident above all."""
    runs = [{key: value for key, value in run.items() if key != "made"} for run in plan["runs"]]
    fixed = {key: value for key, value in plan.items() if key != "seal"} | {"runs": runs}
    return sha256(json.dumps(fixed, sort_keys=True).encode()).hexdigest()


def _read_plan(folder: Path) -> dict[str, object]:
    path = _plan_file(folder)
    if not path.is_file():
        raise ValueError(f"There is no plan in {folder}. Make one with plan")
    plan = _read(path)
    if plan.get("seal") != _seal(plan):
        raise ValueError(
            f"The plan in {folder} was edited after it was made. Settings, splits and seeds are "
            "drawn once. Make a new plan under another name"
        )
    return plan


def _write_plan(folder: Path, plan: Mapping[str, object]) -> None:
    _write_whole(_plan_file(folder), plan, mode=0o600)


def _plan_file(folder: Path) -> Path:
    return folder / "private" / "plan.json"


def _settings_of(plan: Mapping[str, object], run: Mapping[str, object]) -> Settings:
    return Settings(
        seed=int(run["seed"]),
        stores=plan["stores"],
        days=plan["days"],
        first_day=date.fromisoformat(plan["first_day"]),
        options=WorldOptions(**plan["options"]),
    )


# --- Making the runs ---


class NoRoom(Exception):
    """The disk has too little space left for another run."""


def make_runs(folder: Path, *, jobs: int = 1, keep_free: float = KEEP_FREE_GB * 1e9) -> int:
    """Make every run that is still to be made. Returns how many it made."""
    with only_one(folder):
        plan = _read_plan(folder)
        _refuse_other_code(plan)
        _refuse_what_git_would_commit(folder)
        _compare_with_other_datasets(folder)
        new = 0
        for number, run in enumerate(plan["runs"], start=1):
            if run["made"] is not None:
                continue
            _look_at_the_disk(folder, plan, keep_free)
            _refuse_other_code(plan)  # a long night is long enough to change a file
            run["made"] = _make_one(folder, plan, run, jobs)
            _compare_with_other_datasets(folder)
            _write_index(folder, plan)
            _write_plan(folder, plan)
            new += 1
            print(
                f"{run['name']} ({number} of {len(plan['runs'])}, {run['split']}): "
                f"{run['made']['seconds']:.0f} seconds, {_gigabytes(run['made']['bytes'])}",
                flush=True,
            )
        if not new:  # it may have been stopped between the two files
            _write_index(folder, plan)
        return new


def _make_one(
    folder: Path, plan: Mapping[str, object], run: Mapping[str, object], jobs: int
) -> dict[str, object]:
    """One run with its reports and its export. What an earlier start left behind is used again
    if it is whole, and made again if it is not.
    """
    settings, runs = _settings_of(plan, run), folder / "private" / "runs"
    run_dir, export = runs / run["name"], folder / "exports" / run["split"] / run["part"]
    if (run_dir / "manifest.json").is_file():
        _refuse_another_run(run_dir, plan, settings)
    # The .md is written last. Without it the .json may be there and be half a file.
    if not (run_dir / "run_report.md").is_file():
        if run_dir.exists():
            shutil.rmtree(run_dir)
        make_with_reports(settings, run["name"], runs, jobs)
        _refuse_another_run(run_dir, plan, settings)
    report = _read(run_dir / "run_report.json")

    # Nothing in the plan says that this export is whole, so it is made again from the run.
    for left in (export, *export.parent.glob(".unfinished-export-*")):
        if left.exists():
            shutil.rmtree(left)
    export_run(run_dir, export)
    note = _read(export / "export.json")
    return {
        "fingerprint": run_fingerprint(run_dir, jobs),
        "export_fingerprint": note["fingerprint"],
        "export_files": _code_of_files(export),
        "seconds": report["seconds"],
        "bytes": _size(run_dir) + _size(export),
        "export_bytes": _size(export),
        "rows": {table: about["rows"] for table, about in note["tables"].items()},
    }


def _refuse_another_run(run_dir: Path, plan: Mapping[str, object], settings: Settings) -> None:
    """A run counts when its seed, its size, its settings and its code are the plan's."""
    manifest = read_manifest(run_dir)
    stores = manifest["scenario"]["stores"]
    options = json.loads(json.dumps(asdict(settings.options)))
    right = (
        manifest["seed"] == settings.seed
        and _same_commit(manifest["code_revision"], plan["commit"])
        and len(stores) == settings.stores
        and all(
            store["days"] == settings.days
            and store["first_day"] == settings.first_day.isoformat()
            and store["source"]["seed"] == settings.seed
            and store["source"]["options"] == options
            for store in stores
        )
    )
    if not right:
        raise ValueError(
            f"{run_dir} is not the plan's run: its seed, size, settings or code are others. "
            "Move that folder away and start again"
        )


def _compare_with_other_datasets(folder: Path) -> None:
    """Refuse a seed that is there twice, in this dataset or in another one beside it."""
    everything = sorted(folder.resolve().parent.glob("*/exports/*/part-*"))
    here = folder.resolve() / "exports"
    for group in exports_that_share_a_seed(everything):
        if any(export.is_relative_to(here) for export in group):
            _refuse_shared_seeds(group)


def _write_index(folder: Path, plan: Mapping[str, object]) -> None:
    """What a training script may know. It has no seed, no name of a run and no path to one."""
    splits: dict[str, list[dict[str, str]]] = {run["split"]: [] for run in plan["runs"]}
    for run in plan["runs"]:
        if run["made"] is not None:
            splits[run["split"]].append({"part": run["part"], "files": run["made"]["export_files"]})
    index = {
        "about": _ABOUT_THE_INDEX,
        "finished": all(run["made"] is not None for run in plan["runs"]),
        "stores": plan["stores"],
        "days": plan["days"],
        "first_day": plan["first_day"],
        "start_up_days": plan["start_up_days"],
        "splits": splits,
    }
    path = folder / "exports" / "index.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    _write_whole(path, index)


def _look_at_the_disk(folder: Path, plan: Mapping[str, object], keep_free: float) -> None:
    needed, free = _bytes_of_a_run(plan), shutil.disk_usage(folder).free
    if free < needed + keep_free:
        raise NoRoom(
            f"Stopped, because the disk is nearly full: a run needs about {_gigabytes(needed)}, "
            f"{_gigabytes(keep_free)} has to stay free, and there is {_gigabytes(free)}. "
            f"{_how_many(plan)} runs are made. Make room and start again"
        )


def _bytes_of_a_run(plan: Mapping[str, object]) -> float:
    made = [run["made"]["bytes"] for run in plan["runs"] if run["made"] is not None]
    if made:
        return max(made) * MORE_THAN_THE_LARGEST
    return plan["stores"] * plan["days"] * FIRST_GUESS_BYTES


# --- Making some of them again ---


def check_runs(folder: Path, count: int, *, jobs: int = 1) -> dict[str, list[str]]:
    """Make some runs again in a Python of their own. By run: what did not come out the same."""
    with only_one(folder):
        plan = _read_plan(folder)
        _refuse_other_code(plan)
        made = [run for run in plan["runs"] if run["made"] is not None]
        if not made:
            raise ValueError("No run is made yet, so there is none to make again")
        count = min(count, len(made))
        # Spread over the dataset, so that every split has its turn when there are enough.
        chosen = [made[number * len(made) // count] for number in range(count)]
        found = {}
        for run in chosen:
            with TemporaryDirectory(prefix=".check-", dir=folder / "private") as place:
                again = make_in_a_fresh_process(
                    _settings_of(plan, run), run["name"], Path(place) / "runs", jobs
                )
                codes = {
                    "the run": (run_fingerprint(again, jobs), run["made"]["fingerprint"]),
                    "its export": (
                        _read(export_run(again, Path(place) / "part") / "export.json")[
                            "fingerprint"
                        ],
                        run["made"]["export_fingerprint"],
                    ),
                }
            found[run["name"]] = [what for what, (now, then) in codes.items() if now != then]
        return found


# --- The report ---


def report_text(plan: Mapping[str, object]) -> str:
    """What a data card can say about the dataset. It has no seed and no fingerprint of a run."""
    made = [run for run in plan["runs"] if run["made"] is not None]
    rows: Counter[str] = Counter()
    for run in made:
        rows.update(run["made"]["rows"])
    normal = asdict(WorldOptions())
    lines = [
        "# A generated dataset",
        "",
        "No number here describes a real store.",
        "",
        f"{_how_many(plan)} runs are made.",
        "",
        "| Split | Runs planned | Runs made | Stores made | Size of the exports |",
        "|---|---:|---:|---:|---:|",
    ]
    for split in dict.fromkeys(run["split"] for run in plan["runs"]):
        planned = [run for run in plan["runs"] if run["split"] == split]
        done = [run["made"] for run in planned if run["made"] is not None]
        size = _gigabytes(sum(one["export_bytes"] for one in done))
        lines.append(
            f"| {split} | {len(planned)} | {len(done)} | {len(done) * plan['stores']:,} | {size} |"
        )
    seconds, size = (sum(run["made"][name] for run in made) for name in ("seconds", "bytes"))
    lines += [
        "",
        "| What | |",
        "|---|---:|",
        f"| Stores in a run | {plan['stores']} |",
        f"| Days in a run | {plan['days']}, from {plan['first_day']} |",
        f"| Start-up days, not trained or tested on | {plan['start_up_days']} |",
        f"| Seeds | one of {SEED_BITS} random bits for each run, in one split only |",
        f"| Code | {plan['commit']}, Python {plan['python_version']} |",
        f"| Size on disk, hidden layer included | {_gigabytes(size)} |",
        f"| Time to make the stores | {seconds / 3600:.1f} hours |",
        "",
        "| Table a store could see | Rows |",
        "|---|---:|",
        *(f"| {table} | {count:,} |" for table, count in rows.items()),
        "",
        "Settings that are not the usual ones:",
        "",
        *(
            f"- `{name}`: {_in_words(value)}"
            for name, value in plan["options"].items()
            if value != normal.get(name)
        ),
    ]
    return "\n".join(lines) + "\n"


def _in_words(value: object) -> str:
    return {True: "on", False: "off"}[value] if isinstance(value, bool) else str(value)


# --- What more than one of them needs ---


@contextmanager
def only_one(folder: Path) -> Iterator[None]:
    """Two commands on one dataset would write over each other's plan."""
    _read_plan(folder)  # there has to be a dataset before there can be a lock on it
    with (folder / "private" / ".lock").open("w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError(f"Another command is busy with {folder}. Wait until it ends") from None
        yield


def _clean_commit() -> str:
    commit = current_commit()
    if commit == "unknown" or commit.endswith("-dirty"):
        raise ValueError(
            f"The code is at commit {commit}. A dataset is only made from code that is committed "
            "and unchanged, or nobody could make it again"
        )
    return commit


def _refuse_other_code(plan: Mapping[str, object]) -> None:
    commit = _clean_commit()
    if not _same_commit(commit, plan["commit"]):
        raise ValueError(
            f"The code is at commit {commit}, and the plan was made at commit {plan['commit']}. "
            "All runs of a dataset are made by the same code"
        )


def _same_commit(one: str, other: str) -> bool:
    """Git shortens a commit to as many letters as it needs, which can grow."""
    return one.startswith(other) or other.startswith(one)


def _refuse_what_git_would_commit(folder: Path) -> None:
    near = next(parent for parent in folder.resolve().parents if parent.is_dir())

    def git(*arguments: str) -> int:
        return subprocess.run(["git", *arguments], cwd=near, capture_output=True).returncode

    if git("rev-parse", "--is-inside-work-tree") == 0 and git(
        "check-ignore", "--quiet", str(folder.resolve() / "private" / "plan.json")
    ):
        raise ValueError(f"git does not ignore {folder}, so somebody could commit the seeds")


def _how_many(plan: Mapping[str, object]) -> str:
    made = sum(run["made"] is not None for run in plan["runs"])
    return f"{made} of {len(plan['runs'])}"


def _read(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_whole(path: Path, content: Mapping[str, object], mode: int = 0o644) -> None:
    """Write a file so that there is never half of it, also when the computer stops."""
    unfinished = path.with_name(path.name + ".part")
    unfinished.unlink(missing_ok=True)
    unfinished.touch(mode=mode)
    unfinished.write_text(json.dumps(content, indent=2) + "\n", encoding="utf-8")
    unfinished.rename(path)


def _size(folder: Path) -> int:
    return sum(path.stat().st_size for path in folder.rglob("*") if path.is_file())


def _gigabytes(size: float) -> str:
    return f"{size / 1e9:,.2f} GB"


# --- The command ---


def main(argv: Sequence[str] | None = None) -> int:
    """0: all is well. 1: a run made again came out different. 2: refused. 3: no room."""
    given = _parser().parse_args(argv)
    try:
        if not _WORD.fullmatch(given.name) or "seed" in given.name:
            raise ValueError(
                f"The name {given.name!r} cannot be used. Take small letters, digits and dashes, "
                "and leave the word seed out"
            )
        return given.run(given, given.root / given.name)
    except NoRoom as stopped:
        print(stopped, file=sys.stderr)
        return 3
    except ValueError as refused:
        print(f"Refused. {refused}", file=sys.stderr)
        return 2


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m jambo_ml.simulate.make_dataset",
        description="Make a dataset of many generated runs, split by seed.",
    )
    commands = parser.add_subparsers(required=True, metavar="plan|make|check|report")
    several = {
        "plan": (_plan, "draw the seeds and write the plan, once"),
        "make": (_make, "make every run that is still to be made"),
        "check": (_check, "make a few runs again and compare"),
        "report": (_report, "say what is in it, without a seed"),
    }
    parsers = {}
    for name, (run, what) in several.items():
        parsers[name] = commands.add_parser(name, help=what, description=what)
        parsers[name].set_defaults(run=run)
        parsers[name].add_argument("--name", required=True, help="the dataset's folder")
        parsers[name].add_argument("--root", type=Path, default=RUNS_DIR, help="where it is")
    plan = parsers["plan"]
    plan.add_argument(
        "--split",
        type=_split,
        action=_Splits,
        required=True,
        help="a split and its number of runs, for example train=40. Say it once for each split",
    )
    plan.add_argument("--stores", type=_above_zero, required=True, help="stores in each run")
    plan.add_argument("--days", type=_above_zero, required=True, help="days of each run")
    plan.add_argument("--first-day", type=date.fromisoformat, required=True)
    plan.add_argument(
        "--start-up-days",
        type=int,
        default=START_UP_DAYS,
        help="the first days of a run, which are neither trained nor tested on",
    )
    add_settings(plan)
    parsers["make"].add_argument(
        "--keep-free-gb", type=float, default=KEEP_FREE_GB, help="disk space to leave alone"
    )
    parsers["check"].add_argument("--runs", type=_above_zero, default=3, help="how many")
    for name in ("make", "check"):
        parsers[name].add_argument(
            "--jobs", type=_above_zero, default=1, help="stores to make at the same time"
        )
    return parser


class _Splits(argparse.Action):
    """Collects --split, and refuses the same split twice."""

    def __call__(
        self,
        parser: argparse.ArgumentParser,
        namespace: argparse.Namespace,
        values: tuple[str, int],
        option_string: str | None = None,
    ) -> None:
        name, runs = values
        so_far = dict(getattr(namespace, self.dest) or {})
        if name in so_far:
            parser.error(f"The split {name} is there twice")
        setattr(namespace, self.dest, so_far | {name: runs})


def _split(text: str) -> tuple[str, int]:
    name, _, runs = text.partition("=")
    if not _WORD.fullmatch(name) or "seed" in name or not runs.isdigit() or int(runs) < 1:
        raise argparse.ArgumentTypeError(f"{text!r} is not a name and a number, like train=40")
    return name, int(runs)


def _above_zero(text: str) -> int:
    number = int(text)
    if number < 1:
        raise argparse.ArgumentTypeError(f"{text} is not a whole number above zero")
    return number


def _plan(given: argparse.Namespace, folder: Path) -> int:
    if given.start_up_days < 0:
        raise ValueError("The start-up days cannot be below 0")
    plan = make_plan(
        folder,
        given.split,
        stores=given.stores,
        days=given.days,
        first_day=given.first_day,
        options=settings_given(given),
        start_up_days=given.start_up_days,
    )
    space = _gigabytes(_bytes_of_a_run(plan) * len(plan["runs"]))
    print(f"Planned {len(plan['runs'])} runs in {folder}. They may take up to {space} of disk.")
    if given.days <= given.start_up_days:
        print(f"Careful: all {given.days} days are start-up days, so nothing can be scored.")
    return 0


def _make(given: argparse.Namespace, folder: Path) -> int:
    make_runs(folder, jobs=given.jobs, keep_free=given.keep_free_gb * 1e9)
    print(f"{_how_many(_read_plan(folder))} runs are made.")
    return 0


def _check(given: argparse.Namespace, folder: Path) -> int:
    found = check_runs(folder, given.runs, jobs=given.jobs)
    different = {name: what for name, what in found.items() if what}
    for name, what in different.items():
        print(f"{name} did NOT come out the same: {' and '.join(what)}")
    if not different:
        print(f"{len(found)} runs made again, and all came out the same")
    return int(bool(different))


def _report(given: argparse.Namespace, folder: Path) -> int:
    print(report_text(_read_plan(folder)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
