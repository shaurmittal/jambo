"""Compare invoices, payments and orders on exactly the same mistyped receipts."""

import argparse
import json
from pathlib import Path

import polars as pl

from jambo_ml.simulate.audit.attacks import _delivery_references, true_units_from_the_books
from jambo_ml.simulate.audit.tables import Export, Truth


def estimates(export: Export) -> pl.DataFrame:
    """Use a single matching invoice already visible by the last observed payment."""
    keys = ["store_id", "reference"]
    postings = export.table("postings")
    paid = (
        postings.filter(pl.col("kind") == "payment")
        .group_by(keys)
        .agg(paid_at=pl.col("available_at").max())
    )
    bills = (
        postings.filter(pl.col("kind") == "invoice")
        .join(paid, on=keys)
        .filter(pl.col("available_at") <= pl.col("paid_at"))
        .group_by(keys)
        .agg(count=pl.len(), billed=pl.col("cents").first())
        .filter(pl.col("count") == 1)
    )
    credits = (
        postings.filter(pl.col("kind") == "credit")
        .join(paid, on=keys)
        .filter(pl.col("available_at") <= pl.col("paid_at"))
        .group_by(keys)
        .agg(credited=pl.col("cents").sum())
    )
    units = (
        _delivery_references(export)
        # Count all receipts before limiting the comparison to paid, matched ones.
        .with_columns(split=pl.len().over("store_id", "order_id") > 1)
        .join(bills, on=keys)
        .join(credits, on=keys, how="left")
        .select(
            "store_id",
            "split",
            observed_event_id="event_id",
            from_net_invoice=(
                (pl.col("billed") - pl.col("credited").fill_null(0)) / pl.col("unit_cost_cents")
            )
            .round()
            .cast(pl.Int64),
            from_invoice=(pl.col("billed") / pl.col("unit_cost_cents")).round().cast(pl.Int64),
        )
    )
    joined = true_units_from_the_books(export).join(
        units, on=["store_id", "observed_event_id"], how="left", validate="1:1"
    )

    # Retrospective, like the order control. Never choose the rule from hidden errors.
    return joined.with_columns(
        from_split_rule=pl.when(pl.col("split"))
        .then(pl.col("from_net_invoice"))
        .otherwise(pl.col("from_order")),
        from_split_gross=pl.when(pl.col("split"))
        .then(pl.col("from_invoice"))
        .otherwise(pl.col("from_order")),
    )


def breakdown(matched: pl.DataFrame) -> dict[str, int]:
    """Split discordant pairs. A match is not proof that the payment used that source."""
    answer = matched["true_units"]
    paid = matched["from_payment"] == answer
    order = matched["from_order"] == answer
    gross = matched["from_invoice"] == answer
    net = matched["from_net_invoice"] == answer
    wins = paid & ~order
    return {
        "payment_only_vs_order": int(wins.sum()),
        "order_only_vs_payment": int((order & ~paid).sum()),
        "explained_by_invoice": int((wins & gross).sum()),
        "explained_by_credit": int((wins & ~gross & net).sum()),
        "neither_bill_nor_order": int((wins & ~gross & ~net).sum()),
    }


def measure(export: Export, truth: Truth) -> dict[str, int]:
    keys = ["store_id", "observed_event_id"]
    guesses = estimates(export)
    errors = truth.table("receipt_errors").select(*keys, "true_units")
    paid = guesses.join(errors, on=keys, validate="1:1")
    matched = paid.filter(pl.col("from_invoice").is_not_null())
    counts = {
        name: int((matched[name] == matched["true_units"]).sum())
        for name in (
            "from_order",
            "from_invoice",
            "from_net_invoice",
            "from_split_rule",
            "from_split_gross",
            "from_payment",
        )
    }
    return {"paid_errors": paid.height, "matched": matched.height, **counts, **breakdown(matched)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export", required=True, type=Path)
    parser.add_argument("--run", required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(measure(Export(args.export), Truth(args.run))))


if __name__ == "__main__":
    main()
