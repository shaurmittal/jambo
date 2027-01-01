"""The tables of WP-05's paper, from what staff_runs.py wrote.

    uv run python scripts/realism_rebuild/staff_report.py data/rebuild/staff

Every comparison is between two runs of the same shop with one thing changed, and it is a share of
the shop's own number. The shops are split into those with money and those without. No paper here
says what that is, so this is how it is drawn: a shop is without money when it closed, or when for
want of money its owner put an order off on more than one evening in ten, in the run "all".
"""

import json
import sys
from collections import Counter
from collections.abc import Callable, Iterable, Mapping
from pathlib import Path
from statistics import mean, median

PUT_OFF = 0.1  # of the evenings
EXTRA_HOURS = 4  # a week, of the one more person in staff_runs.py
type Shop = tuple[int, int]
type Row = dict[str, object]


def read(folder: Path) -> dict[str, dict[Shop, Row]]:
    arms = {}
    for path in sorted(folder.glob("*.jsonl")):
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        for row in rows:
            if row["arm"].startswith("one more"):
                _pay_the_extra_person(row)
        arms[rows[0]["arm"]] = {(row["seed"], row["index"]): row for row in rows}
    return arms


def _pay_the_extra_person(row: Row) -> None:
    """The wages of the one more person, which the run itself knows nothing of."""
    each = EXTRA_HOURS * row["team"]["staff_roster"]["hour_costs_cents"]
    for week in row["weeks"]:
        if week.get("staff_hours", 0) + week.get("owner_hours", 0):
            week["wages_cents"] = week.get("wages_cents", 0) + each


def total(row: Row, weeks: slice = slice(None)) -> Counter[str]:
    found: Counter[str] = Counter()
    for week in row["weeks"][weeks]:
        found.update(week)
    # What the shop keeps after the goods and the wages.
    found["after_wages_cents"] = found["margin_cents"] - found["wages_cents"]
    return found


def without_money(row: Row) -> bool:
    return row["closed"] is not None or row["short_of_money"] > PUT_OFF


def change(arms: Mapping, one: str, two: str, name: str, weeks: slice = slice(None)) -> dict:
    """What two has more of than one, shop by shop, as a share of what one has."""
    found = {}
    for shop, row in arms[one].items():
        if shop not in arms[two]:  # some questions were asked of fewer shops
            continue
        before, after = total(row, weeks)[name], total(arms[two][shop], weeks)[name]
        if before:
            found[shop] = after / before - 1
    return found


def of_sales(arms: Mapping, one: str, two: str, name: str, weeks: slice = slice(None)) -> dict:
    """The same, as a share of what the shop takes in the run one."""
    return {
        shop: (total(arms[two][shop], weeks)[name] - total(row, weeks)[name]) / takes
        for shop, row in arms[one].items()
        if shop in arms[two] and (takes := total(row, weeks)["kept_cents"])
    }


def percent(values: Iterable[float]) -> str:
    values = sorted(values)
    if not values:
        return "-"
    return f"{median(values):+.1%} ({values[0]:+.1%} to {values[-1]:+.1%}, n={len(values)})"


def split(values: Mapping[Shop, float], is_in: Callable[[Shop], bool]) -> str:
    inside = [value for shop, value in values.items() if is_in(shop)]
    outside = [value for shop, value in values.items() if not is_in(shop)]
    return f"{percent(inside)} | {percent(outside)}"


def table(title: str, head: str, lines: Iterable[str]) -> None:
    columns = head.count("|") + 1
    print(f"\n### {title}\n\n| {head} |\n|{' --- |' * columns}")
    for line in lines:
        print(f"| {line} |")


def same_shops(arms: Mapping, *names: str) -> dict[str, list[Row]]:
    """The rows of these runs, for the shops that are in each of them."""
    there = [name for name in names if name in arms]
    shops = set.intersection(*(set(arms[name]) for name in there))
    return {name: [arms[name][shop] for shop in sorted(shops)] for name in there}


def compare(arms: Mapping, one: str, two: str, poor: Callable[[Shop], bool]) -> None:
    if one not in arms or two not in arms:
        print(f"\n({one} against {two}: not run)")
        return
    lines = [
        f"{label} | {split(change(arms, one, two, name), lambda shop: not poor(shop))}"
        for label, name in (
            ("units sold", "units"),
            ("sales after returns", "kept_cents"),
            ("hours of the staff", "staff_hours"),
            ("wages", "wages_cents"),
            ("left because nobody was free", "left_alone"),
        )
    ]
    money = of_sales(arms, one, two, "after_wages_cents")
    lines.append(
        "margin after wages, as a share of sales | " + split(money, lambda shop: not poor(shop))
    )
    table(f"{two}, against {one}", "median (lowest to highest) | with money | without", lines)
    owners = {
        shop: value
        - (total(arms[two][shop])["owner_hours"] - total(row)["owner_hours"])
        * row["team"]["staff_roster"]["hour_costs_cents"]
        / total(row)["kept_cents"]
        for shop, row in arms[one].items()
        if (value := money.get(shop)) is not None and row["team"] and arms[two][shop]["team"]
    }
    for what, found in (("", money), (" With the owner's own hours at the staff's pay", owners)):
        if found:
            wins = sum(value > 0.001 for value in found.values())
            loses = sum(value < -0.001 for value in found.values())
            print(f"\n{what or 'Better off'}: better in {wins} shops, worse in {loses}, ", end="")
            print(f"the same in {len(found) - wins - loses}.")


def tightness(arms: Mapping) -> dict[Shop, float]:
    """The share of those who came to ask that nobody was free for, in the run with all of it."""
    found = {}
    for shop, row in arms["all, no cuts"].items():
        n = total(row)
        found[shop] = n["left_alone"] / max(1, n["asks"] + n["left_alone"] + n["not_won"])
    return found


def shop_by_shop(arms: Mapping, poor: Callable[[Shop], bool]) -> None:
    tight = tightness(arms)
    pairs = [
        ("all, no cuts", name)
        for name in ("all", "least hours", "a third more hours", "one more, busiest")
        if name in arms
    ] + [("all, no cuts", "one more, quietest")] * ("one more, quietest" in arms)
    head = "shop | money | left alone | " + " | ".join(f"{two}: units, money" for _, two in pairs)
    lines = []
    for shop in sorted(tight, key=tight.get):
        cells = [f"{shop[0]}/{shop[1]}", "no" if poor(shop) else "yes", f"{tight[shop]:.0%}"]
        for one, two in pairs:
            units = change(arms, one, two, "units").get(shop, 0.0)
            money = of_sales(arms, one, two, "after_wages_cents").get(shop, 0.0)
            cells.append(f"{units:+.1%}, {money:+.1%}")
        lines.append(" | ".join(cells))
    table("Shop by shop, from the idlest floor to the fullest", head, lines)


def evenings(arms: Mapping) -> None:
    lines = []
    for arm, rows in same_shops(
        arms, "today", "all but owner_evenings", "all", "the other two"
    ).items():
        paid, longest, no_bills = [], [], []
        for row in rows:
            bills = {k: n for k, n in row["bills"].items() if k != "unpaid"}
            if bills:
                paid.append(bills.get("0", 0) / sum(bills.values()))
            longest.append(row["gaps"]["longest"])
            no_bills.append(row["gaps"]["longest_without_bills"])
        lines.append(
            f"{arm} | {median(paid):.0%} ({min(paid):.0%} to {max(paid):.0%}) | "
            f"{median(longest)} ({min(longest)} to {max(longest)}) | "
            f"{median(no_bills)} ({min(no_bills)} to {max(no_bills)})"
        )
    head = "run | bills paid on the day | longest gap in days | the same without paying bills"
    table("The owner's evenings", head, lines)


def mistakes(arms: Mapping) -> None:
    """Each shop against itself. Shops with full floors are other shops than those with empty ones,
    so a table of all hours together would say more of the shops than of the hours."""
    lines = []
    for arm, shops in same_shops(arms, "all but stretched_mistakes", "all").items():
        for kind, key, at, of in (
            ("wrong size at the till", "hours", 2, 1),
            ("back in the wrong box", "hours", 3, 1),
            ("box typed in wrong", "days", 3, 2),
            ("sales keyed in late (days)", "days", 4, 1),
        ):
            rows = [row["mistakes"].get(key, ()) for row in shops]
            lines.append(f"{arm} | {kind} | " + " | ".join(leans(rows, at, of)))
    head = "run | mistake | in the emptiest third | in the middle | in the fullest third | in all"
    table("Mistakes against how stretched the floor was: 1 is a shop's own usual rate", head, lines)


def leans(shops: Iterable[list[list[float]]], what: int, of: int) -> list[str]:
    """What went wrong in each third of a shop's own work, by what its usual rate would give."""
    found, usual = [0.0] * 3, [0.0] * 3
    for rows in shops:
        rows = sorted((row for row in rows if row[of]), key=lambda row: row[0])
        work, wrong, before = sum(row[of] for row in rows), sum(row[what] for row in rows), 0.0
        for row in rows:
            third = min(2, int(3 * (before + row[of] / 2) / work))
            before += row[of]
            found[third] += row[what]
            usual[third] += wrong * row[of] / work
    ratios = [f"{a / b:.2f}" if b else "-" for a, b in zip(found, usual, strict=True)]
    return [*ratios, f"{sum(found):.0f}"]


def boxes(arms: Mapping) -> None:
    lines = []
    for arm, shops in (
        same_shops(arms, "all but boxes_wait", "all")
        | {"all, every shop": list(arms["all"].values())}
    ).items():
        for month, name in ((2, "February"), (7, "July"), (12, "December")):
            rows = [box for row in shops for box in row["boxes"] if box[0] == month]
            waits = [box[1] for box in rows if box[1] is not None]
            # From the shop's own records: a box and the first sale of that size after it.
            sold = [box[2] for box in rows if box[2] is not None and box[2] <= 14]
            lines.append(
                f"{arm} | {name} | {len(rows)} | {mean(waits):.2f} | {max(waits):.1f} | "
                f"{mean(sold):.2f}"
            )
    head = "run | landed in | sizes in boxes | days to the shelf | longest | days to a first sale"
    table("Boxes (first sales within 14 days only)", head, lines)


def the_best_seller(arms: Mapping, poor: Callable[[Shop], bool]) -> None:
    one, two = "nobody leaves", "best seller leaves"
    if one not in arms or two not in arms:
        return
    spans = {
        "before": slice(0, 16),
        "the six weeks without": slice(16, 22),
        "the next six, with somebody new": slice(22, 28),
        "the rest of the year": slice(28, None),
    }
    lines = []
    for span, weeks in spans.items():
        cells = []
        for name in ("units", "saved", "not_won", "left_alone"):
            before = sum(total(row, weeks)[name] for row in arms[one].values())
            after = sum(total(row, weeks)[name] for row in arms[two].values())
            cells.append(f"{after / before - 1:+.1%}" if before else "-")
        each = change(arms, one, two, "units", weeks)
        cells.append(percent(each.values()))
        lines.append(f"{span} | " + " | ".join(cells))
    head = "weeks | units, all shops | sales saved | not won | nobody free | units, median shop"
    table("The best seller leaves", head, lines)


def scored(arms: Mapping, one: str, two: str, worth: str = "earned_26w") -> dict[Shop, float]:
    """What two earns more than one on the joint branch's scorecard, as a share of one's sales."""
    return {
        shop: (arms[two][shop]["paired"][worth] - row["paired"][worth]) / row["paired"]["sales"]
        for shop, row in arms[one].items()
        if shop in arms[two] and "paired" in row
    }


def counted(values: Iterable[float]) -> str:
    values = list(values)
    better = sum(value > 0.0005 for value in values)
    return f"{better} / {sum(value < -0.0005 for value in values)}"


def fewer_hours(arms: Mapping) -> None:
    """Fewer hours by a rule, with either set of rules, in the shops that pay wages at all."""
    lines = []
    for usual, before in (("all, no cuts", ""), ("the other two, no cuts", "the other two, ")):
        for rule in ("least hours", "half the hours", "everybody home"):
            two = before + rule
            if usual not in arms or two not in arms:
                continue
            for size, places in (
                ("all", range(1, 1000)),
                ("1 to 5", range(1, 6)),
                ("6 or more", range(6, 1000)),
            ):
                shops = {
                    shop
                    for shop, row in arms["all"].items()
                    if (team := row["team"]["staff_roster"])["paid_hours"]
                    and team["places"] in places
                }
                sales = {
                    shop: arms[two][shop]["paired"]["sales"] / row["paired"]["sales"] - 1
                    for shop, row in arms[usual].items()
                    if shop in shops and shop in arms[two]
                }
                earned = {k: v for k, v in scored(arms, usual, two).items() if k in shops}
                cells = (percent(sales.values()), counted(sales.values()))
                cells += (percent(earned.values()), counted(earned.values()))
                lines.append(f"{two} | {size} | " + " | ".join(cells))
    head = "run | on the team | sales | more / fewer | earned, of sales | better / worse"
    table("Fewer hours, in the shops that pay wages, with leftovers at 26 weeks", head, lines)


def levels(arms: Mapping) -> None:
    lines = []
    for arm, rows in arms.items():
        n: Counter[str] = Counter()
        for row in rows.values():
            n.update(total(row))
        closed = sum(row["closed"] is not None for row in rows.values())
        came = n["asks"] + n["left_alone"] + n["not_won"]
        cells = (
            f"{len(rows)}",
            f"{n['units']}",
            f"{n['left_alone'] / came:.1%}",
            f"{n['not_won'] / came:.1%}",
            f"{n['saved'] / max(1, n['missed']):.1%}",
            f"{n['seconds'] / max(1, n['units']):.1%}",
            f"{closed}",
        )
        lines.append(f"{arm} | " + " | ".join(cells))
    head = "run | shops | units | nobody free | not won | missed and saved | second items | closed"
    table("All shops of each run together", head, lines)


def main() -> None:
    arms = read(Path(sys.argv[1]))
    base = arms["all"]

    def poor(shop: Shop) -> bool:
        return without_money(base[shop])

    print(f"{len(base)} shops, {sum(map(poor, base))} of them without money.")
    levels(arms)
    compare(arms, "today", "all", poor)
    compare(arms, "today, no cuts", "today", poor)
    compare(arms, "all, no cuts", "all", poor)
    compare(arms, "all, no cuts", "least hours", poor)
    compare(arms, "all, no cuts", "a third more hours", poor)
    compare(arms, "all, no cuts", "one more, busiest", poor)
    compare(arms, "all, no cuts", "one more, quietest", poor)
    compare(arms, "today", "the other two", poor)
    compare(arms, "the other two, no cuts", "the other two", poor)
    compare(arms, "the other two, no cuts", "the other two, least hours", poor)
    fewer_hours(arms)
    shop_by_shop(arms, poor)
    the_best_seller(arms, poor)
    evenings(arms)
    mistakes(arms)
    boxes(arms)


if __name__ == "__main__":
    main()
