"""Compare invoices, payments and orders on exactly the same mistyped receipts."""

import argparse
import json
from pathlib import Path

import polars as pl

from jambo_ml.simulate.audit.attacks import units_with_the_bills as estimates
from jambo_ml.simulate.audit.tables import Export, Truth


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
