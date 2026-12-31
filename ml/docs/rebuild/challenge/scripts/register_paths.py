"""Does every file and name that a register line points to exist? From ml/."""

import json
import re
from pathlib import Path

ROOT = Path("src/jambo_ml/simulate")
files = {str(p.relative_to(ROOT)): p.read_text() for p in ROOT.rglob("*.py")}
lines = none = 0
for path in sorted(Path("docs/rebuild/register").glob("*.jsonl")):
    for number, line in enumerate(path.read_text().splitlines(), 1):
        row = json.loads(line)
        lines += 1
        none += not row["code"]
        for part in filter(None, (p.strip() for p in row["code"].split(";"))):
            name, _, names = part.partition(":")
            name = name.split(" ")[0]
            if not name.endswith(".py"):
                continue
            hits = [f for f in files if f == name or f.endswith("/" + name)]
            if not hits:
                print(path.name, number, row["source"], "no such file:", name)
                continue
            text = "\n".join(files[h] for h in hits)
            for one in re.findall(r"[A-Za-z_][\w.]*", re.sub(r"\(.*?\)|\d+(-\d+)?", "", names)):
                last = one.split(".")[-1]
                if not re.search(rf"\b{last}\b", text):
                    print(path.name, number, row["source"], "no such name:", name, one)
print(lines, "lines,", none, "point to no code")
