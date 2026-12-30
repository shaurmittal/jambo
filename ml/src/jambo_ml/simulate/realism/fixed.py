"""Which recorded numbers are the same in every store?

    uv run python -m jambo_ml.simulate.realism.fixed --runs <run folder> ...

A model can learn such a number by heart, and a real store has another one. This reads only the
manifests, so it cannot see a number that is written in the code and not recorded. The list of
those is docs/realism/RANDOMISATION.md.
"""

import argparse
import json
from collections import defaultdict
from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import Final

FEW_VALUES: Final = 10
# Under these names the next level is one entry per supplier, and its name is no number's name.
PER_SUPPLIER: Final = (
    "supplier_terms",
    "billing_rules",
    "carton_terms",
    "supplier_habits",
    "net_days",
)


def _numbers(value: object, name: str) -> Iterator[tuple[str, float]]:
    if isinstance(value, dict):
        one_each = name.split(".")[-1] in PER_SUPPLIER
        for key, part in value.items():
            yield from _numbers(part, f"{name}.{'*' if one_each else key}")
    elif isinstance(value, list):
        for part in value:
            yield from _numbers(part, name)
    elif isinstance(value, int | float) and not isinstance(value, bool):
        yield name, value


def values_per_number(stores: Sequence[dict]) -> dict[str, tuple[float, ...]]:
    """Every number that the manifest records for a store, with all the values it has."""
    found: dict[str, set[float]] = defaultdict(set)
    for store in stores:
        for part in ("interim", "resolved"):
            for name, value in _numbers(store["source"].get(part) or {}, part):
                found[name].add(value)
    return {name: tuple(sorted(found[name])) for name in sorted(found)}


def markdown(values: dict[str, tuple[float, ...]], stores: int) -> str:
    """The numbers with one value, and the ones with a few. A number with many is left out."""
    lines = [f"# Recorded numbers in {stores:,} stores", "", "Generated data, no real store.", ""]
    for title, least, most in (
        ("The same in every store", 1, 1),
        ("A few values", 2, FEW_VALUES),
    ):
        lines += [f"## {title}", "", "| Number | Values |", "|---|---|"]
        lines += [
            f"| {name} | {', '.join(f'{value:g}' for value in seen)} |"
            for name, seen in values.items()
            if least <= len(seen) <= most
        ]
        lines.append("")
    return "\n".join(lines)


def main(arguments: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, nargs="+", required=True)
    stores = [
        store
        for run in parser.parse_args(arguments).runs
        for store in json.loads((run / "manifest.json").read_text(encoding="utf-8"))["scenario"][
            "stores"
        ]
    ]
    print(markdown(values_per_number(stores), len(stores)))


if __name__ == "__main__":
    main()
