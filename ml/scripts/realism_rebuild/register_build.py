"""Join the audit entries to the canonical issues and write the register.

    python3 ml/scripts/realism_rebuild/register_build.py

Writes `source_entries.jsonl`, `issues.jsonl`, `their_lines_without_an_entry.jsonl` and `README.md` in
`docs/realism-rebuild/register/`. What became of each issue is written by hand in `dispositions.jsonl`
in the same folder. This script only reads that file, so running it again loses nothing.
"""

from __future__ import annotations

# ruff: noqa: E501, ANN001, ANN201 -- mostly lines of prose, and small helpers.
import json
from collections import Counter, defaultdict

from register_extract import REGISTER, extract
from register_hand import hand_entries
from register_issues import DECISIONS, ISSUES
from register_theirs import join, their_lines

# From dispositions.jsonl, and from the other register.
BY_HAND = (
    "disposition disposition_why needs where evidence_ids assumptions_and_ranges test result "
    "checked_by_hand"
).split()
THEIRS = "their_issue their_proposal their_proposal_share their_notes their_code".split()
WORDS = (
    "verified existing",
    "implemented and tested",
    "experimental",
    "deferred pending evidence",
    "superseded",
    "out of scope",
)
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


def by_hand(names: dict[str, str]) -> dict[str, dict]:
    """The hand-written lines, by issue. Stops if one is about an issue that is not there any more."""
    titles = {names[i["key"]]: i["title"] for i in ISSUES}
    held, problems = {}, []
    for line in load(REGISTER / "dispositions.jsonl"):
        name = line["issue"]
        if name in held:
            problems.append(f"{name} is there twice")
        if titles.get(name) != line["title"]:
            problems.append(f"{name} was written for the title: {line['title']}")
        held[name] = line
    if problems:
        raise SystemExit("Not written. dispositions.jsonl:\n" + "\n".join(problems))
    return held


def build() -> tuple[list[dict], list[dict], list[dict], Counter]:
    entries, _ = extract()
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

    held = by_hand(names)
    said, loose, how = join({id_: names[key] for id_, key in where.items()})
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
            "group": issue["disposition"],
            "retailer_question": question(issue, sources),
            "notes": " ".join(
                t for t in (why, issue["notes"], unnamed, founders(issue, sources)) if t
            ),
        }
        row.update({k: held.get(row["issue"], {}).get(k) for k in BY_HAND})
        row.update({k: said.get(row["issue"], {}).get(k) for k in THEIRS})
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
    return out, issues, loose, how


# --- README --------------------------------------------------------------------------------


def table(head: list[str], rows: list[list]) -> str:
    lines = ["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"]
    return "\n".join(lines + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


def readme(entries: list[dict], issues: list[dict], unmatched: list[dict], how: Counter) -> str:
    gaps = [i for i in issues if i["group"] == "open"]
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
    group = {i["issue"]: i["group"] for i in issues}
    to = Counter(group[e["issue"]] for e in entries)
    hints = Counter(e["disposition_hint"] for e in entries)
    loose = sorted(
        (i for i in gaps if i["work_package"] == "none"),
        key=lambda i: (i["severity"], -len(i["sources"])),
    )
    loose_rows = [[i["issue"], i["severity"], i["title"], len(i["sources"])] for i in loose]
    n = Counter(i["group"] for i in issues)
    unnamed = [i for i in gaps if "does not name it" in i["notes"]]
    unnamed_rows = [[i["issue"], i["work_package"], i["severity"], i["title"]] for i in unnamed]
    places = [
        ("P0", lambda i: i["severity"] == "P0"),
        ("P1", lambda i: i["severity"] == "P1"),
        ("P2", lambda i: i["severity"] == "P2"),
        ("P3", lambda i: i["severity"] == "P3"),
        ("Newly found", lambda i: i["group"] == "newly-found"),
        ("Working behaviour", lambda i: i["group"] == "verified-existing"),
        ("Usage rules", lambda i: i["group"] == "usage-rule"),
    ]
    word_rows = [
        [
            f"`{w}`",
            *(sum(i["disposition"] == w and is_in(i) for i in issues) for _, is_in in places),
            sum(i["disposition"] == w for i in issues),
        ]
        for w in WORDS
    ]
    word_rows.append(
        ["**All**", *(sum(is_in(i) for i in issues) for _, is_in in places), len(issues)]
    )
    hand = [i for i in issues if i["checked_by_hand"]]
    not_hand = Counter(i["severity"] or "no priority" for i in issues if not i["checked_by_hand"])
    not_hand_text = ", ".join(f"{c} {k}" for k, c in sorted(not_hand.items()))
    unmeasured = sum(i["result"] == "not measured" for i in issues)
    nothing = [
        i
        for i in gaps
        if i["severity"] in ("P0", "P1") and i["disposition"] == "deferred pending evidence"
    ]
    nothing_rows = [
        [i["issue"], i["severity"], i["title"], i["needs"].replace("|", "/")]
        for i in sorted(nothing, key=lambda i: (i["severity"], i["issue"]))
    ]
    their_count = len(their_lines())
    none_done = (
        ""
        if any(i["disposition"] == "implemented and tested" for i in issues)
        else "**No issue is `implemented and tested`, and that is not a slip.** Every rule on the base branch has a fault listed against it, a second version on another branch, no test of its own, or answers only a part of its issue. Every rule on another branch is not on the base yet."
    )
    return f"""# Coverage register

This folder joins the three reality audits into one list, so that every finding can be followed from the audit that made it to the work that answers it. The files are written by a script. Do not edit the counts by hand.

## The files

- `source_entries.jsonl` has one line for each thing an audit says: {len(entries)} lines. Each line names the audit file it comes from and the one issue it belongs to.
- `issues.jsonl` has one line for each separate issue, with duplicates merged: {len(issues)} lines. Each line lists every audit entry behind it in `sources`.
- `dispositions.jsonl` is **written by hand**: what became of each issue. The build script copies it into `issues.jsonl`. Change it here and nowhere else.
- `their_lines_without_an_entry.jsonl` has the {len(unmatched)} lines of the other register that name a sentence for which this one has no entry.

In `issues.jsonl` the title, statement, error direction and proposed mechanism were written for this register. `audit_evidence` is the audits' own text, with the entry id in brackets before each piece. `retailer_question` is an audit's question wherever one fits. `group` says what sort of line it is: `open` (a gap an audit names), `newly-found`, `verified-existing` or `usage-rule`.

## What became of each issue

{table(["Disposition", *(name for name, _ in places), "All"], word_rows)}

The six words, and what each one takes:

- `verified existing`: the behaviour was there before the rebuild, and a pointer to it was opened.
- `implemented and tested`: a named setting or function was read on a named branch, and a named test file exercises it, and none of the reasons under `experimental` applies. It would mean "built, and its tests pass on its branch as reported".
- `experimental`: something is built, and at least one of these holds. Its tests are thin or missing. A known fault is listed against it. It exists twice with different rules and no paired run has compared them. It is not on the base branch `ishnoor/realism-rebuild`. It answers only a part of the issue.
- `deferred pending evidence`: nothing is built that answers it. `needs` says what evidence, or whose answer, would unblock it. Some need only a decision, and say so.
- `superseded`: another issue or rule took its place.
- `out of scope`: nobody means to build it. The usage rules are here too: they stay in force, and there is nothing to build.

{none_done}

The fields that say so:

| Field | What is in it |
| --- | --- |
| `disposition`, `disposition_why` | One of the six words, and the reason |
| `needs` | For a deferred issue: what would unblock it |
| `where` | Branch, files and setting names. `register_check.py` fails if a file is not on that branch |
| `evidence_ids` | Claims in `../evidence/` (`R1-` to `R7-`) and in `docs/rebuild/evidence/` (`EC-`, `EM-`, `ES-`, `EV-`). Empty means that nothing was found or looked for |
| `assumptions_and_ranges` | The ranges in the code and what they rest on, as the code or its paper says |
| `test` | Branch and file of the tests |
| `result` | Only what a document on a branch reports as measured, and which document. Otherwise `not measured`: {unmeasured} of {len(issues)} |
| `checked_by_hand` | `true`: the code named was read, or the code of the gap was opened or searched for on the base branch, and the issue was held against every setting the rebuild branches add. `false`: only the last of these. {len(hand)} are `true`. The others are {not_hand_text} |
| `their_issue`, `their_proposal`, `their_proposal_share`, `their_notes`, `their_code` | What the other register (`docs/rebuild/register/`) says. The proposal is word for word the most common one, and the share says how common. `their_notes` holds each line it only partly agrees with, and why |

{their_count - len(unmatched)} of its {their_count} lines name an entry of ours: {how["same id"]} by the same id, {how["same entry, other id"]} under another spelling, and {how["a group of entries"]} stand for a group of entries. A line for a group is used only where no other line speaks about the issue.

## Nothing is built for these

P0 and P1 gaps that no branch answers.

{table(["Issue", "Severity", "Title", "What it needs"], nothing_rows)}

## What this register does not say

- **Built is not validated.** No word here means that a rule is true of real shops. Nearly every range is somebody's assumption, and a study of a chain is not a small shop.
- **Nothing was run for it.** No simulation and no test was run by whoever filled in these fields. `test` names a file that exists and was read or listed, not a pass that was seen here.
- **`result` repeats a document.** Most results rest on one seed and 4 to 12 shops, and several were set aside by the people who measured them.
- **Older money tables leave out card fees.** Every result from `scorecard.py` before `9bcb686` and `69bd13b` leaves out card fees, 1.0 to 3.3% of takings, and keeps a closed shop's stock at cost in three of its four results (NF-63, NF-64). None of those tables has been made again.
- **The branches move.** `where` was right for the branches as fetched on Dec 31, 2026.
- **It does not say how large a gap is.** `severity` is what the audits gave.

## How the ids work

- An audit entry keeps its own id with the audit in front: `A1:RUN-001`, `A2:R-005`, `A3:S-07`. A1, A2 and A3 are the audits by agents 1, 2 and 3. The same letters can mean different things in two audits, so always keep the prefix.
- Entries that had no id in the audit were given one from the place they stand in. `A3:LOOP-3` is the third row of Agent 3's table of loops, and `A1:CASE-NO-4` is the fourth line of Agent 1's list of things an owner would not recognise.
- The title of an `A2:R-` entry is what Agent 2 expected of a real shop. Its summary says what the simulator does.
- `RB-` is a gap. `VE-` is a group of working behaviour that no audit asks to change. `UR-` is a rule about how results are used or described.
- `NF-` is a gap that no audit names. The number is the one it has in `02-newly-found-issues.md`, which skips some, so there are {n["newly-found"]} of them up to {max(i["issue"] for i in issues if i["group"] == "newly-found")}. They have no entry and no priority. Their title and statement follow that file. The mechanism was written here.
- The `RB-` numbers follow the order of `register_issues.py`. Add new gaps at the end of that file, or the numbers move, and the build stops because `dispositions.jsonl` no longer fits.

## What is in the source file

{table(["Kind", "Agent 1", "Agent 2", "Agent 3", "All"], kind_rows)}

The counts match the audits' own totals:

- Agent 1 says 262 register entries. All 262 are here.
- Agent 2 says 156 rows in its gap tables. They are here as {sum(e["id"].startswith("A2:R-") for e in entries)} entries, because some rows carry several ids and each id is kept: 170 numbered ones, and the two rows with no number, `A2:R-new` and `A2:R-run-length`. `R-246` stands in two rows and is counted once.
- Agent 3 says 129 full entries and 46 short ones. All 175 are here. Its short ones are the `A3:X-` ids.

{to["open"]} entries map to a gap, {to["verified-existing"]} to working behaviour and {to["usage-rule"]} to a usage rule. In the field `disposition_hint` the {hints["question"]} questions are marked `question`, wherever they map.

## The issues

There are {n["open"]} gaps from the audits, {n["newly-found"]} newly found ones, {n["verified-existing"]} groups of working behaviour and {n["usage-rule"]} usage rules. This table has the gaps from the audits.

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
python3 ml/scripts/realism_rebuild/register_readiness.py
python3 ml/scripts/realism_rebuild/register_check.py
```

The check looks into the branches with `git cat-file`, so it needs them fetched.

- `register_extract.py` reads the entries that stand in tables and lists.
- `register_hand.py` holds the findings read by hand from the case studies.
- `register_issues.py` holds the issues and says which entries belong to each. A retailer's viewpoint or question that is not named there follows the entry it cites.
- `register_theirs.py` joins the other register, and says which of its ids stand for which of ours.
- `register_readiness.py` writes `../04-readiness-by-task.md` from `issues.jsonl`.
"""


if __name__ == "__main__":
    REGISTER.mkdir(parents=True, exist_ok=True)
    entries, issues, loose, how = build()
    dump(REGISTER / "source_entries.jsonl", entries)
    dump(REGISTER / "issues.jsonl", issues)
    dump(REGISTER / "their_lines_without_an_entry.jsonl", loose)
    (REGISTER / "README.md").write_text(readme(entries, issues, loose, how), encoding="utf-8")
    print(f"{len(entries)} entries and {len(issues)} issues written to {REGISTER}")
