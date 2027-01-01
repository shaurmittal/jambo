"""Every attack on one run, in one table.

    uv run python -m jambo_ml.simulate.audit.check --run <a run's name or folder>

It exports the run to a temporary folder, attacks the export, and marks the guesses with the
hidden layer. With --twin <another run of the same seed> it also asks what the two give away
together. It ends with exit code 1 when anything leaks.
"""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path
from tempfile import TemporaryDirectory

from jambo_ml.paths import DATA_DIR
from jambo_ml.simulate.audit import attacks, fitted
from jambo_ml.simulate.audit.tables import Export, Result, Truth
from jambo_ml.simulate.export import export_run

RUNS_DIR = DATA_DIR / "synthetic_v1"


def attack_run(run_dir: Path, *, twin: Path | None = None, fits: bool = True) -> list[Result]:
    """Export the run and try everything on the export."""
    truth = Truth(run_dir)
    with TemporaryDirectory(prefix="audit-") as folder:
        root = Path(folder)
        export = Export(export_run(run_dir, root / "whole"))
        moment = attacks.awkward_moment(run_dir)
        cut = Export(export_run(run_dir, root / "cut", as_of=moment))
        results = [
            attacks.skipped_numbers(export),
            attacks.order_in_the_files(export),
            attacks.pointers_to_the_unseen(export),
            attacks.cut_at_a_moment(export, cut, moment),
            attacks.the_record_explains_itself(export),
            attacks.the_cash_explains_itself(export),
            attacks.words_from_the_hidden_layer(export),
            attacks.true_deliveries(export, truth),
            attacks.when_a_late_order_comes(export, truth),
            attacks.when_an_order_in_trouble_comes(export, truth),
        ]
        if fits:
            results += fitted.lost_shoppers(export, truth)
            results += fitted.second_choices(export, truth)
        results.append(attacks.small_seed(export))
        if twin is not None:
            other = Export(export_run(twin, root / "other"))
            results.append(attacks.lost_shoppers_from_a_twin(export, truth, other))
    return results


def _number(value: float | None) -> str:
    if value is None:
        return "-"
    return f"{value:,}" if isinstance(value, int) else f"{value:.4f}"


def as_table(results: Sequence[Result]) -> str:
    """The table in Markdown, and under it what each attack asked."""
    lines = ["| Attack | Counted in | Score | Honest | Verdict |", "|---|---|---:|---:|---|"]
    lines += [
        f"| {r.attack} | {r.unit} | {_number(r.score)} | {_number(r.honest)} | {r.verdict} |"
        for r in results
    ]
    lines += ["", *(f"- **{r.attack}.** {r.question} {r.detail}" for r in results)]
    return "\n".join(lines)


def _find(run: str) -> Path:
    for folder in (RUNS_DIR / run, Path(run)):
        if folder.is_dir():
            return folder
    raise ValueError(f"There is no run called {run} in {RUNS_DIR}, and no folder at that path")


def main(argv: Sequence[str] | None = None) -> int:
    """Print the table. The answer is 1 when anything leaks, so that a script can stop on it."""
    parser = argparse.ArgumentParser(description="Attack an export of a generated run.")
    parser.add_argument("--run", required=True, help="the run, with its hidden folder")
    parser.add_argument("--twin", help="another run of the same seed with other settings")
    parser.add_argument("--no-fits", action="store_true", help="leave out what takes a fit")
    given = parser.parse_args(argv)
    try:
        run, twin = _find(given.run), None if given.twin is None else _find(given.twin)
        results = attack_run(run, twin=twin, fits=not given.no_fits)
    except ValueError as error:
        parser.error(str(error))
    print(as_table(results))
    return int(any(r.verdict == "leaks" for r in results))


if __name__ == "__main__":
    sys.exit(main())
