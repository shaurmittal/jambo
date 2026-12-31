"""Join the other register (`docs/rebuild/register/`, 890 lines) to the issues of this one.

The two registers were made from the same three audits on the same day by people who did not know of
each other. Both name the audit entry a line comes from. 685 of the 890 names are the same in both.
The other names differ in spelling or cover several of our entries at once, and the tables below
say what they stand for. `BY_TOPIC` holds the lines that name a sentence for which this register has
no entry: their issue was chosen by reading the line, so they count as unmatched.

`register_build.py` uses this. It writes nothing itself. Python's standard library only.
"""

from __future__ import annotations

# ruff: noqa: E501, ANN001, ANN201 -- mostly tables, and small helpers.
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

THEIRS = Path(__file__).resolve().parents[2] / "docs" / "rebuild" / "register"

# Their numbering is ours with another prefix.
RENAMED = [
    (r"A1:dis-0*(\d+)$", "A1:DISC-{}"),
    (r"A1:unk-0*(\d+)$", "A1:UNK-{}"),
    (r"A2:rev-(\d+)$", "A2:REV-{}"),
    (r"A3:sc-(\d+)$", "A3:SCEN-{}"),
    (r"A3:case-store-(\d+)$", "A3:CASE-store-{}"),
    (r"A3:unknown-0*(\d+)$", "A3:UNK-{}"),
]
PAIRS = (
    "cuts_hours supplier_credit rescues informed_opening record_errors wrong_boxes_rings owner_pay "
    "lasting_loss lost_shoppers stock_aware_buying stock_third stock_triple weeks_of_stock last_month "
    "markdowns_off no_buying"
).split()
ALIAS = {
    **{f"A1:case-{n:02d}": f"A1:CASE-OK-{n}" for n in range(1, 6)},
    **{f"A1:case-{n:02d}": f"A1:CASE-NO-{n - 5}" for n in range(6, 21)},
    **{f"A1:case-{n}": f"A1:CASE-MISS-{n - 21}" for n in range(22, 28)},
    **{f"A1:event-{n:02d}": f"A1:CASE-REC-{n}" for n in (2, 4, 6)},
    "A2:gap-missing-sales": "A2:R-new",
    "A2:gap-run-length": "A2:R-run-length",
    "A2:limit-2": "A2:UNAUDITED-1",
    "A2:limit-3": "A2:UNAUDITED-3",
    "A2:limit-4": "A2:UNAUDITED-5",
    "A2:limit-5": "A2:UNAUDITED-6",
    **{f"A3:d10-{n:02d}": f"A3:CLEAN-{n}" for n in range(2, 8)},
    **{f"A3:exp-{name}": f"A3:PAIR-{n:02d}" for n, name in enumerate(PAIRS, 1)},
}
# One line of theirs for a group of our entries: the start of the entry ids it covers.
GROUPS = {
    **{f"A2:interview-{letter}": rf"A2:Q-{letter}\d+$" for letter in "ABCDEFGHIJ"},
    "A3:exp-no_upward_loop": r"A3:(GROWTH|NOLOOP-1$|NOLOOP-01$)",
    "A3:exp-independence": r"A3:INDEP-",
    "A3:exp-piling_up": r"A3:PILE-",
    "A3:case-summary": r"A3:CASE-ALL-",
    "A3:d15-policies": r"A3:GAME-",
    "A3:d15-tasks": r"A3:TASK-",
    "A3:d15-roadmap": r"A3:P\d-",
    "A3:d17-questions": r"A3:Q-",
    "A3:d18-stale-notes": r"A3:OUTDATED-",
    "A3:d18-corrections": r"A3:CORR-",
}
# No entry of ours has this sentence. The issue was chosen by reading the line.
BY_TOPIC = {
    "A1:case-21": "RB-131",
    "A1:event-07": "RB-131",
    "A1:event-01": "VE-supplier-lateness",
    "A1:gap-01": "RB-134",
    "A1:gap-02": "RB-024",
    "A1:gap-03": "RB-123",
    "A1:gap-04": "RB-036",
    "A1:gap-05": "RB-034",
    "A1:gap-06": "RB-001",
    "A1:gap-07": "RB-065",
    "A2:limit-1": "UR-008",
}
_DOCS = {
    "03": "RB-026 RB-113 RB-084 RB-046 RB-026 RB-026 RB-098 RB-028",
    "04": "RB-008 RB-009 RB-104 RB-064 RB-104 RB-068 RB-125 RB-066 RB-063 RB-065",
    "05": "RB-025 RB-029 RB-025 RB-029 RB-025",
    "06": "RB-002 RB-044 RB-045 RB-004",
    "07": "RB-049 RB-111 RB-054",
    "08": "RB-056 RB-056 RB-019",
    "09": "RB-123 RB-035",
    "10": "RB-071",
    "12": "RB-013 RB-050 RB-051 RB-026 RB-057 RB-077 RB-030 RB-091 RB-129 RB-059 RB-025 RB-109 "
    "RB-054 RB-052 RB-047 VE-supplier-stock RB-055 RB-067 RB-072 RB-082 RB-120 RB-077",
}
for _doc, _issues in _DOCS.items():
    for _n, _issue in enumerate(_issues.split(), 1):
        BY_TOPIC[f"A3:d{_doc}-{_n:02d}"] = _issue


def their_lines() -> list[dict]:
    rows = []
    for path in sorted(THEIRS.glob("*.jsonl")):
        for text in path.read_text(encoding="utf-8").splitlines():
            if text.strip():
                rows.append(json.loads(text))
    return rows


def _entries_of(source: str, ours: dict[str, str]) -> tuple[str, list[str]]:
    """How a line of theirs was matched, and the entries of ours it stands for."""
    if source in ours:
        return "same id", [source]
    if source in ALIAS:
        return "same entry, other id", [ALIAS[source]] if ALIAS[source] in ours else []
    for pattern, form in RENAMED:
        if found := re.match(pattern, source):
            number = found.group(1)
            for text in (number, str(int(number)), f"{int(number):02d}"):
                if form.format(text) in ours:
                    return "same entry, other id", [form.format(text)]
    if source in GROUPS:
        return "a group of entries", [id_ for id_ in ours if re.match(GROUPS[source], id_)]
    return "", []


def join(ours: dict[str, str]) -> tuple[dict[str, dict], list[dict], Counter]:
    """For each issue what the other register says, their unmatched lines, and how lines matched.

    ours is every entry id of this register with its issue.
    """
    by_issue: dict[str, list[dict]] = defaultdict(list)
    # A line for a whole group says little about one issue, so it speaks only where no other does.
    by_group: dict[str, list[dict]] = defaultdict(list)
    loose, how = [], Counter()
    for line in their_lines():
        source = line["source"]
        kind, found = _entries_of(source, ours)
        if found:
            how[kind] += 1
            issues = sorted({ours[id_] for id_ in found})
        else:
            how["no entry of ours"] += 1
            issues = [BY_TOPIC[source]] if source in BY_TOPIC else []
            loose.append(
                {
                    "source": source,
                    "claim": line["claim"],
                    "their_issue": line["issue"],
                    "proposal": line["proposal"],
                    "issue_by_topic": issues[0] if issues else None,
                }
            )
        for issue in issues:
            (by_group if kind == "a group of entries" else by_issue)[issue].append(line)
    for issue, lines in by_group.items():
        by_issue.setdefault(issue, lines)
    said = {issue: _said(lines) for issue, lines in by_issue.items()}
    return said, loose, how


def _said(lines: list[dict]) -> dict:
    codes = Counter(line["issue"] for line in lines)
    for line in lines:
        codes.update(c for c in line["also"] if re.fullmatch(r"C\d\d", c) and c not in codes)
    named = [c for c, _ in codes.most_common() if c != "OK"]
    # Most proposals add a few words of their own, so the first word is counted before the text.
    word = Counter(line["proposal"].split(";")[0].split(":")[0].strip() for line in lines)
    first, count = word.most_common(1)[0]
    texts = Counter(
        line["proposal"]
        for line in lines
        if line["proposal"].split(";")[0].split(":")[0].strip() == first
    )
    return {
        "their_issue": named or (["OK"] if codes else []),
        "their_proposal": texts.most_common(1)[0][0],
        "their_proposal_share": f"{count} of {len(lines)} lines say {first}",
        "their_notes": [
            f"{line['source']} ({line['agrees']}): {line['why']}"
            for line in lines
            if line["agrees"] not in ("yes", "not checked") and line["why"]
        ],
        "their_code": list(dict.fromkeys(line["code"] for line in lines if line["code"]))[:8],
    }
