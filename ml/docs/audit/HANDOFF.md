# Handoff from the audit lane (Shaurya + Claude Code on the web)

Newest entry first. Times are IST. This lane edits only `simulate/audit/`, `tests/audit/` and `docs/audit/`. It reports and never fixes. Findings are in [`FINDINGS.md`](FINDINGS.md).

## 28 Dec 2026, 03:22: tasks 3 and 4 done

**Task 3: habits a model would wrongly learn.** Eight that no document lists, each scored beside the same rule without it. One command, under a minute for four runs:

```bash
uv run python -m jambo_ml.simulate.audit.habits --run <a run's name or folder>
```

- **Read T1 in the findings before anything is trained.** A forecast that knows everything but the later dice wins only 6% to 12% on the daily score over a rule of one line. On four-week totals per item it halves the miss. A score per item over 28 days is needed next to the daily one.
- **For Ishnoor:** H1 (one mix of sizes for every style in a store), H2 (no holiday season) and H4 (Christmas Day is one of the best days). Nothing in the plan of 02:14 or 03:05 covers them.

**Task 4: the data card.** Every number that can be worked out from the files in "With the settings proposed for training data" is right, on all four seeds. **Four sentences elsewhere are not** (C1 to C4 in the findings). C2 matters most: with supplier bills on, only 22% to 52% of the bills that differ from the stock record point to a typing mistake. Codex's `INVOICE-AUDIT.md` came to the same conclusion from the other side.

Numbers here are computed once, except the two tables of the card, which two different programs now agree on.

**Tests:** 2,018 pass, 6 skipped, none fails. Lint and format are clean. Measured on code `4a1cfc9`, before the merges of 02:30 to 03:05.

**Needed from whom:** Shaurya's session, the four sentences. Nobody has to wait for this lane.

**Next:** task 5, planted faults.

## 28 Dec 2026, 02:21: tasks 1 and 2 done, first push

**Task 1: the files are the same on a third machine.** All five fingerprints of the brief came out equal: `eb5db267` (no setting changed, also equal to the full code in the checks lane's brief, and made twice here), `5ac9bc26`, `77a48891`, `20bf091d` and `8c66efe7`. This machine: a cloud Linux container, Intel Xeon at 2.1 GHz, 4 cores, 15 GB of memory, about 60 GB of disk free, Python 3.13.18.

**Task 2: one command attacks any run** and says for each attack "leaks" or "holds". About a minute and a quarter for a run of 32 stores with four at a time, about 20 seconds without the fits:

```bash
uv run python -m jambo_ml.simulate.audit.check --run <a run's name or folder>
```

- `--twin <another run of the same seed>` adds what two runs of one seed give away. `--no-fits` leaves out the slow part.
- It makes an export in a temporary folder and attacks only that. The hidden folder is opened for the marking.
- **Exit code 1 means that something leaks.** Today that is always so, because of the two known rows below. Read the table and not only the code.

**What it says on the four seeds with the thirteen settings:** nothing in one export names a shopper who left with nothing. Two attacks succeed, both known: a small seed is found by trying, and a supplier's bad fortnight gives the exact day a late order comes.

**It agrees with the third audit** (`ml/docs/leak-audit-2026-12-28.md`), which was written elsewhere and which this session read only after its own numbers were out: 426 of 517 late orders on seed 42 in both, and 93.5% and 98.1% for the two twin runs in both.

**Tests:** 1,964 passed before anything was added, 6 skipped. With this lane's tests 2,003, 6 skipped, none fails. Lint and format are clean.

**Next:** task 3 (habits), then 4 (the data card) and 5 (planted faults).
