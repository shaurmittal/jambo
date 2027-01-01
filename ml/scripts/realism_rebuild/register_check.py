"""Check the coverage register, and print its counts. Fails with a message if anything is missing.

    python3 ml/scripts/realism_rebuild/register_check.py

The expected ids are read again from the audits, so a lost entry shows by name and not only as a
wrong total. Every branch and file that an issue names is looked up in git, so the branches have to
be fetched. Python's standard library only.
"""

from __future__ import annotations

# ruff: noqa: E501, ANN001, ANN201 -- mostly lines of prose, and small helpers.
import json
import re
import subprocess
import sys
from collections import Counter
from functools import cache
from pathlib import Path

from register_readiness import PAGE, page

ML = Path(__file__).resolve().parents[2]
AUDIT = ML / "docs" / "reality-audit"
REGISTER = ML / "docs" / "realism-rebuild" / "register"

ENTRY_FIELDS = {
    "id",
    "source",
    "file",
    "title",
    "summary",
    "kind",
    "status_in_audit",
    "priority_in_audit",
    "code_path",
    "issue",
    "disposition_hint",
}
ISSUE_FIELDS = {
    "issue",
    "title",
    "statement",
    "sources",
    "code_path",
    "audit_evidence",
    "affected_decisions",
    "error_direction",
    "severity",
    "proposed_mechanism",
    "work_package",
    "group",
    "retailer_question",
    "notes",
    "disposition",
    "disposition_why",
    "needs",
    "where",
    "evidence_ids",
    "assumptions_and_ranges",
    "test",
    "result",
    "checked_by_hand",
    "their_issue",
    "their_proposal",
    "their_proposal_share",
    "their_notes",
    "their_code",
}
DISPOSITIONS = (
    "verified existing",
    "implemented and tested",
    "experimental",
    "deferred pending evidence",
    "superseded",
    "out of scope",
)
KINDS = {
    "assumption",
    "gap",
    "finding",
    "scenario",
    "ai-risk",
    "roadmap",
    "discrepancy",
    "case-study",
    "question",
}
HINTS = {"gap", "describes-existing", "usage-rule", "question"}
PRIORITIES = {"P0", "P1", "P2", "P3", "High", "Medium", "Low", None}
PACKAGES = {f"WP-{n:02d}" for n in range(13)} | {"none"}


def load(name: str) -> list[dict]:
    path = REGISTER / name
    if not path.exists():
        raise SystemExit(f"FAIL: {path} does not exist")
    return [
        json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()
    ]


@cache
def in_git(*args: str) -> bool:
    """Whether this git command finds something."""
    return subprocess.run(["git", "-C", str(ML), *args], capture_output=True).returncode == 0


def is_on_branch(branch: str, path: str) -> bool:
    return in_git("cat-file", "-e", f"origin/{branch}:{path}")


def has_setting(branch: str, setting: str) -> bool:
    return in_git("grep", "-qw", setting, f"origin/{branch}", "--", ":/ml/src")


def known_evidence() -> set[str]:
    """The ids of every claim in both evidence folders."""
    found = set()
    for folder in ("realism-rebuild", "rebuild"):
        for path in (ML / "docs" / folder / "evidence").glob("*.jsonl"):
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    found.add(json.loads(line)["id"])
    return found


def wrong_disposition(issue: dict, evidence: set[str]) -> list[str]:
    """What is wrong with what an issue says became of it."""
    word, wrong = issue.get("disposition"), []
    if word not in DISPOSITIONS:
        return [f"has the disposition {word!r}, which is none of the six"]
    if not issue.get("disposition_why"):
        wrong.append("does not say why it has its disposition")
    if type(issue.get("checked_by_hand")) is not bool:
        wrong.append("does not say whether it was checked by hand")
    if not issue.get("result"):
        wrong.append("has no result, not even `not measured`")
    if word == "implemented and tested" and not (issue.get("where") and issue.get("test")):
        wrong.append("is implemented and tested without a place and a test")
    if word in ("experimental", "verified existing") and not issue.get("where"):
        wrong.append(f"is {word} and names no place")
    if word == "deferred pending evidence" and not issue.get("needs"):
        wrong.append("is deferred and does not say what it needs")
    for id_ in issue.get("evidence_ids") or []:
        if id_ not in evidence:
            wrong.append(f"names the evidence {id_}, which does not exist")
    for place in issue.get("where") or []:
        for path in place["files"]:
            if not is_on_branch(place["branch"], path):
                wrong.append(f"names {path}, which is not on {place['branch']}")
        for setting in place["settings"]:
            if not has_setting(place["branch"], setting):
                wrong.append(f"names {setting}, which is nowhere in the code on {place['branch']}")
    for name in issue.get("test") or []:
        branch, _, path = name.partition(":")
        if not is_on_branch(branch, path):
            wrong.append(f"names the test {path}, which is not on {branch}")
    return wrong


def text(path: str) -> str:
    return (AUDIT / path).read_text(encoding="utf-8")


def expected() -> dict[str, set[str]]:
    """The ids the audits themselves hold, found without the extraction script."""
    a1 = set()
    for path in (AUDIT / "02-assumption-register").glob("0*.md"):
        a1 |= set(re.findall(r"^### ([A-Z]+-\d{3}) ·", path.read_text(encoding="utf-8"), re.M))
    gaps = text("agent-2/02-gap-analysis.md")
    gaps = gaps[gaps.index("## 1. The shop itself") : gaps.index("## The nine findings")]
    rows = re.findall(r"^\| (R-\d[^|]*|new|run length) \|", gaps, re.M)
    listed = set(re.findall(r"^\| \**(R-\d{3})", text("agent-2/01-independent-reality.md"), re.M))
    a3 = text("agent-3/02-complete-assumption-register.md")
    full = set(re.findall(r"^### ([A-Z]+-\d+)\. ", a3, re.M))
    short = set(re.findall(r"^\| (X-\d+) \|", a3, re.M))
    return {
        "a1": {f"A1:{i}" for i in a1},
        "a2": {f"A2:{i}" for i in listed} | {"A2:R-new", "A2:R-run-length"},
        "a2_rows": set(range(len(rows))),
        "a3": {f"A3:{i}" for i in full},
        "a3_short": {f"A3:{i}" for i in short},
    }


def main() -> int:
    entries, issues = load("source_entries.jsonl"), load("issues.jsonl")
    wrong: list[str] = []

    def check(ok: bool, message: str) -> None:
        if not ok:
            wrong.append(message)

    ids = Counter(e.get("id") for e in entries)
    names = Counter(i.get("issue") for i in issues)
    for id_, n in ids.items():
        check(n == 1, f"entry id {id_} is used {n} times")
    for name, n in names.items():
        check(n == 1, f"issue {name} is used {n} times")

    for e in entries:
        id_ = e.get("id")
        check(not ENTRY_FIELDS - e.keys(), f"{id_} lacks {sorted(ENTRY_FIELDS - e.keys())}")
        check(bool(e.get("issue")), f"{id_} has no issue")
        check(
            not e.get("issue") or e["issue"] in names,
            f"{id_} points to {e.get('issue')}, which is not in issues.jsonl",
        )
        check(bool(e.get("title")) and bool(e.get("summary")), f"{id_} has no title or summary")
        check(e.get("kind") in KINDS, f"{id_} has the unknown kind {e.get('kind')}")
        check(
            e.get("disposition_hint") in HINTS,
            f"{id_} has the unknown hint {e.get('disposition_hint')}",
        )
        check(
            e.get("priority_in_audit") in PRIORITIES,
            f"{id_} has the unknown priority {e.get('priority_in_audit')}",
        )
        check(
            (AUDIT / e.get("file", "?")).is_file(),
            f"{id_} names a file that does not exist: {e.get('file')}",
        )

    points_to = {e.get("id"): e.get("issue") for e in entries}
    check(
        PAGE.is_file() and PAGE.read_text(encoding="utf-8") == page(),
        f"{PAGE.name} does not fit the register: run register_readiness.py",
    )
    evidence = known_evidence()
    listed = (REGISTER.parent / "02-newly-found-issues.md").read_text(encoding="utf-8")
    new = {f"NF-{n}" for n in re.findall(r"^\| N-(\d\d+) \|", listed, re.M)}
    check(not new - names.keys(), f"newly found and missing: {sorted(new - names.keys())}")
    for i in issues:
        name = i.get("issue")
        check(not ISSUE_FIELDS - i.keys(), f"{name} lacks {sorted(ISSUE_FIELDS - i.keys())}")
        if i.get("group") == "newly-found":
            check(name in new, f"{name} is not in 02-newly-found-issues.md")
        else:
            check(bool(i.get("sources")), f"{name} has no sources")
        for message in wrong_disposition(i, evidence):
            check(False, f"{name} {message}")
        for source in i.get("sources") or []:
            check(
                points_to.get(source) == name,
                f"{name} lists {source}, which points to {points_to.get(source)}",
            )
        check(
            i.get("work_package") in PACKAGES,
            f"{name} has the unknown work package {i.get('work_package')}",
        )
        if str(name).startswith("RB-"):
            check(i.get("severity") in ("P0", "P1", "P2", "P3"), f"{name} has no severity")
    listed = Counter(s for i in issues for s in i.get("sources") or [])
    for id_ in ids:
        check(listed[id_] == 1, f"{id_} stands in the sources of {listed[id_]} issues, not one")

    want = expected()
    for key, size, label in (
        ("a1", 262, "Agent 1 register entries"),
        ("a2", 172, "Agent 2 gap entries (170 numbered lines and 2 rows without a number)"),
        ("a2_rows", 156, "rows in Agent 2's gap tables"),
        ("a3", 129, "Agent 3 full entries"),
        ("a3_short", 46, "Agent 3 short entries"),
    ):
        check(
            len(want[key]) == size, f"the audit itself holds {len(want[key])} {label}, not {size}"
        )
        if key != "a2_rows":
            lost = sorted(want[key] - ids.keys())
            check(not lost, f"{len(lost)} {label} are missing: {', '.join(lost[:12])}")
    found = {
        "Agent 1 register entries": sum(
            e["file"].startswith("02-assumption-register/") for e in entries
        ),
        "Agent 2 R- entries": sum(e["id"].startswith("A2:R-") for e in entries),
        "Agent 3 full entries": sum(
            e["id"] in want["a3"] and "02-complete" in e["file"] for e in entries
        ),
        "Agent 3 short entries": sum(e["id"].startswith("A3:X-") for e in entries),
    }
    for (label, n), size in zip(found.items(), (262, 172, 129, 46), strict=True):
        check(n == size, f"{n} {label}, not {size}")

    if wrong:
        print(f"FAIL: {len(wrong)} problems")
        for line in wrong[:60]:
            print(" -", line)
        return 1

    print(f"{len(entries)} source entries, {len(issues)} issues\n")
    print("Against the audits' own totals")
    for label, n in found.items():
        print(f"  {n:5d}  {label}")
    print("         (Agent 2: 156 table rows, 170 numbered lines, 2 rows without a number)")
    kinds = Counter((e["kind"], e["source"]) for e in entries)
    print(f"\n{'Entries by kind':18s}{'A1':>6s}{'A2':>6s}{'A3':>6s}{'All':>6s}")
    for kind in sorted(KINDS):
        row = [kinds[kind, s] for s in ("A1", "A2", "A3")]
        print(f"  {kind:16s}" + "".join(f"{n:6d}" for n in [*row, sum(row)]))
    total = Counter(e["source"] for e in entries)
    print(
        f"  {'all':16s}"
        + "".join(f"{n:6d}" for n in [total["A1"], total["A2"], total["A3"], len(entries)])
    )
    gaps = [i for i in issues if i["group"] == "open"]
    levels = ("P0", "P1", "P2", "P3")
    by = Counter((i["work_package"], i["severity"]) for i in gaps)
    print(f"\n{'Gaps by package':18s}" + "".join(f"{s:>6s}" for s in [*levels, "All"]))
    for package in sorted(PACKAGES):
        row = [by[package, s] for s in levels]
        print(f"  {package:16s}" + "".join(f"{n:6d}" for n in [*row, sum(row)]))
    row = [sum(by[p, s] for p in PACKAGES) for s in levels]
    print(f"  {'all':16s}" + "".join(f"{n:6d}" for n in [*row, len(gaps)]))
    kind_of = {i["issue"]: i["group"] for i in issues}
    to = Counter(kind_of[e["issue"]] for e in entries)
    groups = Counter(kind_of.values())
    print("\nWhere the entries go")
    for key, label in (
        ("open", "gaps"),
        ("verified-existing", "groups of working behaviour"),
        ("usage-rule", "usage rules"),
    ):
        print(f"  {to[key]:5d}  entries in {groups[key]} {label}")
    print(f"  {groups['newly-found']:5d}  newly found gaps, which no audit entry names")
    groups_of = [("P0", "P0"), ("P1", "P1"), ("P2", "P2"), ("P3", "P3"), (None, "none")]
    word_of = Counter((i["disposition"], i["severity"]) for i in issues)
    print(f"\n{'Disposition':28s}" + "".join(f"{s:>6s}" for _, s in [*groups_of, (0, "All")]))
    for word in DISPOSITIONS:
        row = [word_of[word, s] for s, _ in groups_of]
        print(f"  {word:26s}" + "".join(f"{n:6d}" for n in [*row, sum(row)]))
    hand = Counter(i["checked_by_hand"] for i in issues)
    print(f"  checked by hand: {hand[True]}, not: {hand[False]}")
    print(
        "\nOK: every entry has an issue, every audited issue has sources and nothing from the audits "
        "is missing.\nEvery issue has one of the six dispositions, and every file, setting, test and "
        "evidence id it names exists. That says nothing about whether a test passes or a rule is true."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
