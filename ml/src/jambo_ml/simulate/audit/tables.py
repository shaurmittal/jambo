"""What an attack may read (an export) and what its guess is scored with (the hidden layer).

The two are different classes on purpose. The first half of an attack is handed an Export and
nothing else, so a good score can only come from what a store's own systems show.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import Final, Literal

import polars as pl

from jambo_ml.simulate.export import EXPORTED, EXPORTED_WITH_ROWS
from jambo_ml.simulate.observations.hidden import LATER_ASK
from jambo_ml.simulate.truth import hidden_table
from jambo_ml.simulate.weekly import observed_table

VARIANT: Final = ["store_id", "variant_id"]
VARIANT_DAY: Final = ["store_id", "variant_id", "day"]


class Export:
    """The tables of one export, read once each."""

    def __init__(self, folder: Path) -> None:
        for forbidden in ("hidden", "manifest.json", "run_report.json", "run_report.md"):
            if (folder / forbidden).exists():
                raise ValueError(f"{folder} has {forbidden}, so it is a run and not an export")
        self.folder = folder
        self.table = cache(self._read)

    def _read(self, name: str) -> pl.DataFrame:
        return observed_table(self.folder, name).collect()

    def names(self) -> list[str]:
        """Every table in the folder, also one that nobody expected."""
        files = sorted((self.folder / "observed").iterdir())
        return [file.stem.removeprefix("synthetic_observed_") for file in files]

    def expected(self) -> dict[str, Sequence[str]]:
        """The tables an export has, and their columns. Some are there only when they have a row."""
        there = self.names()
        more = {name: columns for name, columns in EXPORTED_WITH_ROWS.items() if name in there}
        return {**EXPORTED, **more}


class Truth:
    """The hidden layer of the run that the export was made from. For scoring only."""

    def __init__(self, run_dir: Path) -> None:
        self.run_dir = run_dir
        self.table = cache(self._read)

    def _read(self, name: str) -> pl.DataFrame:
        return hidden_table(self.run_dir, name).collect()

    def wishes(self) -> pl.DataFrame:
        """The outcomes, with what each shopper had wanted, also when it was not on the wall.

        With on_the_wall some ask for another shoe than they came for. Whoever left without a word
        has a row here too, with nothing that they asked for.
        """
        asked = self.table("outcomes")
        try:
            other = self.table("not_on_the_wall")
        except FileNotFoundError:  # only a run with such a wish has the table
            return asked.with_columns(wanted="first_choice")
        person = ["store_id", "event_id"]
        silent = other.filter(pl.col("asked_for").is_null()).select(*person, "at", "wanted")
        asked = asked.join(other.select(*person, "wanted"), on=person, how="left").with_columns(
            pl.coalesce("wanted", "first_choice")
        )
        return pl.concat([asked, silent], how="diagonal")

    def rung_up_wrong(self) -> pl.DataFrame:
        """The sales whose row names another size or colour than the one that left the shop."""
        ids = ["store_id", "observed_event_id"]
        try:
            return self.table("wrong_rings").select(ids)
        except FileNotFoundError:  # only a run with such a sale has the table
            return (
                self.table("outcomes").select("store_id", observed_event_id="sale_event_id").clear()
            )


def with_local_day(rows: pl.DataFrame, stores: pl.DataFrame) -> pl.DataFrame:
    """Add the store's own day of `at`. An evening in Vancouver is already tomorrow in UTC."""
    zones = stores.select("store_id", "timezone")
    parts = [
        part.with_columns(day=pl.col("at").dt.convert_time_zone(zone).dt.date())
        for (zone,), part in rows.join(zones, on="store_id").group_by("timezone")
    ]
    empty = rows.clear().with_columns(timezone=pl.lit("", pl.String), day=pl.lit(None, pl.Date))
    return (pl.concat(parts) if parts else empty).drop("timezone")


def first_asks(outcomes: pl.DataFrame) -> pl.DataFrame:
    """The hidden requests without those of people who come again or bring something back.

    With comes_again somebody can ask for one pair on several days, and with exchanges they can ask
    for another size of what they bring back. That is one person with one wish, and only the first
    time counts.
    """
    return outcomes.filter(~pl.col("event_id").str.contains(LATER_ASK))


def first_wishes(outcomes: pl.DataFrame) -> pl.DataFrame:
    """One row per person: the first thing they asked for. nothing: they left without anything.

    With baskets somebody can want two things, and the id of the second ends in /2. Who got one of
    the two did not leave with nothing. With on_the_wall somebody can ask for the second alone.
    """
    person = pl.col("event_id").str.strip_suffix("/2")
    return (
        first_asks(outcomes)
        .with_columns(
            nothing=pl.col("fulfilled_variant").is_null().all().over("store_id", person),
        )
        .filter(
            (pl.col("event_id") == person)
            | ~person.is_in(pl.col("event_id").implode()).over("store_id")
        )
    )


Verdict = Literal["leaks", "holds", "nothing to test"]


@dataclass(frozen=True)
class Result:
    """How one attack did."""

    attack: str
    question: str
    unit: str  # what the two numbers count
    score: float | None
    honest: float | None  # what a method without the side door reaches on the same question
    verdict: Verdict
    detail: str = ""


def count_result(attack: str, question: str, found: int, detail: str = "") -> Result:
    """An attack that looks for something that must never be there. One case is a leak."""
    return Result(attack, question, "cases", found, 0, "leaks" if found else "holds", detail)


def compared(
    attack: str,
    question: str,
    unit: str,
    score: float | None,
    honest: float | None,
    margin: float,
    detail: str = "",
) -> Result:
    """An attack that has to beat an honest method by more than the margin to be a leak."""
    if score is None or honest is None:
        return Result(attack, question, unit, score, honest, "nothing to test", detail)
    verdict: Verdict = "leaks" if score > honest + margin else "holds"
    return Result(attack, question, unit, score, honest, verdict, detail)
