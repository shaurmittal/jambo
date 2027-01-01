"""Tables of pay_two_years.py: who closes in which arm, and what the shops started with.

uv run python scripts/realism_rebuild/pay_two_years_table.py ROWS.jsonl
"""

import json
import sys
from statistics import median

ARMS = ("as it is", "switch", "no pay", "money")


def main(path: str) -> None:
    with open(path) as lines:
        rows = {(r["arm"], r["seed"], r["index"]): r for r in map(json.loads, lines)}
    shops = sorted({key[1:] for key in rows if all((arm, *key[1:]) in rows for arm in ARMS)})
    print(len(shops), "shops in all four arms")
    print("| Arm | Closed | In the first 365 days | First day's money, middle | Owners took |")
    print("| --- | ---: | ---: | ---: | ---: |")
    for arm in ARMS:
        of = [rows[arm, *shop] for shop in shops]
        shut = [r for r in of if r["closed"]]
        early = sum(r["days"] <= 365 for r in shut)
        cash = median(r["first_day_cash"] for r in of) / 100
        took = sum(r["owner_took"] or 0 for r in of) / 100
        print(f"| {arm} | {len(shut)} | {early} | {cash:,.0f} | {took:,.0f} |")
    print("\nshop: first day's money, and the switch's; what the owner took; last day by arm")
    for shop in shops:
        four = [rows[arm, *shop] for arm in ARMS]
        if not any(r["closed"] for r in four):
            continue
        ends = " ".join(f"{r['days']:>4}" if r["closed"] else "open" for r in four)
        base, switch = four[0], four[1]
        took = (base["owner_took"] or 0) / 100
        print(
            f"{shop[0]:>4}/{shop[1]} {base['currency']} {base['first_day_cash'] / 100:>9,.0f}"
            f" {switch['first_day_cash'] / 100:>9,.0f} {took:>8,.0f} {ends}"
        )
    never = sum(not any(rows[arm, *shop]["closed"] for arm in ARMS) for shop in shops)
    more = sum(
        rows["switch", *shop]["first_day_cash"] > rows["as it is", *shop]["first_day_cash"]
        for shop in shops
    )
    print(f"open in all four: {never}. More money on the first day with the switch: {more}")


if __name__ == "__main__":
    main(sys.argv[1])
