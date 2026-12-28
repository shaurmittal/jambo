"""The command that makes the final dataset, with runs of one store and two days.

A dataset is many runs, each from a large random seed of its own and each in one split. The seeds
are in one private file. Nothing that is printed or that a model can read has them.
"""

import json
import re
import shutil
import subprocess
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import date
from pathlib import Path

import polars as pl
import pytest

from jambo_ml.simulate import generate, make_dataset
from jambo_ml.simulate.assembly import WorldOptions
from jambo_ml.simulate.export import export_run, exports_that_share_a_seed
from jambo_ml.simulate.generate import Settings
from jambo_ml.simulate.generate import make_dataset as make_run
from jambo_ml.simulate.make_dataset import exports_of, main
from jambo_ml.simulate.storage.parquet import read_manifest, run_fingerprint

COMMIT = "abc1234"
MONDAY = date(2026, 1, 5)
TINY = [
    *["--split", "train=2", "--split", "test=1", "--stores", "1", "--days", "2"],
    *["--first-day", "2026-01-05", "--styles", "4", "--no-returns"],
]


@dataclass
class Bench:
    """A place for datasets, and the commit the code is said to be at."""

    root: Path
    capsys: pytest.CaptureFixture[str]

    def call(self, command: str, *more: str, name: str = "first") -> tuple[int, str]:
        exit_code = main([command, "--name", name, "--root", str(self.root), *more])
        said = self.capsys.readouterr()
        text = said.out + said.err
        for seed in self.seeds(name):
            assert seed not in text
        return exit_code, text

    def refused(self, command: str, *more: str, name: str = "first") -> str:
        exit_code, text = self.call(command, *more, name=name)
        assert exit_code == 2
        return text

    def plan_file(self, name: str = "first") -> Path:
        return self.root / name / "private" / "plan.json"

    def plan(self, name: str = "first") -> dict:
        return json.loads(self.plan_file(name).read_text(encoding="utf-8"))

    def change(self, change: Callable[[dict], None], name: str = "first") -> None:
        plan = self.plan(name)
        change(plan)
        self.plan_file(name).write_text(json.dumps(plan), encoding="utf-8")

    def seeds(self, name: str = "first") -> list[str]:
        return (
            [run["seed"] for run in self.plan(name)["runs"]]
            if self.plan_file(name).exists()
            else []
        )

    def run_dir(self, number: int) -> Path:
        return self.root / "first" / "private" / "runs" / f"run-{number:03}"

    @property
    def exports(self) -> Path:
        return self.root / "first" / "exports"


@pytest.fixture
def bench(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> Bench:
    at_commit(monkeypatch, COMMIT)
    return Bench(tmp_path / "datasets", capsys)


def at_commit(monkeypatch: pytest.MonkeyPatch, commit: str) -> None:
    monkeypatch.setattr(make_dataset, "current_commit", lambda: commit)
    monkeypatch.setattr("jambo_ml.simulate.core.run.current_commit", lambda: commit)


@pytest.fixture
def made(bench: Bench) -> Bench:
    assert bench.call("plan", *TINY)[0] == 0
    assert bench.call("make")[0] == 0
    return bench


def files_in(folder: Path) -> dict[str, bytes]:
    return {
        path.relative_to(folder).as_posix(): path.read_bytes()
        for path in folder.rglob("*")
        if path.is_file()
    }


# --- Plan ---


def test_a_plan_draws_one_large_seed_for_each_run_and_puts_each_run_in_one_split(
    bench: Bench,
) -> None:
    exit_code, said = bench.call("plan", *TINY)
    assert exit_code == 0
    assert "3 runs" in said
    plan = bench.plan()
    assert [(run["name"], run["split"], run["part"]) for run in plan["runs"]] == [
        ("run-001", "train", "part-001"),
        ("run-002", "train", "part-002"),
        ("run-003", "test", "part-001"),
    ]
    seeds = [int(seed) for seed in bench.seeds()]
    assert len(set(seeds)) == 3
    assert all(2**100 < seed < 2**128 for seed in seeds)
    assert (plan["commit"], plan["stores"], plan["days"]) == (COMMIT, 1, 2)
    assert plan["options"]["styles"] == 4 and plan["options"]["returns"] is False
    assert not bench.exports.exists()


def test_two_plans_have_no_seed_in_common(bench: Bench) -> None:
    for name in ("first", "second"):
        bench.call("plan", *TINY, name=name)
    assert not set(bench.seeds("first")) & set(bench.seeds("second"))


def test_only_its_owner_can_read_the_plan(bench: Bench) -> None:
    bench.call("plan", *TINY)
    assert bench.plan_file().stat().st_mode & 0o077 == 0


def test_a_plan_is_never_replaced(bench: Bench) -> None:
    bench.call("plan", *TINY)
    before = bench.plan_file().read_bytes()
    assert "already" in bench.refused("plan", *TINY)
    assert bench.plan_file().read_bytes() == before


@pytest.mark.parametrize("commit", ["abc1234-dirty", "unknown"])
def test_changed_code_cannot_make_a_plan(
    bench: Bench, monkeypatch: pytest.MonkeyPatch, commit: str
) -> None:
    at_commit(monkeypatch, commit)
    assert "commit" in bench.refused("plan", *TINY)
    assert not bench.plan_file().exists()


@pytest.mark.parametrize("name", ["../up", "a b", "", "my-seed-7", "A"])
def test_a_name_has_to_be_a_plain_one(bench: Bench, name: str) -> None:
    assert "name" in bench.refused("plan", *TINY, name=name)


@pytest.mark.parametrize("splits", [["train=0"], ["train"], ["train=2", "train=1"], ["../a=1"]])
def test_a_split_has_a_plain_name_and_a_number_of_runs(bench: Bench, splits: list[str]) -> None:
    given = [word for split in splits for word in ("--split", split)]
    with pytest.raises(SystemExit) as stopped:
        bench.call("plan", *given, "--stores", "1", "--days", "2", "--first-day", "2026-01-05")
    assert stopped.value.code == 2


def test_a_place_that_git_would_commit_is_refused(
    bench: Bench, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    assert "git" in bench.refused("plan", *TINY)
    assert not (bench.root / "first").exists()
    (tmp_path / ".gitignore").write_text("/datasets/\n")
    assert bench.call("plan", *TINY)[0] == 0


# --- Make ---


def test_every_run_is_made_exported_and_written_down(made: Bench) -> None:
    for run in made.plan()["runs"]:
        run_dir = made.root / "first" / "private" / "runs" / run["name"]
        export = made.exports / run["split"] / run["part"]
        assert run["made"]["fingerprint"] == run_fingerprint(run_dir)
        note = json.loads((export / "export.json").read_text())
        assert run["made"]["export_fingerprint"] == note["fingerprint"]
        assert str(read_manifest(run_dir)["seed"]) == run["seed"]
        assert (run_dir / "run_report.json").is_file()
    assert exports_that_share_a_seed(sorted(made.exports.glob("*/part-*"))) == []


def test_nothing_that_a_model_can_read_has_a_seed_or_the_name_of_a_run(made: Bench) -> None:
    secrets = [*made.seeds()]
    for run in made.plan()["runs"]:
        secrets += [run["name"], run["made"]["fingerprint"]]
    for path, content in files_in(made.exports).items():
        for secret in secrets:
            assert secret.encode() not in content, (path, "gives a run away")
            assert secret not in path


def test_no_value_that_a_store_could_see_has_a_seed_in_it(made: Bench) -> None:
    """A Parquet file is packed, so a search through its bytes alone would miss a value."""
    forms = set()
    for seed in map(int, made.seeds()):
        # Whole, in letters and digits, and cut to what a 64-bit column can hold.
        forms |= {str(seed), f"{seed:x}", str(seed % 2**64), str(seed % 2**63), str(seed)[:12]}
    looked_at = 0
    for path in made.exports.rglob("*.parquet"):
        table = pl.read_parquet(path)
        for name in table.columns:
            values = table[name].cast(pl.String)
            for form in forms:
                assert form not in name
                assert not values.str.contains(form, literal=True).any(), (path, name)
            looked_at += 1
    assert looked_at > 3 * 50


def test_a_fingerprint_is_worked_out_once_for_each_run(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    """It is the slowest step after making the stores: 7 minutes for 32 wide ones on one core."""
    asked = []

    def counted(run_dir: Path, jobs: int = 1) -> str:
        asked.append(run_dir.name)
        return run_fingerprint(run_dir, jobs)

    for module in (generate, make_dataset):
        monkeypatch.setattr(module, "run_fingerprint", counted)
    bench.call("plan", *TINY)
    bench.call("make")
    assert asked == ["run-001", "run-002", "run-003"]


def test_a_finished_dataset_is_left_as_it_is(made: Bench) -> None:
    before = files_in(made.root)
    exit_code, said = made.call("make")
    assert exit_code == 0 and "3 of 3" in said
    assert files_in(made.root) == before


def stop_after(monkeypatch: pytest.MonkeyPatch, runs: int, name: str) -> None:
    """The computer is switched off when one of the steps is asked for the time after these."""
    step, calls = getattr(make_dataset, name), []

    def stopping(*given: object, **named: object) -> object:
        calls.append(1)
        if len(calls) > runs:
            raise KeyboardInterrupt
        return step(*given, **named)

    monkeypatch.setattr(make_dataset, name, stopping)


@pytest.mark.parametrize("step", ["make_with_reports", "export_run"])
def test_a_dataset_that_was_stopped_goes_on_and_ends_the_same(
    bench: Bench, tmp_path: Path, step: str
) -> None:
    bench.call("plan", *TINY)
    shutil.copytree(bench.root, tmp_path / "whole")
    with pytest.MonkeyPatch.context() as patch:
        at_commit(patch, COMMIT)
        stop_after(patch, 1, step)
        with pytest.raises(KeyboardInterrupt):
            bench.call("make")
    assert [run["made"] is not None for run in bench.plan()["runs"]] == [True, False, False]
    first = bench.plan()["runs"][0]
    assert bench.call("make")[0] == 0
    assert bench.plan()["runs"][0] == first

    whole = Bench(tmp_path / "whole", bench.capsys)
    assert whole.call("make")[0] == 0
    codes = [
        [
            (run["made"]["fingerprint"], run["made"]["export_fingerprint"])
            for run in one.plan()["runs"]
        ]
        for one in (bench, whole)
    ]
    assert codes[0] == codes[1]


def test_half_a_run_is_made_again(bench: Bench) -> None:
    bench.call("plan", *TINY)
    half = bench.run_dir(1)
    (half / "observed").mkdir(parents=True)
    (half / "observed" / "synthetic_observed_sales.parquet").write_bytes(b"half")
    (bench.exports / "train" / ".unfinished-export-x").mkdir(parents=True)
    assert bench.call("make")[0] == 0
    assert sorted(path.name for path in (bench.exports / "train").iterdir()) == [
        "part-001",
        "part-002",
    ]


def test_half_a_report_is_made_again(bench: Bench) -> None:
    """Stopped while the reports were written: the run is whole, and its first report is not."""
    bench.call("plan", *TINY)
    options = WorldOptions(styles=4, returns=False)
    settings = Settings(int(bench.seeds()[0]), 1, 2, MONDAY, options)
    make_run(settings, "run-001", bench.run_dir(1).parent)
    (bench.run_dir(1) / "run_report.json").write_text('{"run_id": "ru')
    assert bench.call("make")[0] == 0
    assert (bench.run_dir(1) / "run_report.md").is_file()


def test_too_little_disk_stops_it_before_a_run(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    bench.call("plan", *TINY)
    usage = shutil.disk_usage(bench.root)
    left = iter([10**12, 6 * 10**9, 10**6])
    monkeypatch.setattr(
        make_dataset.shutil, "disk_usage", lambda _: usage._replace(free=next(left))
    )
    exit_code, said = bench.call("make", "--keep-free-gb", "1")
    assert exit_code == 3
    assert "disk" in said and "2 of 3" in said
    assert [run["made"] is not None for run in bench.plan()["runs"]] == [True, True, False]
    monkeypatch.undo()


@pytest.mark.parametrize("commit", ["def5678", "abc1234-dirty", "unknown"])
def test_other_code_than_the_plans_makes_nothing(
    bench: Bench, monkeypatch: pytest.MonkeyPatch, commit: str
) -> None:
    bench.call("plan", *TINY)
    at_commit(monkeypatch, commit)
    for command in ("make", "check"):
        assert "commit" in bench.refused(command)
    assert not bench.run_dir(1).exists()


def test_a_longer_name_of_the_same_commit_is_the_same(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    bench.call("plan", *TINY)
    at_commit(monkeypatch, COMMIT + "9")
    assert bench.call("make")[0] == 0


@pytest.mark.parametrize(
    "change",
    [
        lambda plan: plan.update(days=3),
        lambda plan: plan.update(start_up_days=0),
        lambda plan: plan["options"].update(returns=True),
        # As large as the real ones, so that no folder's name can hold it.
        lambda plan: plan["runs"][0].update(seed=str(2**127)),
        lambda plan: plan["runs"][0].update(split="test"),
        lambda plan: plan["runs"][1].update(seed=plan["runs"][0]["seed"]),
        lambda plan: plan.update(commit="def5678"),
        lambda plan: plan["runs"].pop(),
    ],
)
def test_a_plan_that_somebody_edited_is_refused(
    bench: Bench, change: Callable[[dict], None]
) -> None:
    bench.call("plan", *TINY)
    bench.change(change)
    for command in ("make", "check", "report"):
        assert "edited" in bench.refused(command)


@pytest.mark.parametrize("other", ["seed", "days", "options"])
def test_a_run_that_is_not_the_plans_does_not_count(bench: Bench, other: str) -> None:
    """Somebody put another run in the place of the first one."""
    bench.call("plan", *TINY)
    options = WorldOptions(styles=4, returns=False)
    settings = Settings(int(bench.seeds()[0]), 1, 2, MONDAY, options)
    changed = {
        "seed": replace(settings, seed=42),
        "days": replace(settings, days=3),
        "options": replace(settings, options=WorldOptions(styles=4)),
    }[other]
    make_run(changed, "run-001", bench.run_dir(1).parent)
    assert "not the plan's" in bench.refused("make")
    assert bench.plan()["runs"][0]["made"] is None


def test_a_seed_that_another_dataset_has_is_refused(bench: Bench, tmp_path: Path) -> None:
    """A dataset that was copied and renamed shares every seed with the first one."""
    bench.call("plan", *TINY)
    assert bench.call("make")[0] == 0
    shutil.copytree(bench.root / "first" / "exports", bench.root / "second" / "exports")
    shutil.copytree(bench.root / "first" / "private", bench.root / "second" / "private")
    assert "share a seed" in bench.refused("make")


def test_only_one_command_at_a_time_works_on_a_dataset(bench: Bench) -> None:
    bench.call("plan", *TINY)
    with make_dataset.only_one(bench.root / "first"):
        assert "busy" in bench.refused("make")


def test_there_is_nothing_to_make_without_a_plan(bench: Bench) -> None:
    for command in ("make", "check", "report"):
        assert "no plan" in bench.refused(command)


# --- Check ---


def test_a_few_runs_made_again_are_the_same(made: Bench) -> None:
    before = files_in(made.root)
    exit_code, said = made.call("check", "--runs", "2")
    assert exit_code == 0
    assert re.search(r"2 runs .*the same", said)
    assert files_in(made.root) == before


@pytest.mark.parametrize("which", ["fingerprint", "export_fingerprint"])
def test_a_run_that_comes_out_different_is_found(made: Bench, which: str) -> None:
    made.change(lambda plan: plan["runs"][0]["made"].update({which: "0" * 64}))
    exit_code, said = made.call("check", "--runs", "1")
    assert exit_code == 1
    assert "run-001" in said and "NOT" in said


def test_a_check_needs_a_run_that_is_made(bench: Bench) -> None:
    bench.call("plan", *TINY)
    assert "No run" in bench.refused("check")


# --- Report ---


def test_the_report_has_the_size_and_settings_and_nothing_secret(made: Bench) -> None:
    exit_code, said = made.call("report")
    assert exit_code == 0
    plan = made.plan()
    for run in plan["runs"]:
        assert run["made"]["fingerprint"][:8] not in said
    assert "| train | 2 | 2 |" in said and "| test | 1 | 1 |" in said
    assert COMMIT in said and "`returns`: off" in said and "`styles`: 4" in said
    rows = sum(run["made"]["rows"]["sales"] for run in plan["runs"])
    assert f"| sales | {rows:,} |" in said
    assert "3 of 3 runs" in said


def test_the_report_of_half_a_dataset_says_so(bench: Bench) -> None:
    bench.call("plan", *TINY)
    assert "0 of 3 runs" in bench.call("report")[1]


# --- What a training script calls ---


def test_a_split_is_handed_over_whole(made: Bench) -> None:
    dataset = made.root / "first"
    train, test = (exports_of(dataset, split) for split in ("train", "test"))
    assert train.folders == (
        made.exports / "train" / "part-001",
        made.exports / "train" / "part-002",
    )
    assert test.folders == (made.exports / "test" / "part-001",)
    # It also works for somebody who was given the exports and nothing else.
    shutil.rmtree(dataset / "private")
    assert len(exports_of(dataset, "train").folders) == 2


def test_the_days_that_are_not_scored_go_along_with_the_data(bench: Bench) -> None:
    """A store finds its feet first. Those days are neither trained on nor tested on."""
    bench.call("plan", *TINY)
    assert bench.plan()["start_up_days"] == 90
    assert "| Start-up days, not trained or tested on | 90 |" in bench.call("report")[1]
    bench.call("plan", *TINY, "--start-up-days", "1", name="second")
    assert bench.call("make", name="second")[0] == 0
    split = exports_of(bench.root / "second", "train")
    assert split.start_up_days == 1
    assert split.first_scored_day == date(2026, 1, 6)


def test_an_unfinished_dataset_is_not_handed_over(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    bench.call("plan", *TINY)
    with pytest.raises(ValueError, match="not finished"):
        exports_of(bench.root / "first", "train")
    stop_after(monkeypatch, 1, "make_with_reports")
    with pytest.raises(KeyboardInterrupt):
        bench.call("make")
    with pytest.raises(ValueError, match="not finished"):
        exports_of(bench.root / "first", "train")


def test_a_split_that_does_not_exist_is_named(made: Bench) -> None:
    with pytest.raises(ValueError, match="test, train"):
        exports_of(made.root / "first", "validation")


def test_a_changed_or_missing_export_is_refused(made: Bench) -> None:
    dataset, part = made.root / "first", made.exports / "train" / "part-001"
    shutil.copy(
        made.exports / "test/part-001/observed/synthetic_observed_sales.parquet", part / "observed"
    )
    with pytest.raises(ValueError, match="changed"):
        exports_of(dataset, "train")
    shutil.rmtree(part)
    with pytest.raises(ValueError, match="missing"):
        exports_of(dataset, "train")


def test_two_exports_of_one_seed_are_refused_also_across_splits(made: Bench) -> None:
    """The same run in training and testing would give the answers away."""
    test_part = made.exports / "test" / "part-001"
    shutil.rmtree(test_part)
    export_run(made.run_dir(1), test_part)
    index = made.exports / "index.json"
    about = json.loads(index.read_text())
    about["splits"]["test"][0]["files"] = make_dataset._code_of_files(test_part)
    index.write_text(json.dumps(about))
    with pytest.raises(ValueError, match="share a seed"):
        exports_of(made.root / "first", "train")
