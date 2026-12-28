"""How many stores of a run show each optional form, counted as it acts and not as it is drawn.

A rule can be drawn and do nothing: a store that keeps its weekend factor may have a factor of
1, and a way of reacting to markdowns means nothing where shoppers never react. Row 4 of the
gate counts the draws. This counts what a model could see.
"""

import argparse
import json
from collections.abc import Sequence
from pathlib import Path

import polars as pl

from jambo_ml.simulate.realism.variety import profile_as_run
from jambo_ml.simulate.world.markdown import markdown_profile

MIXES = {
    (1, 1, 1, 1): "even",
    (7, 1, 1, 1): "mostly basic",
    (1, 7, 1, 1): "mostly fads",
    (1, 1, 7, 1): "mostly slow starts",
    (1, 1, 1, 7): "mostly seasonal",
}


def acting_forms(resolved: dict, weekend_weight: float, markdown_response: float) -> dict[str, str]:
    """The form of each mechanism that a store's days, prices and records really follow."""
    traffic, products = resolved["traffic_rules"], resolved["product_rules"]
    if not traffic["weekly"]:
        weekend = "like weekdays, switched off"
    elif weekend_weight == 1:
        weekend = "like weekdays, drawn so"
    else:
        weekend = "busier" if weekend_weight > 1 else "quieter"
    counts = traffic["counts"]
    if counts == "gamma_poisson":
        counts += f", shape {traffic['shape']:g}"
    if not markdown_response:
        reaction = "none, shoppers never react"
    elif products["response"] == "none":
        reaction = "none, by the store's rule"
    elif products["response"] == "threshold":
        reaction = f"from {products['threshold_bps'] / 100:g}% off"
    else:
        reaction = products["response"]
    flags = {name: "on" if on else "off" for name, on in resolved["operation_rules"].items()}
    return {
        "weekends": weekend,
        "year": traffic["annual"],
        "daily counts": counts,
        "markdowns": reaction,
        "styles": MIXES[tuple(products["mix"])],
        "trends": "on" if resolved["trends"] else "off",
        **flags,
    }


def count_forms(manifest: dict) -> pl.DataFrame:
    """Stores with each form, and their share of the requests a run expects."""
    rows = []
    for store in manifest["scenario"]["stores"]:
        source = store["source"]
        profile = profile_as_run(source["seed"], source["index"], source["options"])
        if profile.store_id != store["store_id"]:
            raise ValueError(f"{store['store_id']} is not the store of its index")
        shoppers, _ = markdown_profile(
            source["seed"],
            profile,
            store_product_rules=source["options"].get("store_product_rules", False),
            markdown_response_share=source["options"].get("markdown_response_share"),
        )
        forms = acting_forms(source["resolved"], profile.weekend_weight, shoppers.markdown_response)
        requests = source["resolved"]["weekly_requests"]
        rows += [(mechanism, form, requests) for mechanism, form in forms.items()]
    table = pl.DataFrame(rows, schema=["mechanism", "form", "requests"], orient="row")
    return (
        table.group_by("mechanism", "form")
        .agg(stores=pl.len(), requests=pl.col("requests").sum())
        .with_columns(requests=pl.col("requests") / pl.col("requests").sum().over("mechanism"))
        .sort("mechanism", "form")
    )


def markdown(runs: dict[int, pl.DataFrame]) -> str:
    """One row per form, one column per seed: stores, and their share of the requests."""
    names = sorted(
        {row for table in runs.values() for row in table.select("mechanism", "form").rows()}
    )
    cells = {
        (seed, mechanism, form): f"{stores} ({requests:.0%})"
        for seed, table in runs.items()
        for mechanism, form, stores, requests in table.rows()
    }
    lines = [
        "| Mechanism | Form | " + " | ".join(f"Seed {seed}" for seed in runs) + " |",
        "|---|---|" + "---:|" * len(runs),
    ]
    for name in names:
        found = " | ".join(cells.get((seed, *name), "0") for seed in runs)
        lines.append(f"| {name[0]} | {name[1]} | {found} |")
    return "\n".join(lines) + "\n"


def main(arguments: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", nargs="+", type=Path, required=True)
    options = parser.parse_args(arguments)
    manifests = [json.loads((run / "manifest.json").read_text()) for run in options.runs]
    print(markdown({manifest["seed"]: count_forms(manifest) for manifest in manifests}))


if __name__ == "__main__":
    main()
