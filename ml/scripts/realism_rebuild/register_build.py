"""Join the audit entries to the canonical issues and write the register.

    python3 ml/scripts/realism_rebuild/register_build.py

Writes `source_entries.jsonl`, `issues.jsonl` and `README.md` in `docs/realism-rebuild/register/`.
Later columns (`evidence_ids`, `assumptions_and_ranges`, `test`, `result`) are kept if somebody has
filled them in, so the script can be run again safely.
"""

from __future__ import annotations

# ruff: noqa: E501, ANN001, ANN201 -- mostly lines of prose, and small helpers.
import json
from collections import Counter, defaultdict

from register_extract import REGISTER, extract
from register_hand import hand_entries
from register_issues import DECISIONS, ISSUES

LATER = ("evidence_ids", "assumptions_and_ranges", "test", "result")
PACKAGES = {
    "WP-00": "Baseline",
    "WP-01": "Stock costs and space",
    "WP-02": "Ageing and markdowns",
    "WP-03": "What the owner hears",
    "WP-04": "Shops that could exist",
    "WP-05": "Staff and attention",
    "WP-06": "Product kinds, trade seasons and weather",
    "WP-07": "Sizes",
    "WP-08": "Suppliers who offer",
    "WP-09": "Cash like a person",
    "WP-10": "Customers who come back",
    "WP-11": "Messy records",
    "WP-12": "Evaluation",
    "none": "No work package",
}
# Gaps that sit in a package because of their subject, though the plan's row does not name them.
NOT_NAMED = set(
    "dead_pile carryover md_below_cost md_return_full md_accept core_blind population old_loans "
    "yearly_wave run_length supplier_credit_bite gift_cards return_policy local_events records_exact "
    "owner_info policy_scope lost_value dead_def same_people closed_out".split()
)
LEVEL = {"P0": 0, "P1": 1, "P2": 2, "P3": 3}


def ids_in(text: str) -> list[str]:
    """`A1 RUN-020 A2 N-3` to `A1:RUN-020`, `A2:N-3`."""
    out, source = [], None
    for token in text.split():
        if token in ("A1", "A2", "A3"):
            source = token
        else:
            out.append(f"{source}:{token}")
    return out


def load(path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def dump(path, rows) -> None:
    path.write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8"
    )


def map_entries(entries: list[dict]) -> dict[str, str]:
    """Entry id to issue key: by hand first, then viewpoints and questions through what they cite."""
    known = {e["id"] for e in entries}
    where: dict[str, str] = {}
    problems = []
    for issue in ISSUES:
        for id_ in ids_in(issue["src"]):
            if id_ not in known:
                problems.append(f"{issue['key']} names {id_}, which is not an entry")
            if id_ in where:
                problems.append(f"{id_} is in both {where[id_]} and {issue['key']}")
            where[id_] = issue["key"]
        for id_ in issue["ev"].split():
            if id_ not in known:
                problems.append(f"{issue['key']} quotes {id_}, which is not an entry")
    for e in entries:
        if e["id"] in where:
            continue
        for ref in e.get("_rests_on", []) + e.get("_tests", []):
            full = f"{e['source']}:{ref}"
            if full in where:
                where[e["id"]] = where[full]
                break
        else:
            problems.append(f"{e['id']} has no issue: {e['title'][:90]}")
    if problems:
        raise SystemExit("Not written.\n" + "\n".join(problems))
    return where


def severity(issue: dict, sources: list[dict]) -> tuple[str | None, str]:
    """The highest level the audits give, and a sentence that says where it came from."""
    if issue["disposition"] != "open":
        return None, ""
    given: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    for e in sources:
        if e["kind"] != "question" and e["priority_in_audit"]:
            given[e["source"]][e["priority_in_audit"]].append(e["id"])
    said = []
    for source in ("A1", "A2", "A3"):
        for word in ("P0", "P1", "P2", "P3", "High", "Medium", "Low"):
            if word in given[source]:
                said.append(f"{word} from {given[source][word][0]}")
                if word.startswith("P"):
                    continue
                break
    levels = [w for s in given.values() for w in s if w in LEVEL]
    words = [w for s in given.values() for w in s]
    if levels:
        level = min(levels, key=LEVEL.get)
        how = "The highest is given." if len(set(levels)) > 1 else ""
    else:
        level = "P2" if "High" in words else "P3"
        how = "No audit gives a P number, so High is written as P2 and anything lower as P3."
    text = f"Audit priorities: {', '.join(said) or 'none given'}."
    if issue["sev"]:
        level = issue["sev"]
        how = f"Set to {level}: {issue['why']}"
    return level, f"{text} {how}".strip()


def question(issue: dict, sources: list[dict]) -> str | None:
    if issue["ask"]:
        return issue["ask"]
    if issue["disposition"] != "open":
        return None
    asked = [
        e
        for e in sources
        if e["kind"] == "question" and "Q-" in e["id"] and "FOUNDER" not in e["id"]
    ]
    short = [e for e in asked if e["id"].split("Q-")[1].isdigit()]
    if asked:
        return (short or asked)[0]["title"]
    for e in sources:
        if e.get("_ask") and not e["_ask"].startswith("None"):
            return e["_ask"]
    return None


def evidence(issue: dict, sources: list[dict], by_id: dict[str, dict]) -> str:
    ids = issue["ev"].split()
    if not ids:
        ids = [e["id"] for e in sources if e["kind"] != "question"][:2]
    parts = []
    for id_ in ids:
        e = by_id[id_]
        text = e["summary"]
        if e.get("_objection"):
            text += f" The audit's objection: {e['_objection']}"
        parts.append(f"[{id_}] {text}")
    return " ".join(parts)


def founders(issue: dict, sources: list[dict]) -> str:
    """Which entries behind a gap rest on a founder's or an owner's answer, by Agent 1's register."""
    if issue["disposition"] != "open":
        return ""
    ids = [e["id"] for e in sources if e.get("_basis", "").startswith("Founder")]
    if not ids:
        return ""
    return (
        f"Agent 1 records a founder's answer behind {', '.join(ids)}: "
        "read its Basis line before changing it."
    )


def code_paths(issue: dict, sources: list[dict]) -> str | None:
    if issue["code"]:
        return issue["code"]
    found: list[str] = []
    for e in sources:
        path = (e["code_path"] or "").rstrip(".")
        if ".py" in path and not path.startswith("Search") and path not in found:
            found.append(path)
    return "; ".join(found[:5]) or None


def build() -> tuple[list[dict], list[dict], int]:
    entries, row_count = extract()
    entries += hand_entries()
    for e in entries:
        if e["priority_in_audit"] in ("Skip", "No"):
            e["status_in_audit"] = (
                f"{e['status_in_audit'] or 'Listed'} (the audit advises not to build it)"
            )
            e["priority_in_audit"] = None
    where = map_entries(entries)
    by_id = {e["id"]: e for e in entries}

    number, names = 0, {}
    for issue in ISSUES:
        if issue["disposition"] == "open":
            number += 1
            names[issue["key"]] = f"RB-{number:03d}"
        else:
            names[issue["key"]] = issue["key"]

    held = {i["issue"]: i for i in load(REGISTER / "issues.jsonl")}
    issues = []
    for issue in ISSUES:
        sources = [e for e in entries if where[e["id"]] == issue["key"]]
        level, why = severity(issue, sources)
        unnamed = (
            "The plan's row for this package does not name it." if issue["key"] in NOT_NAMED else ""
        )
        row = {
            "issue": names[issue["key"]],
            "title": issue["title"],
            "statement": issue["statement"],
            "sources": [e["id"] for e in sources],
            "code_path": code_paths(issue, sources),
            "audit_evidence": evidence(issue, sources, by_id),
            "affected_decisions": [DECISIONS[c] for c in issue["dec"].split()],
            "error_direction": issue["direction"],
            "severity": level,
            "proposed_mechanism": issue["mechanism"],
            "work_package": issue["wp"],
            "disposition": issue["disposition"],
            "retailer_question": question(issue, sources),
            "notes": " ".join(
                t for t in (why, issue["notes"], unnamed, founders(issue, sources)) if t
            ),
        }
        old = held.get(row["issue"], {})
        same = old.get("title") == row["title"]
        row.update({k: old.get(k) if same else None for k in LATER})
        issues.append(row)

    disposition = {i["key"]: i["disposition"] for i in ISSUES}
    out = []
    for e in entries:
        key = where[e["id"]]
        hint = {
            "open": "gap",
            "verified-existing": "describes-existing",
            "usage-rule": "usage-rule",
        }[disposition[key]]
        if e["kind"] == "question":
            hint = "question"
        row = {k: v for k, v in e.items() if not k.startswith("_")}
        out.append({**row, "issue": names[key], "disposition_hint": hint})
    return out, issues, row_count


# --- README --------------------------------------------------------------------------------


def table(head: list[str], rows: list[list]) -> str:
    lines = ["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"]
    return "\n".join(lines + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


def readme(entries: list[dict], issues: list[dict], row_count: int) -> str:
    gaps = [i for i in issues if i["disposition"] == "open"]
    kinds = sorted({e["kind"] for e in entries})
    count = Counter((e["kind"], e["source"]) for e in entries)
    kind_rows = [
        [
            k,
            *(count[k, s] or "" for s in ("A1", "A2", "A3")),
            sum(count[k, s] for s in ("A1", "A2", "A3")),
        ]
        for k in kinds
    ]
    totals = Counter(e["source"] for e in entries)
    kind_rows.append(["**All**", totals["A1"], totals["A2"], totals["A3"], len(entries)])
    by = Counter((i["work_package"], i["severity"]) for i in gaps)
    levels = ("P0", "P1", "P2", "P3")
    wp_rows = [
        [w, name, *(by[w, s] or "" for s in levels), sum(by[w, s] for s in levels)]
        for w, name in PACKAGES.items()
    ]
    wp_rows.append(["**All**", "", *(sum(by[w, s] for w in PACKAGES) for s in levels), len(gaps)])
    disposition = {i["issue"]: i["disposition"] for i in issues}
    to = Counter(disposition[e["issue"]] for e in entries)
    hints = Counter(e["disposition_hint"] for e in entries)
    loose = sorted(
        (i for i in gaps if i["work_package"] == "none"),
        key=lambda i: (i["severity"], -len(i["sources"])),
    )
    loose_rows = [[i["issue"], i["severity"], i["title"], len(i["sources"])] for i in loose]
    n = Counter(i["disposition"] for i in issues)
    unnamed = [i for i in gaps if "does not name it" in i["notes"]]
    unnamed_rows = [[i["issue"], i["work_package"], i["severity"], i["title"]] for i in unnamed]
    return f"""# Coverage register

This folder joins the three reality audits into one list, so that every finding can be followed from the audit that made it to the work that answers it. The files are written by a script. Do not edit the counts by hand.

## The two files

- `source_entries.jsonl` has one line for each thing an audit says: {len(entries)} lines. Each line names the audit file it comes from and the one issue it belongs to.
- `issues.jsonl` has one line for each separate issue, with duplicates merged: {len(issues)} lines. Each line lists every audit entry behind it in `sources`.

In `issues.jsonl` the title, statement, error direction and proposed mechanism were written for this register. `audit_evidence` is the audits' own text, with the entry id in brackets before each piece. `retailer_question` is an audit's question wherever one fits. The four last fields (`evidence_ids`, `assumptions_and_ranges`, `test`, `result`) are empty and belong to the people doing the work. The build script keeps what they write.

## How the ids work

- An audit entry keeps its own id with the audit in front: `A1:RUN-001`, `A2:R-005`, `A3:S-07`. A1, A2 and A3 are the audits by agents 1, 2 and 3. The same letters can mean different things in two audits, so always keep the prefix.
- Entries that had no id in the audit were given one from the place they stand in. `A3:LOOP-3` is the third row of Agent 3's table of loops, and `A1:CASE-NO-4` is the fourth line of Agent 1's list of things an owner would not recognise.
- The title of an `A2:R-` entry is what Agent 2 expected of a real shop. Its summary says what the simulator does.
- `RB-` is a gap. `VE-` is a group of working behaviour that no audit asks to change. `UR-` is a rule about how results are used or described.
- The `RB-` numbers follow the order of `register_issues.py`. Add new gaps at the end of that file, or the numbers move.

## What is in the source file

{table(["Kind", "Agent 1", "Agent 2", "Agent 3", "All"], kind_rows)}

The counts match the audits' own totals:

- Agent 1 says 262 register entries. All 262 are here.
- Agent 2 says 156 rows in its gap tables. They are here as {sum(e["id"].startswith("A2:R-") for e in entries)} entries, because some rows carry several ids and each id is kept: 170 numbered ones, and the two rows with no number, `A2:R-new` and `A2:R-run-length`. `R-246` stands in two rows and is counted once.
- Agent 3 says 129 full entries and 46 short ones. All 175 are here. Its short ones are the `A3:X-` ids.

{to["open"]} entries map to a gap, {to["verified-existing"]} to working behaviour and {to["usage-rule"]} to a usage rule. In the field `disposition_hint` the {hints["question"]} questions are marked `question`, wherever they map.

## The issues

There are {n["open"]} gaps, {n["verified-existing"]} groups of working behaviour and {n["usage-rule"]} usage rules.

{table(["Work package", "Name", *levels, "All"], wp_rows)}

WP-00 has no gap of its own. It repeats Agent 3's paired runs on more seeds, which serves `UR-007`.

Severity is the highest level any audit gives. The audits use two scales. Agent 2 and Agent 3's roadmap use P0 to P3. Agent 1's register and Agent 3's register say High, Medium or Low, meaning how much the point needs checking with retailers. Where an issue has only the second kind, High is written as P2 and the rest as P3. `notes` says where each level came from, and says so when it was set by hand.

## Gaps that no work package covers

These matter most for planning, because nothing in the plan would close them. They are in order of severity and then of how many audit entries stand behind them.

{table(["Issue", "Severity", "Title", "Entries"], loose_rows)}

## Gaps that a package should cover, though its row in the plan does not say so

These were placed by subject. Whoever takes the package should decide on each one, or it will be missed.

{table(["Issue", "Work package", "Severity", "Title"], unnamed_rows)}

## Entries with no issue

None. `register_check.py` fails if one appears.

## Where the audits disagree

The `notes` field records each case. The main ones:

- Agent 3 corrected five of its own first findings: how often stock is counted, how many numbers a founder gave, what `patient_shoppers` means, how often late orders are cancelled, and "hundreds of tiny orders", which was the layout of the record.
- Agent 2 marks as wrong some of the predictions it made before reading the code. They are kept, with the outcome in `status_in_audit`.
- Agent 2 marks size packs and supplier credit as present. Agents 1 and 3 found that packs are almost never bought, and Agent 3 that credit has no measurable effect.
- Limited space is P2 for Agent 2 and part of a P0 for Agent 3. Half sizes are the other way round.
- How wrong a shop's records are after a year has three answers: 33 in 100 measured, 56 in the builders' paper, 35 to 65 from the founders.

## How to rebuild and check it

```bash
python3 ml/scripts/realism_rebuild/register_build.py
python3 ml/scripts/realism_rebuild/register_check.py
```

- `register_extract.py` reads the entries that stand in tables and lists.
- `register_hand.py` holds the findings read by hand from the case studies.
- `register_issues.py` holds the issues and says which entries belong to each. A retailer's viewpoint or question that is not named there follows the entry it cites.
"""


if __name__ == "__main__":
    REGISTER.mkdir(parents=True, exist_ok=True)
    entries, issues, row_count = build()
    dump(REGISTER / "source_entries.jsonl", entries)
    dump(REGISTER / "issues.jsonl", issues)
    (REGISTER / "README.md").write_text(readme(entries, issues, row_count), encoding="utf-8")
    print(f"{len(entries)} entries and {len(issues)} issues written to {REGISTER}")
