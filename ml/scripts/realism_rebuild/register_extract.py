"""Read the three reality audits and pull out every entry that has a regular shape.

Plain standard library. Nothing in the audits or the simulator is changed.

    python3 ml/scripts/realism_rebuild/register_extract.py          # counts per group
    python3 ml/scripts/realism_rebuild/register_extract.py --list   # every id and title

`register_build.py` calls `extract()` and joins the result to the hand-read entries
(`register_hand.py`) and to the issues (`register_issues.py`, `register_mapping.txt`).
"""

from __future__ import annotations

# ruff: noqa: E501, ANN001, ANN201 -- mostly lines of prose, and small helpers.
import re
import sys
from collections import Counter
from pathlib import Path

ML = Path(__file__).resolve().parents[2]
AUDIT = ML / "docs" / "reality-audit"
REGISTER = ML / "docs" / "realism-rebuild" / "register"

BLANK = "None, or not applicable"


def read(path: str) -> str:
    return (AUDIT / path).read_text(encoding="utf-8")


def plain(text: str) -> str:
    """Markdown to one line of plain text."""
    text = re.sub(r"\*\*|(?<!\w)`|`(?!\w)|`", "", text)
    return " ".join(text.split())


def sentences(text: str, count: int = 2, limit: int = 420) -> str:
    """The first sentences of a text, whole ones only."""
    text = plain(text)
    parts = re.split(r'(?<=[.!?])["”)]?\s+(?=[A-Z"“(])', text)
    out = " ".join(parts[:count])
    if len(out) > limit:
        out = parts[0]
    if len(out) > limit:
        out = out[:limit].rsplit(" ", 1)[0] + " ..."
    return out


def cells(line: str) -> list[str]:
    """The cells of one Markdown table row."""
    body = line.strip()
    body = body[1:] if body.startswith("|") else body
    body = body[:-1] if body.endswith("|") else body
    return [c.strip() for c in body.split("|")]


def section(text: str, heading: str) -> str:
    """The text under one heading, up to the next heading of the same level or higher."""
    level = len(heading) - len(heading.lstrip("#"))
    start = text.index("\n" + heading) + 1
    after = text.index("\n", start)
    end = re.search(rf"^#{{1,{level}}} ", text[after:], re.M)
    return text[after : after + end.start()] if end else text[after:]


def table_rows(text: str) -> list[list[str]]:
    """Rows of every table in a text, without header and ruler rows."""
    rows: list[list[str]] = []
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if not line.startswith("|") or re.match(r"^\|[\s:|-]+\|$", line):
            continue
        if i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|$", lines[i + 1]):
            continue
        rows.append(cells(line))
    return rows


def numbered(text: str) -> list[str]:
    """Items of a numbered list, one per line."""
    return [m[1] for m in re.finditer(r"^\d+\. (.+)$", text, re.M)]


def p_level(text: str) -> str | None:
    """The highest priority a text names, if it names one."""
    found = re.findall(r"\bP([0-3])\b", text)
    return f"P{min(found)}" if found else None


def entry(id_, source, file, title, summary, kind, status=None, priority=None, code=None):
    return {
        "id": f"{source}:{id_}",
        "source": source,
        "file": file,
        "title": plain(title),
        "summary": plain(summary),
        "kind": kind,
        "status_in_audit": plain(status) if status else None,
        "priority_in_audit": priority,
        "code_path": plain(code) if code else None,
    }


# --- Agent 1 -----------------------------------------------------------------------------


def agent1_register() -> list[dict]:
    out = []
    for path in sorted((AUDIT / "02-assumption-register").glob("0[1-9]*.md")):
        text = path.read_text(encoding="utf-8")
        file = f"02-assumption-register/{path.name}"
        for m in re.finditer(r"^### ([A-Z]+-\d+) · (.+?)\n(.*?)(?=^#{1,3} |\Z)", text, re.S | re.M):
            fields = {
                k: v.strip()
                for k, v in re.findall(
                    r"^- \*\*([^*]+?):\*\*(.*?)(?=^- \*\*[^*]+?:\*\*|\Z)", m[3], re.S | re.M
                )
            }
            assert len(fields) == 14, (m[1], sorted(fields))
            importance = re.match(r"High|Medium|Low", fields["Validate"])
            row = entry(
                m[1],
                "A1",
                file,
                m[2],
                sentences(fields["Assumes"]),
                "assumption",
                fields["Status"].split("\n")[0].rstrip("."),
                importance[0] if importance else None,
                sentences(fields["Where"], 1, 300),
            )
            row["_objection"] = sentences(fields["May be unrealistic"], 1, 300)
            row["_ask"] = plain(fields["Ask"]).strip('"')
            row["_basis"] = plain(fields["Basis"])
            out.append(row)
    return out


def agent1_papers() -> list[dict]:
    out = []
    file = "18-source-coverage-and-outstanding-unknowns.md"
    text = read(file)
    for c in table_rows(section(text, "## Disagreements found between the code")):
        out.append(
            entry(
                f"DISC-{c[0]}", "A1", file, sentences(c[1], 1, 140), c[1], "discrepancy", code=c[2]
            )
        )
    for c in table_rows(section(text, "## Outstanding unknowns")):
        out.append(entry(f"UNK-{c[0]}", "A1", file, c[1], f"{c[1]}. {c[2]}", "question", "Open"))
    file = "13-ten-simulated-store-case-studies.md"
    text = read(file)
    for i, c in enumerate(table_rows(section(text, "## Things that hang together")), 1):
        out.append(
            entry(
                f"CASE-OK-{i}",
                "A1",
                file,
                sentences(c[0], 1),
                f"{plain(c[0])} Seen in: {plain(c[1])}",
                "case-study",
                "Hangs together",
            )
        )
    for i, c in enumerate(table_rows(section(text, "## Things an owner would not recognise")), 1):
        out.append(
            entry(
                f"CASE-NO-{i}",
                "A1",
                file,
                sentences(c[0], 1),
                f"{plain(c[0])} Seen in: {plain(c[1])} (register {plain(c[2])})",
                "case-study",
                "An owner would not recognise it",
            )
        )
    missing = section(text, "## What is missing from every story")
    for i, m in enumerate(re.finditer(r"^- \*\*(.+?)\.\*\* (.+)$", missing, re.M), 1):
        out.append(
            entry(f"CASE-MISS-{i}", "A1", file, m[1], m[2], "case-study", "Missing from all ten")
        )
    return out


# --- Agent 2 -----------------------------------------------------------------------------


def expand(ids: str, real: set[int]) -> list[int]:
    """`R-040 to R-048, R-051` to the numbers it covers that the audit's own list holds."""
    out: list[int] = []
    for part in ids.split(","):
        nums = [int(n) for n in re.findall(r"R-(\d+)", part)]
        if " to " in part and len(nums) == 2:
            out += [n for n in range(nums[0], nums[1] + 1) if n in real]
        else:
            out += nums
    return out


def agent2_gap_rows() -> tuple[list[dict], int]:
    """One entry per id. Returns them and the number of table rows they came from."""
    file = "agent-2/02-gap-analysis.md"
    text = read(file)
    real = {
        int(n)
        for n in re.findall(r"^\| \**R-(\d{3})", read("agent-2/01-independent-reality.md"), re.M)
    }
    body = text[text.index("## 1. The shop itself") : text.index("## The nine findings")]
    rows = [c for c in table_rows(body) if re.match(r"R-\d|new$|run length$", c[0])]
    single = {
        n for c in rows if c[0].startswith("R-") for n in expand(c[0], real) if "to" not in c[0]
    }
    out = []
    for c in rows:
        verdict = c[3]
        why = c[4] if len(c) > 4 else ""
        priority = "Skip" if "Skip" in why else p_level(why)
        if c[0] == "new":
            ids = ["R-new"]
        elif c[0] == "run length":
            ids = ["R-run-length"]
        else:
            nums = expand(c[0], real)
            if " to " in c[0]:  # R-043 and R-044 have a row of their own
                nums = [n for n in nums if n not in single]
            ids = [f"R-{n:03d}" for n in nums]
        code = "; ".join(dict.fromkeys(re.findall(r"`([^`]+\.py)`", c[2])))
        for id_ in ids:
            if any(e["id"] == f"A2:{id_}" for e in out):
                continue  # R-246 has a second row that only says "See R-144"
            out.append(
                entry(
                    id_,
                    "A2",
                    file,
                    c[1],
                    f"Expected in a real shop: {plain(c[1])}. In the simulator: {sentences(c[2], 2)}",
                    "gap",
                    verdict,
                    priority,
                    code or None,
                )
            )
    return out, len(rows)


def agent2_rest() -> list[dict]:
    out = []
    file = "agent-2/02-gap-analysis.md"
    text = read(file)
    for m in re.finditer(r"^\*\*(F-\d)\. (.+?) \((.+?)\)\*\*\n(.+)$", text, re.M):
        out.append(
            entry(m[1], "A2", file, m[2], sentences(m[4], 2), "finding", None, p_level(m[3]))
        )
    right = section(text, "## What the simulator gets right that I did not expect")
    for i, m in enumerate(re.finditer(r"^- (.+)$", right, re.M), 1):
        out.append(
            entry(
                f"RIGHT-{i}",
                "A2",
                file,
                sentences(m[1], 1, 140),
                m[1],
                "finding",
                "Stronger than expected",
            )
        )

    file = "agent-2/03-unknown-unknowns.md"
    text = read(file)
    for m in re.finditer(
        r"^### (N-\d+)\. (.+?) \((Group .+?)\)\n(.*?)(?=^#{2,3} |\Z)", text, re.S | re.M
    ):
        body = plain(m[4])
        out.append(
            entry(
                m[1],
                "A2",
                file,
                m[2],
                sentences(re.sub(r"^What the simulator does\. ", "", body), 2),
                "finding",
                m[3],
                p_level(m[3]),
            )
        )
    for c in table_rows(section(text, "## Shorter findings")):
        title = re.match(r"\*\*(.+?)\*\*", c[1])
        out.append(
            entry(
                c[0],
                "A2",
                file,
                title[1].rstrip(".:"),
                sentences(c[1], 3),
                "finding",
                f"Group {c[2]}",
                p_level(c[3]),
            )
        )
    for i, c in enumerate(table_rows(section(text, "## The reverse list")), 1):
        out.append(
            entry(
                f"REV-{i:02d}",
                "A2",
                file,
                sentences(c[0], 1, 200),
                f"{plain(c[0])}. Why it may be disputed: {sentences(c[2], 1)}",
                "finding",
                "Present, a retailer would likely dispute it",
                None,
                c[1],
            )
        )
    for c in table_rows(section(text, "## My twenty predictions, scored")):
        out.append(
            entry(
                c[0],
                "A2",
                file,
                f"Prediction: {c[1]}",
                f"Predicted: {plain(c[1])}. Found: {sentences(c[2], 2)}",
                "finding",
                f"Prediction {plain(c[3])}",
            )
        )

    file = "agent-2/01b-fifteen-viewpoints-and-predictions.md"
    text = read(file)
    for m in re.finditer(r"^\| ((?:V|U)-\d+) \|.*$", text, re.M):
        c = cells(m[0])
        if c[0].startswith("V"):
            row = entry(
                c[0],
                "A2",
                file,
                sentences(c[1], 1, 160),
                c[1],
                "finding",
                "Imagined viewpoint (a hypothesis)",
            )
            row["_rests_on"] = re.findall(r"R-\d{3}", c[2])
        else:
            title = re.match(r"\*\*(.+?)\*\*", c[1])
            row = entry(
                c[0],
                "A2",
                file,
                title[1].rstrip(".:"),
                f"{plain(c[1])} {plain(c[2])}",
                "gap",
                "Hypothesis written before the code was read",
            )
        out.append(row)

    file = "agent-2/04-questions-for-retailers.md"
    text = read(file)
    for c in table_rows(section(text, "## The ten to ask if you only have fifteen minutes")):
        row = entry(
            f"Q-{int(c[0]):02d}",
            "A2",
            file,
            c[1],
            f"{plain(c[1])} (tests {plain(c[2])})",
            "question",
        )
        row["_tests"] = re.findall(r"[NRSF]-\d+", c[2])
        out.append(row)
    for c in table_rows(section(text, "## The full list")):
        row = entry(
            f"Q-{c[0]}",
            "A2",
            file,
            c[1],
            f"{plain(c[1])} Simulator today: {plain(c[2])}",
            "question",
        )
        row["_tests"] = re.findall(r"[NRSF]-\d+", c[2])
        out.append(row)
    out.append(
        entry(
            "Q-LAST",
            "A2",
            file,
            "What have I not asked about that matters in running your shop?",
            "The question to end every conversation with. The answers are the only way to find what the audit, too, did not think of.",
            "question",
        )
    )

    file = "agent-2/05-coverage.md"
    text = read(file)
    for i, item in enumerate(numbered(section(text, "## What remains unaudited")), 1):
        out.append(
            entry(
                f"UNAUDITED-{i}",
                "A2",
                file,
                sentences(item, 1, 160),
                item,
                "question",
                "Not audited",
            )
        )
    return out


# --- Agent 3 -----------------------------------------------------------------------------


def agent3_register() -> list[dict]:
    file = "agent-3/02-complete-assumption-register.md"
    text = read(file)
    out = []
    for m in re.finditer(r"^### ([A-Z]+-\d+)\. (.+?)\n(.*?)(?=^#{1,3} |\Z)", text, re.S | re.M):
        f = {}
        for line in m[3].splitlines():
            hit = re.match(r"\| (\d+)\. .*? \| (.*) \|$", line)
            if hit:
                f[int(hit[1])] = "" if hit[2] == BLANK else hit[2]
        assert len(f) == 14, (m[1], len(f))
        example = (
            f" Example: {sentences(f[9], 1, 200)}"
            if "baseline" in f[9].lower() or "store-" in f[9]
            else ""
        )
        row = entry(
            m[1],
            "A3",
            file,
            m[2],
            sentences(f[2], 1, 260) + example,
            "assumption",
            None,
            f[13],
            f[8],
        )
        if len(row["summary"]) < 60:  # "None" or "Drawn" says nothing without the assumption
            row["summary"] = f"{row['title']}. How it works: {row['summary']}"
        row["_objection"] = sentences(f[10], 1, 260)
        out.append(row)
    for c in table_rows(text[text.index("## Part 2. Parameters") :]):
        out.append(
            entry(
                c[0],
                "A3",
                file,
                c[1],
                f"{plain(c[1])}. Values: {plain(c[2])}",
                "assumption",
                "Short entry, not judged",
                None,
                c[3],
            )
        )
    return out


def rows_as(prefix, file, text, heading, kind, build, width=2) -> list[dict]:
    """Turn each row of the tables under a heading into an entry."""
    out = []
    for i, c in enumerate(table_rows(section(text, heading)), 1):
        title, summary, status, priority = build(c)
        out.append(
            entry(f"{prefix}-{i:0{width}d}", "A3", file, title, summary, kind, status, priority)
        )
    return out


def items_as(prefix, file, text, heading, kind, status) -> list[dict]:
    return [
        entry(
            f"{prefix}-{i}", "A3", file, sentences(item, 1, 180), sentences(item, 3), kind, status
        )
        for i, item in enumerate(numbered(section(text, heading)), 1)
    ]


def agent3_rest() -> list[dict]:
    out: list[dict] = []

    file = "agent-3/01-founder-friendly-executive-summary.md"
    text = read(file)
    for c in table_rows(section(text, "## Ten findings, with the evidence")):
        out.append(
            entry(
                f"F-{c[0]}",
                "A3",
                file,
                c[1],
                f"{plain(c[1])} {sentences(c[2], 1)} {sentences(c[3], 1)}",
                "finding",
                "Measured",
            )
        )
    out += rows_as(
        "RECOGNISE",
        file,
        text,
        "### What they would recognise",
        "finding",
        lambda c: (c[0], f"{c[0]}: {c[1]}", "A retailer would recognise it", None),
        1,
    )
    out += rows_as(
        "DISPUTE",
        file,
        text,
        "### What they would dispute",
        "finding",
        lambda c: (
            c[0],
            f"{c[0]}. A retailer would say: {c[1]}",
            "A retailer would dispute it",
            None,
        ),
    )
    out += items_as("FORGOT", file, text, "### What they would say we forgot", "gap", "Absent")

    file = "agent-3/11-interactions-and-feedback-loops.md"
    text = read(file)
    out += rows_as(
        "PAIR",
        file,
        text,
        "## The connections, measured",
        "finding",
        lambda c: (
            f"Paired run: {c[0]}",
            f"{c[0]}: gross margin {c[1]}, units {c[2]}, first choices missed {c[3]}, cash {c[4]}, days unchanged {c[5]}. {c[6]}.",
            "Paired run, 12 shops, 365 days, seed 42",
            None,
        ),
    )
    out += rows_as(
        "LOOP",
        file,
        text,
        "## The loops that exist",
        "finding",
        lambda c: (
            c[0],
            f"{sentences(c[1], 1)} Measured: {sentences(c[2], 1)} Realistic? {c[3]}",
            "Present",
            None,
        ),
        1,
    )
    out += rows_as(
        "NOLOOP",
        file,
        text.replace(
            "### The missing upward loop, measured", "## The missing upward loop, measured"
        ),
        "## The loops that are missing",
        "gap",
        lambda c: (c[0], f"{c[0]}. Here: {c[1]}", "Absent", None),
    )
    out += rows_as(
        "GROWTH",
        file,
        text,
        "### The missing upward loop, measured",
        "finding",
        lambda c: (c[0], f"{c[0]}: {c[1]}", "Measured", None),
        1,
    )
    out += rows_as(
        "INDEP",
        file,
        text,
        "## Things that are independent and should not be",
        "gap",
        lambda c: (f"Independent here: {c[0]}", f"{c[0]}. Here: {c[1]}", "Unrelated", None),
    )
    regular = section(text, "## Artificial predictability, and its opposite")
    for i, c in enumerate(table_rows(regular), 1):
        kind = "Too regular" if i <= 6 else "Too random"
        out.append(
            entry(
                f"PREDICT-{i:02d}",
                "A3",
                file,
                f"{kind}: {c[0]}",
                f"{c[1]}. A real shop: {c[2]}",
                "finding",
                kind,
            )
        )
    out += rows_as(
        "PILE",
        file,
        text,
        "## What piles up over time",
        "finding",
        lambda c: (c[0], f"{c[0]}: {c[1]}", "Measured", None),
        1,
    )
    out += rows_as(
        "YEARDAY",
        file,
        text,
        "## Businesses that look right by the year",
        "case-study",
        lambda c: (
            f"{c[0]}: right by the year, wrong by the day",
            f"Looks right: {c[1]}. Is wrong: {c[2]}",
            "Measured",
            None,
        ),
        1,
    )

    file = "agent-3/12-missing-real-world-behaviours.md"
    text = read(file)
    for m in re.finditer(
        r"^### (\d+)\. (.+?) \(hypotheses\)\n(.*?)(?=^#{2,3} |\Z)", text, re.S | re.M
    ):
        for i, c in enumerate(table_rows(m[3]), 1):
            out.append(
                entry(
                    f"VIEW-{int(m[1]):02d}-{i}",
                    "A3",
                    file,
                    sentences(c[0], 1, 170),
                    f"{m[2]} might say: {plain(c[0])} In the simulator: {sentences(c[1], 1)}",
                    "gap",
                    re.split(r"[.,(]", c[1])[0],
                    p_level(c[2]) or ("No" if c[2].startswith("No") else None),
                )
            )
    for prefix, heading, status in (
        ("CANNOT", "### Things that happen in reality but cannot happen here", "Absent"),
        (
            "RARE",
            "### Things that happen here but would rarely happen in reality",
            "Present, rare in reality",
        ),
        ("REASON", "### Things that happen for the wrong reasons", "Wrong reason"),
        ("EASY", "### Things that are unrealistically easy for the owner", "Unrealistically easy"),
        (
            "INFO",
            "### Things that require information the owner would not possess",
            "Information the owner would not have",
        ),
        (
            "RULE",
            "### Things that become impossible because of hardcoded rules",
            "Impossible by rule",
        ),
    ):
        out += items_as(prefix, file, text, heading, "gap", status)
    none = section(text, "### Things with no consequences when they should have them")
    for i, m in enumerate(re.finditer(r"\d\. (.+?)(?= \d\. |$)", plain(none)), 1):
        out.append(
            entry(
                f"FREE-{i}",
                "A3",
                file,
                sentences(m[1], 1),
                f"Has no consequence in the simulator: {m[1]}",
                "gap",
                "No consequence",
            )
        )
    out += rows_as(
        "IRRATIONAL",
        file,
        text,
        "### Behaviours engineers might call irrational",
        "gap",
        lambda c: (
            c[0],
            f"{c[0]}. In the simulator: {sentences(c[1], 2)}",
            re.split(r"[.,:(]", c[1])[0],
            None,
        ),
        1,
    )

    file = "agent-3/14-adversarial-realism-tests.md"
    text = read(file)
    for c in table_rows(section(text, "## Summary")):
        actual = re.search(
            rf"^## {c[0]}\. .*?What actually happens in our simulator \| (.+?) \|$",
            text,
            re.S | re.M,
        )
        out.append(
            entry(
                f"SCEN-{int(c[0]):02d}",
                "A3",
                file,
                c[1],
                f"Can it happen? {plain(c[2])} {sentences(actual[1], 2)}",
                "scenario",
                sentences(c[2], 1, 60),
            )
        )

    file = "agent-3/15-ai-training-and-evaluation-risks.md"
    text = read(file)
    out += rows_as(
        "GAME",
        file,
        text,
        "## Policies that win here and lose in a real shop",
        "ai-risk",
        lambda c: (
            f"Policy that games the score: {c[0]}",
            f"{c[1]}. {sentences(c[2], 1)}",
            sentences(c[3], 1, 60),
            None,
        ),
        1,
    )
    for m in re.finditer(
        r"^### (\d)\. (.+?)\n(.*?)(?=^#{2,3} |^---|\Z)",
        text[text.index("## Four risks") : text.index("## The nine tasks")],
        re.S | re.M,
    ):
        body = re.sub(r"^- ", "", m[3].strip(), flags=re.M)
        out.append(
            entry(
                f"RISK-{m[1]}",
                "A3",
                file,
                m[2],
                sentences(body.split("\n|")[0], 2),
                "ai-risk",
                "Applies to every task",
            )
        )
    for i, c in enumerate(table_rows(section(text, "### 2. What the score counts")), 1):
        out.append(
            entry(
                f"SCORE-{i}",
                "A3",
                file,
                f"The score counts: {plain(c[0])}",
                sentences(c[1], 2),
                "ai-risk",
                "Read in the tool's header",
            )
        )
    for m in re.finditer(
        r"^### (\d)\. (.+?)\n(.*?)(?=^#{2,3} |^---|\Z)",
        text[text.index("## The nine tasks") :],
        re.S | re.M,
    ):
        rows = {c[0]: c[1] for c in table_rows(m[3])}
        easy = rows["Too easy or too predictable?"]
        bad = next(v for k, v in rows.items() if k.startswith("Is the best behaviour"))
        out.append(
            entry(
                f"TASK-{m[1]}",
                "A3",
                file,
                f"AI task: {m[2]}",
                f"Too easy or predictable? {sentences(easy, 1)} Is the best behaviour here bad advice? {sentences(bad, 2)}",
                "ai-risk",
                sentences(easy, 1, 80),
            )
        )
    out += rows_as(
        "USE",
        file,
        text,
        "## What this means for how the simulator is used",
        "ai-risk",
        lambda c: (f"Use: {c[0]}", f"{c[0]}: {c[1]}", sentences(c[1], 1, 80), None),
        1,
    )

    file = "agent-3/16-prioritised-realism-improvement-roadmap.md"
    text = read(file)
    for m in re.finditer(r"^\| (P[012]-\d+) \|.*$", text, re.M):
        c = cells(m[0])
        title = re.match(r"\*\*(.+?)\*\*", c[1])
        out.append(
            entry(
                c[0],
                "A3",
                file,
                title[1].rstrip(".:"),
                f"{sentences(c[1], 2)} Why: {sentences(c[2], 1)}",
                "roadmap",
                None,
                c[0][:2],
            )
        )
    for i, item in enumerate(re.split(r"(?<=\.) ", plain(section(text, "## P3. Nice to have"))), 1):
        out.append(
            entry(f"P3-{i}", "A3", file, item.rstrip("."), item, "roadmap", "Nice to have", "P3")
        )
    out += rows_as(
        "UNNEEDED",
        file,
        text,
        "## Unnecessary",
        "roadmap",
        lambda c: (c[0], f"{c[0]}. Why not: {c[1]}", "Unnecessary", None),
        1,
    )
    dont = section(text, "## What I would not do")
    for i, m in enumerate(re.finditer(r"^- \*\*(.+?)\*\*(.*)$", dont, re.M), 1):
        out.append(
            entry(
                f"DONOT-{i}",
                "A3",
                file,
                m[1].rstrip("."),
                m[1] + m[2],
                "roadmap",
                "Advice on how to work",
            )
        )

    file = "agent-3/17-questions-for-real-retailers.md"
    text = read(file)
    for c in table_rows(section(text, "## If you only get one hour")):
        row = entry(
            f"Q-{int(c[0]):02d}", "A3", file, c[1], f"{plain(c[1])} {plain(c[2])}.", "question"
        )
        row["_tests"] = re.findall(r"[A-Z]-\d+", c[3])
        out.append(row)
    for letter, heading in (
        ("SHOP", "## The shop"),
        ("CUST", "## Customers and demand"),
        ("OWNER", "## The owner's own behaviour"),
        ("STAFF", "## Staff and daily operations"),
        ("SUPPLY", "## Suppliers"),
        ("MONEY", "## Money"),
        ("DATA", "## Data and systems"),
        ("WORLD", "## The outside world"),
        ("FOUNDER", "## Questions the founders can answer"),
    ):
        for i, c in enumerate(table_rows(section(text, heading)), 1):
            row = entry(
                f"Q-{letter}-{i}",
                "A3",
                file,
                c[0],
                plain(c[0]) if letter != "FOUNDER" else f"{plain(c[0])} {plain(c[1])}",
                "question",
            )
            row["_tests"] = re.findall(r"[A-Z]-\d+", c[1])
            out.append(row)

    file = "agent-3/18-source-coverage-and-outstanding-unknowns.md"
    text = read(file)
    for i, item in enumerate(numbered(section(text, "## Outstanding unknowns")), 1):
        out.append(entry(f"UNK-{i}", "A3", file, sentences(item, 1, 170), item, "question", "Open"))
    for i, c in enumerate(
        table_rows(section(text, "### Where their documents are out of date")), 1
    ):
        out.append(
            entry(
                f"OUTDATED-{i}",
                "A3",
                file,
                f"Out-of-date note: {plain(c[0])}",
                f"An earlier paper says: {plain(c[0])}. In the audited version: {sentences(c[1], 2)}",
                "discrepancy",
                "The paper is out of date",
            )
        )
    for i, c in enumerate(
        table_rows(section(text, "### What their documents hold that mine lack")), 1
    ):
        out.append(
            entry(
                f"ANSWER-{i}",
                "A3",
                file,
                f"Beside the owner's answers: {plain(c[0])}",
                f"Said: {plain(c[0])}. Baseline: {sentences(c[1], 2)} {sentences(c[2], 1)}",
                "finding",
                sentences(c[2], 1, 90),
            )
        )
    for i, item in enumerate(numbered(section(text, "### Five corrections I made")), 1):
        out.append(
            entry(
                f"CORR-{i}",
                "A3",
                file,
                sentences(item, 1, 120),
                sentences(item, 3),
                "discrepancy",
                "Corrected by the audit itself",
            )
        )

    file = "agent-3/10-data-quality-and-human-errors.md"
    text = read(file)
    clean = section(text, "## Where the simulated records are too clean")
    for m in re.finditer(r"^### (\d)\. (.+?)\n(.*?)(?=^### |\Z)", clean, re.S | re.M):
        body = re.sub(r"\n\|.*", "", m[3].strip().split("\n\n|")[0])
        out.append(
            entry(
                f"CLEAN-{m[1]}",
                "A3",
                file,
                f"Records too clean: {m[2]}",
                sentences(body, 2) if not body.startswith("|") else m[2],
                "finding",
                "Too clean",
            )
        )
    file = "agent-3/09-external-environment.md"
    text = read(file)
    out += items_as("OUTSIDE", file, text, "## What the outside world cannot do", "gap", "Absent")
    return out


def extract() -> tuple[list[dict], int]:
    """Every regular entry, and the number of rows in Agent 2's gap tables."""
    gap_rows, row_count = agent2_gap_rows()
    entries = (
        agent1_register()
        + agent1_papers()
        + gap_rows
        + agent2_rest()
        + agent3_register()
        + agent3_rest()
    )
    ids = Counter(e["id"] for e in entries)
    twice = [i for i, n in ids.items() if n > 1]
    assert not twice, f"ids used twice: {twice}"
    return entries, row_count


if __name__ == "__main__":
    found, rows = extract()
    groups = Counter(re.sub(r"[-\d]*\d+$", "", e["id"]) for e in found)
    if "--list" in sys.argv:
        for e in found:
            print(f"{e['id']}\t{e['title'][:110]}")
    else:
        for name, n in groups.items():
            print(f"{n:5d}  {name}")
        print(f"{len(found):5d}  in all; Agent 2's gap tables have {rows} rows")
