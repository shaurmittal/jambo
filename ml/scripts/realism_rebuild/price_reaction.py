"""Does a shop's reaction to a price level outrun what its gross margin needs?

    uv run python scripts/realism_rebuild/price_reaction.py FOLDER CONTROL RUN LEVEL

FOLDER holds the rows of the paired tool (`data/audit/paired` of a checkout), CONTROL and RUN are
two runs of the same shops, and LEVEL is the price level of RUN. For each shop it prints the gross
margin as a share of sales in CONTROL, the reaction a small price change needs to break even (one
over that share), the reaction measured in pairs sold, and whether the shop earned more at cost.
A cut should pay where the measured reaction is above the bar, and a rise where it is below. The
last line counts the shops for which that held. It reads rows and runs no shop.
"""

import json
import math
import sys
from pathlib import Path


def rows(folder: Path, name: str) -> dict[int, dict]:
    lines = (folder / f"{name}.jsonl").read_text().splitlines()
    return {row["index"]: row for row in map(json.loads, lines)}


def main(argv: list[str]) -> None:
    folder, control, run, level = Path(argv[0]), argv[1], argv[2], float(argv[3])
    before, after = rows(folder, control), rows(folder, run)
    heads = (
        "Shop",
        "Sales",
        "Gross margin",
        "Needs",
        "Measured",
        "Earned at cost",
        "Paid",
        "As said",
    )
    print("| " + " | ".join(heads) + " |")
    print("| ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |")
    held = 0
    for index in sorted(before):
        was, now = before[index], after[index]
        share = was["margin"] / was["sales"]
        needs = 1 / share
        measured = -math.log(now["units"] / was["units"]) / math.log(level)
        earned = (now["earned"] - was["earned"]) / was["sales"] * 100
        paid = earned > 0
        said = measured > needs if level < 1 else measured < needs
        held += paid == said
        print(
            f"| {index} | {was['sales'] / 100:,.0f} | {share * 100:.1f}% | {needs:.2f} | "
            f"{measured:.2f} | {earned:+.1f} | {'yes' if paid else 'no'} | "
            f"{'yes' if paid == said else 'no'} |"
        )
    print(f"\nThe sum names the outcome in {held} shops of {len(before)}.")


if __name__ == "__main__":
    main(sys.argv[1:])
