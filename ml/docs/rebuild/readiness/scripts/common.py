# ruff: noqa: ANN001, ANN003, ANN201, ANN202, B023, B905, E501, E731, E741
"""Shared pieces. Nothing here fits anything: a signal is ranked as it is, never combined or tuned."""

import os
import warnings
from datetime import timedelta
from pathlib import Path

import polars as pl

warnings.filterwarnings("ignore", category=DeprecationWarning)
ROOT = Path("data/synthetic_v1")
RUNS = tuple(os.environ.get("READY_RUNS", "ready-2203,ready-2309,ready-2411").split(","))
KEY = ["run_id", "store_id"]
V = [*KEY, "variant_id"]


def table(name, runs=RUNS, layer="observed"):
    """All the rows of one table. Empty when no run has a row of it."""
    files = [ROOT / r / layer / f"synthetic_{layer}_{name}.parquet" for r in runs]
    files = [f for f in files if f.exists()]
    return pl.concat([pl.scan_parquet(f) for f in files], how="diagonal_relaxed") if files else None


def hidden(name, runs=RUNS):
    return table(name, runs, "hidden")


def auc(frame, signal, truth):
    """Chance that a true case has a higher signal than a false one. 0.5 says nothing."""
    d = frame.select(
        s=pl.col(signal).cast(pl.Float64), y=pl.col(truth).cast(pl.Boolean)
    ).drop_nulls()
    yes = d["y"].sum()
    no = d.height - yes
    if not yes or not no:
        return None
    ranks = d["s"].rank("average")
    return (ranks.filter(d["y"]).sum() - yes * (yes + 1) / 2) / (yes * no)


def auc_within(frame, signal, truth, by=KEY, least=5):
    """The same inside each shop, then the middle shop: what is left when no shop is told apart."""
    values = []
    for part in frame.partition_by(by):
        yes = part[truth].cast(pl.Int64).sum()
        if yes >= least and part.height - yes >= least:
            a = auc(part, signal, truth)
            if a is not None:
                values.append(a)
    values.sort()
    return (values[len(values) // 2], len(values)) if values else (None, 0)


def show(title, frame, rows=60):
    print(f"\n## {title}", flush=True)
    print(" | ".join(frame.columns))
    for row in frame.head(rows).rows():
        print(" | ".join(f"{x:,.3f}" if isinstance(x, float) else str(x) for x in row))


def signals(title, frame, truth, names):
    """One line for each signal."""
    rows = []
    for n in names:
        a, (w, k) = auc(frame, n, truth), auc_within(frame, n, truth)
        rows.append({"signal": n, "auc_all": a, "auc_in_middle_shop": w, "shops": k})
    share = frame[truth].cast(pl.Float64).mean()
    show(f"{title}: {frame.height:,} cases, {100 * share:.2f} of 100 true", pl.DataFrame(rows))


def first_day(runs=RUNS):
    return (
        table("store_days", runs)
        .group_by(KEY)
        .agg(start=pl.col("day").min(), end=pl.col("day").max())
        .collect()
    )


def cutoffs(after=(150, 270, 390, 510, 630), runs=RUNS):
    """Evenings on which a forecast is made, for each shop that is still there."""
    days = first_day(runs)
    parts = [days.with_columns(cut=pl.col("start") + timedelta(days=n), n=pl.lit(n)) for n in after]
    return pl.concat(parts).filter(pl.col("cut") < pl.col("end"))


def wishes(runs=RUNS):
    """Everybody's first wish, met or not, from the project's own answer key (truth.py), with the shop's day."""
    from jambo_ml.simulate.truth import first_wishes, local_day

    parts = []
    for r in runs:
        folder = ROOT / r
        parts.append(
            first_wishes(folder)
            .with_columns(day=local_day(folder), run_id=pl.lit(r))
            .select(*KEY, "day", variant_id="first_choice", got="fulfilled_variant")
        )
    return pl.concat(parts)


def middle(frame, a, b, least=20, by=KEY):
    """Rank agreement of two columns inside each shop, then the middle shop."""
    v = [
        p.select(pl.corr(a, b, method="spearman")).item()
        for p in frame.partition_by(by)
        if p.height >= least
    ]
    v = sorted(x for x in v if x is not None and x == x)
    return (round(v[len(v) // 2], 3), len(v)) if v else (None, 0)
