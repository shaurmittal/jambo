"""The command that makes a dataset: some generated stores over some days, saved to disk.

    uv run python -m jambo_ml.simulate.generate --seed 42 --stores 2 --days 7 \\
        --first-day 2026-01-05

The run is one folder in ml/data/synthetic_v1/, which git ignores. Next to the data it writes
run_report.json and run_report.md: the settings, what the run cost in time, memory and disk
space, and what is in it. The reports hold hidden numbers, so a model must never read them.

With --check-repeat everything is made a second time and compared. The same settings have to
give the same rows, or nobody could make a dataset again.

With --jobs 8 eight stores are made at the same time, each in a Python of its own. That is for a
run of a thousand stores, which one at a time takes about an hour. The files are the same
whatever the number is.
"""

import argparse
import json
import resource
import sys
from collections import deque
from collections.abc import Iterator, Mapping, Sequence
from concurrent.futures import Future, ProcessPoolExecutor
from dataclasses import asdict, dataclass, fields
from datetime import date
from hashlib import sha256
from multiprocessing import get_context
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from typing import Final

import polars as pl

from jambo_ml.paths import DATA_DIR
from jambo_ml.simulate.assembly import WorldOptions, world_store, world_store_id
from jambo_ml.simulate.assembly_buying_rules import BUYING_RULES
from jambo_ml.simulate.core.run import manifest_of_stores, run_stores, store_settings
from jambo_ml.simulate.measure import RunMeasures, measure_run
from jambo_ml.simulate.storage.parquet import (
    BatchTables,
    RunWriter,
    batch_tables,
    read_manifest,
    run_fingerprint,
)

# A folder name may be 255 bytes on a Mac and on Linux. A run's name stays well below that.
_LONGEST_NAME: Final = 200

# The optional effects of the world, whichever there are today.
_SWITCHES: Final = [field for field in fields(WorldOptions) if isinstance(field.default, bool)]


@dataclass(frozen=True)
class Settings:
    """What a dataset is made from. The same settings and code always give the same rows."""

    seed: int
    stores: int
    days: int
    first_day: date
    options: WorldOptions = WorldOptions()


@dataclass(frozen=True)
class Arguments:
    settings: Settings
    run_id: str
    root: Path
    check_repeat: bool
    jobs: int = 1  # how many stores are made at the same time. It changes no row


@dataclass(frozen=True)
class Cost:
    """What it took to make the run."""

    seconds: float
    # The most memory the program held at any moment, Python and its libraries included.
    peak_memory_bytes_while_generating: int
    peak_memory_bytes: int  # measuring the run included
    jobs: int = 1
    # With several jobs the stores are made in other processes, which the two numbers above do
    # not count. This is the most that one of them held. None when there was only this process.
    peak_memory_bytes_of_the_largest_worker: int | None = None


def main(argv: Sequence[str] | None = None) -> int:
    """Make one dataset and its reports. Returns 0 when all is well."""
    arguments = parse(argv)
    settings, run_id = arguments.settings, arguments.run_id
    if (arguments.root / run_id).exists():
        print(
            f"There already is a run in {arguments.root / run_id}, and a run is never written "
            "over. Pass another name with --run-id.",
            file=sys.stderr,
        )
        return 2

    report = make_with_reports(
        settings, run_id, arguments.root, arguments.jobs, check_repeat=arguments.check_repeat
    )
    print(summary(arguments.root / run_id, report))
    return 1 if report["repeat"] and not report["repeat"]["same"] else 0


def make_with_reports(
    settings: Settings, run_id: str, root: Path, jobs: int = 1, *, check_repeat: bool = False
) -> dict[str, object]:
    """Make one run and write its two reports next to it. Returns what the reports say."""
    started = perf_counter()
    run_dir = make_dataset(settings, run_id, root, jobs)
    seconds = perf_counter() - started
    memory_while_generating = peak_memory_bytes()
    # Asked now, before anything else starts a process. It is of the workers and nothing else.
    worker_memory = peak_memory_bytes_of_a_child() if jobs > 1 else None
    measures = measure_run(run_dir)
    fingerprint = run_fingerprint(run_dir, jobs)
    cost = Cost(seconds, memory_while_generating, peak_memory_bytes(), jobs, worker_memory)
    differing = _repeat(settings, run_dir, fingerprint, jobs) if check_repeat else None

    report = build_report(run_dir, settings, cost, fingerprint, measures, differing)
    _write(run_dir / "run_report.json", json.dumps(report, indent=2) + "\n")
    _write(run_dir / "run_report.md", report_markdown(report, measures))
    return report


def parse(argv: Sequence[str] | None = None) -> Arguments:
    parser = argparse.ArgumentParser(
        prog="python -m jambo_ml.simulate.generate",
        description="Make a dataset of generated stores. None of it describes a real store.",
    )
    whole = _whole_number_above_zero
    parser.add_argument("--seed", type=int, required=True, help="the start of all chance")
    parser.add_argument("--stores", type=whole, required=True, help="how many stores to make")
    parser.add_argument("--days", type=whole, required=True, help="how many days each one runs")
    parser.add_argument(
        "--first-day",
        type=date.fromisoformat,
        required=True,
        help="the first day, for example 2026-01-05. Start on a Monday to get whole weeks",
    )
    add_settings(parser)
    parser.add_argument("--run-id", help="the folder's name (made from the settings if left out)")
    parser.add_argument("--out", type=Path, default=DATA_DIR / "synthetic_v1", help="where to")
    parser.add_argument(
        "--check-repeat", action="store_true", help="make it twice and compare the two"
    )
    parser.add_argument(
        "--jobs", type=whole, default=1, help="how many stores to make at the same time"
    )
    given = parser.parse_args(argv)
    try:
        options = settings_given(given)
    except ValueError as wrong:  # settings that do not go together
        parser.error(str(wrong))
    settings = Settings(
        seed=given.seed,
        stores=given.stores,
        days=given.days,
        first_day=given.first_day,
        options=options,
    )
    return Arguments(
        settings=settings,
        run_id=given.run_id or default_run_id(settings),
        root=given.out,
        check_repeat=given.check_repeat,
        jobs=given.jobs,
    )


def add_settings(parser: argparse.ArgumentParser) -> None:
    """Give a command an argument for every setting of the world."""
    parser.add_argument(
        "--styles",
        type=_whole_number_above_zero,
        default=WorldOptions().styles,
        help="how many styles every store carries. Left out, a busier store carries more",
    )
    parser.add_argument(
        "--buying-rule",
        choices=BUYING_RULES,
        default=WorldOptions().buying_rule,
        help="who decides how much to reorder of what already sells",
    )
    parser.add_argument(
        "--rule-weeks",
        type=int,
        default=WorldOptions().rule_weeks,
        help="the weeks of stock a simple buying rule aims for",
    )
    parser.add_argument(
        "--markdown-response-share",
        type=float,
        default=WorldOptions().markdown_response_share,
        help="the chance from 0 to 1 that a store's shoppers react to a deep discount. Left out, "
        "the world's own chance",
    )
    for switch in _SWITCHES:
        parser.add_argument(
            f"--{switch.name.replace('_', '-')}",
            dest=switch.name,
            action=argparse.BooleanOptionalAction,
            default=switch.default,
            help=f"this effect is {'on' if switch.default else 'off'} unless you say otherwise",
        )


def settings_given(given: argparse.Namespace) -> WorldOptions:
    """What add_settings read. A ValueError says which settings do not go together."""
    return WorldOptions(
        styles=given.styles,
        buying_rule=given.buying_rule,
        rule_weeks=given.rule_weeks,
        markdown_response_share=given.markdown_response_share,
        **{switch.name: getattr(given, switch.name) for switch in _SWITCHES},
    )


def default_run_id(settings: Settings) -> str:
    """A name that says what is in the run. Only settings that are not the usual ones are added.

    When spelling them out would make the name too long for a folder, they are counted and get a
    short code of their own instead. The manifest and the run report list every setting.
    """
    normal, options = WorldOptions(), settings.options
    parts = [
        f"synthetic-v1-seed{settings.seed}-{settings.stores}stores-{settings.days}days"
        f"-{settings.first_day:%Y%m%d}"
    ]
    if options.styles != normal.styles:
        parts.append(f"{options.styles}styles")
    if options.buying_rule != normal.buying_rule:
        parts.append(f"buying-{options.buying_rule.replace('_', '-')}")
    if options.rule_weeks != normal.rule_weeks:
        parts.append(f"{options.rule_weeks}weeks")
    if options.markdown_response_share is not None:
        parts.append(f"markdown-share-{options.markdown_response_share:g}")
    changed = [
        f"{'with' if on else 'no'}-{switch.name.replace('_', '-')}"
        for switch in _SWITCHES
        if (on := getattr(options, switch.name)) != switch.default
    ]
    name = "-".join([*parts, *changed])
    if len(name) <= _LONGEST_NAME:
        return name
    code = sha256("-".join(changed).encode()).hexdigest()[:8]
    return "-".join([*parts, f"{len(changed)}-settings-{code}"])


def make_dataset(settings: Settings, run_id: str, root: Path, jobs: int = 1) -> Path:
    """Generate the stores and save them, one at a time. Returns the run's folder.

    No store is made before the one ahead of it is in the files, so a run of a thousand stores
    needs the memory of its largest store and not of all of them. With more than one job that
    many stores are made at the same time, each in a process of its own. They are still written
    one after the other in the order of their ids, so the files do not depend on jobs.
    """
    stores = []
    with RunWriter(root, run_id) as writer:
        for made in _made_stores(settings, run_id, _in_id_order(settings), jobs):
            writer.write_tables(made.tables)
            stores.append(made.settings)
        manifest = manifest_of_stores(run_id=run_id, seed=settings.seed, stores=stores)
        return writer.finish(manifest)


@dataclass(frozen=True)
class _MadeStore:
    """One finished store: what the manifest says about it, and its rows as the files hold them."""

    settings: Mapping[str, object]
    tables: BatchTables


def _make_store(settings: Settings, run_id: str, index: int) -> _MadeStore:
    scenario = world_store(
        settings.seed, index, settings.first_day, settings.days, settings.options
    )
    ((observed, hidden),) = run_stores(run_id=run_id, scenarios=[scenario])
    return _MadeStore(store_settings(scenario), batch_tables(observed, hidden))


def _in_id_order(settings: Settings) -> list[int]:
    """The number of each store, in the order of the stores' ids: store-10 comes before store-2.

    A run has always been written in that order. Keeping it means the same settings still give
    the same files, row for row.
    """
    ids = {
        index: world_store_id(settings.seed, index, settings.first_day, settings.options)
        for index in range(settings.stores)
    }
    if len(set(ids.values())) < len(ids):
        raise ValueError("Two of the stores have the same id")
    return sorted(ids, key=ids.__getitem__)


def _made_stores(
    settings: Settings, run_id: str, order: Sequence[int], jobs: int
) -> Iterator[_MadeStore]:
    """The stores in the order given, each handed over as soon as it and all before it are done."""
    if jobs == 1:
        for index in order:
            yield _make_store(settings, run_id, index)
        return
    # "spawn" starts each worker as a new Python that has nothing of this one in memory.
    with ProcessPoolExecutor(max_workers=jobs, mp_context=get_context("spawn")) as pool:
        ahead: deque[Future[_MadeStore]] = deque()
        try:
            for index in order:
                ahead.append(pool.submit(_make_store, settings, run_id, index))
                # A slow store holds up the writing of those after it. Without this limit they
                # would all be made meanwhile and wait in memory.
                if len(ahead) == 2 * jobs:
                    yield ahead.popleft().result()
            while ahead:
                yield ahead.popleft().result()
        finally:
            for store in ahead:  # only when something went wrong: do not make the rest
                store.cancel()


def make_in_a_fresh_process(settings: Settings, run_id: str, root: Path, jobs: int = 1) -> Path:
    """The same as make_dataset, in a new Python that remembers nothing of this one.

    Python orders the text in a set differently each time it starts. Code that depends on such
    an order repeats perfectly within one process and gives another dataset tomorrow.
    """
    with ProcessPoolExecutor(max_workers=1, mp_context=get_context("spawn")) as pool:
        return pool.submit(make_dataset, settings, run_id, root, jobs).result()


def _repeat(settings: Settings, run_dir: Path, fingerprint: str, jobs: int = 1) -> list[str]:
    """Make the run again in a temporary folder. Returns the tables that came out different."""
    with TemporaryDirectory(prefix="jambo-repeat-") as folder:
        again = make_in_a_fresh_process(settings, run_dir.name, Path(folder), jobs)
        if run_fingerprint(again, jobs) == fingerprint:
            return []
        return tables_that_differ(run_dir, again) or ["none by itself, only the fingerprint"]


def tables_that_differ(run_dir: Path, other: Path) -> list[str]:
    """The files of two runs that do not hold the same rows, leaving their run ids aside."""
    names = {
        path.relative_to(root).as_posix()
        for root in (run_dir, other)
        for path in root.glob("*/*.parquet")
    }
    return [name for name in sorted(names) if not _same_rows(run_dir / name, other / name)]


def _same_rows(one: Path, other: Path) -> bool:
    if not (one.is_file() and other.is_file()):
        return False
    left, right = (pl.read_parquet(path).drop("run_id") for path in (one, other))
    return left.equals(right)


def peak_memory_bytes() -> int:
    """The most memory this process has held so far. A Mac counts bytes, Linux kilobytes."""
    return _in_bytes(_peak_memory_as_reported())


def peak_memory_bytes_of_a_child() -> int:
    """The most memory any one process started by this one has held, among those that ended."""
    return _in_bytes(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)


def _peak_memory_as_reported() -> int:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss


def _in_bytes(reported: int) -> int:
    return reported if sys.platform == "darwin" else reported * 1024


def build_report(
    run_dir: Path,
    settings: Settings,
    cost: Cost,
    fingerprint: str,
    measures: RunMeasures,
    differing: list[str] | None,
) -> dict[str, object]:
    """Everything the guide asks to record for a run. differing is None if it was not repeated."""
    manifest = read_manifest(run_dir)
    files = [*run_dir.glob("*/*.parquet"), run_dir / "manifest.json"]
    disk = sum(file.stat().st_size for file in files)
    return {
        "run_id": run_dir.name,
        "settings": asdict(settings) | {"first_day": settings.first_day.isoformat()},
        "python_version": manifest["python_version"],
        "code_revision": manifest["code_revision"],
        **asdict(cost),
        "disk_bytes": disk,
        "disk_bytes_per_store_year": disk * 365 / (settings.stores * settings.days),
        "rows": manifest["tables"],
        "fingerprint": fingerprint,
        "repeat": None
        if differing is None
        else {"same": not differing, "tables_that_differ": differing},
        "measures": json.loads(measures.to_json()),
    }


def report_markdown(report: dict[str, object], measures: RunMeasures) -> str:
    settings = report["settings"]
    options = ", ".join(
        f"{name.replace('_', ' ')}: {_in_words(name, value, settings['options']['store_range'])}"
        for name, value in settings["options"].items()
    )
    lines = [
        f"# Run report: {report['run_id']}",
        "",
        "Generated data. No number here describes a real store. This report holds hidden numbers, "
        "so a model must never read it.",
        "",
        "## How it was made",
        "",
        "| Setting | Value |",
        "|---|---|",
        f"| Seed | {settings['seed']} |",
        f"| Stores and days | {settings['stores']} stores, {settings['days']} days each |",
        f"| First day | {settings['first_day']} |",
        f"| Effects | {options} |",
        f"| Code | {report['code_revision']}, Python {report['python_version']} |",
        f"| Fingerprint | {report['fingerprint']} |",
        f"| Repeat | {_repeat_in_words(report)} |",
        "",
        "## What it cost",
        "",
        "| Number | Value | What it means |",
        "|---|---:|---|",
        f"| Time | {report['seconds']:.1f} seconds | Making the stores and writing the files |",
        *_worker_rows(report),
        f"| Peak memory, making it | {_megabytes(report['peak_memory_bytes_while_generating'])} "
        "| The most memory held at any moment, Python itself included |",
        f"| Peak memory, all of it | {_megabytes(report['peak_memory_bytes'])} "
        "| The same with measuring the run included |",
        f"| Disk space | {_megabytes(report['disk_bytes'])} | All tables of both layers |",
        f"| Disk space per store-year | {_megabytes(report['disk_bytes_per_store_year'])} "
        "| What one store for 365 days would take at this rate. A short run overstates it, "
        "because every file has a fixed part |",
        "",
        "## Rows in each table",
        "",
        "| File | Rows |",
        "|---|---:|",
        *(f"| {name} | {count:,} |" for name, count in report["rows"].items()),
        "",
        measures.to_markdown(),
    ]
    return "\n".join(lines)


def _worker_rows(report: dict[str, object]) -> list[str]:
    """Two more rows for a run whose stores were made several at a time."""
    if report["jobs"] == 1:
        return []
    return [
        f"| Stores made | {report['jobs']} at a time | Each in a process of its own. The two "
        "memory rows below count this process only, which wrote the files |",
        "| Peak memory, one worker "
        f"| {_megabytes(report['peak_memory_bytes_of_the_largest_worker'])} "
        "| The most that one of those processes held. Together they held at most that many "
        "times this |",
    ]


def summary(run_dir: Path, report: dict[str, object]) -> str:
    """The few lines the command prints."""
    seen, true = report["measures"]["observed"], report["measures"]["hidden"]
    settings = report["settings"]
    return "\n".join(
        [
            f"Made {settings['stores']} generated stores over {settings['days']} days "
            f"in {report['seconds']:.1f} seconds.",
            f"  Folder: {run_dir}",
            f"  Size: {sum(report['rows'].values()):,} rows, {_megabytes(report['disk_bytes'])} "
            f"on disk, {_megabytes(report['peak_memory_bytes'])} of memory at the peak",
            f"  In it: {true['requests']:,} requests, {seen['units_sold']:,} units sold, "
            f"{true['walk_aways']:,} shoppers who left with nothing",
            f"  Repeat: {_repeat_in_words(report)}",
            f"  Fingerprint: {report['fingerprint']}",
            "  Read run_report.md in that folder for the rest.",
        ]
    )


def _repeat_in_words(report: dict[str, object]) -> str:
    repeat = report["repeat"]
    if repeat is None:
        return "not checked (add --check-repeat to make the run twice)"
    if repeat["same"]:
        return "made twice, with the same fingerprint both times"
    differing = ", ".join(repeat["tables_that_differ"])
    return f"NOT the same the second time. Tables that differ: {differing}"


def _in_words(name: str, value: object, own_range: bool = False) -> str:
    """The value of a setting for someone who does not read Python."""
    if name == "styles" and value is None:
        return "drawn for each store" if own_range else "as many as fit how busy each store is"
    if name == "markdown_response_share" and value is None:
        return "the world's own"
    return {True: "on", False: "off"}[value] if isinstance(value, bool) else str(value)


def _megabytes(size: float) -> str:
    return f"{size / 1e6:,.1f} MB"


def _whole_number_above_zero(text: str) -> int:
    number = int(text)
    if number < 1:
        raise argparse.ArgumentTypeError(f"{text} is not a whole number above zero")
    return number


def _write(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
