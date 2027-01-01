"""How many shoppers the answer key (truth.py) leaves out, in one generated run. From ml/:

uv run python docs/rebuild/challenge/scripts/left_out.py data/synthetic_v1/leak1301
"""

import sys
from pathlib import Path

import polars as pl

from jambo_ml.simulate.truth import daily_true_demand

run = Path(sys.argv[1])
walked = pl.read_parquet(run / "hidden" / "synthetic_hidden_walked_out.parquet")
outcomes = pl.read_parquet(run / "hidden" / "synthetic_hidden_outcomes.parquet")
key = daily_true_demand(run, level="style_color")["first_choice_requests"].sum()
print("columns of walked_out:", walked.columns)
print("answer key, first choices:", key, "| walked out or not found:", walked.height)
print(walked.group_by("why").agg(pl.len(), pl.col("was_there").sum()))
# The number of a visit is only its own within one shop.
both = walked.join(outcomes, on=["store_id", "event_id"], how="semi").height
print(f"of those, with a row in outcomes too: {both}")
print(
    f"left out of the key: {100 * (walked.height - both) / (key + walked.height - both):.1f} of 100"
)
shops = (
    outcomes.group_by("store_id")
    .agg(asked=pl.len())
    .join(walked.group_by("store_id").agg(gone=pl.len()), on="store_id", how="left")
    .with_columns(pl.col("gone").fill_null(0))
    .with_columns(share=100 * pl.col("gone") / (pl.col("asked") + pl.col("gone")))
    .sort("share")
)
print(shops)
for name in ("day", "at"):
    if name in walked.columns:
        month = (
            walked.group_by(pl.col(name).dt.month().alias("month")).agg(gone=pl.len()).sort("month")
        )
        print(month)
        break
