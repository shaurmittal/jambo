# Handoff from the audit lane (Shaurya + Claude Code on the web)

Newest entry first. Times are IST. This lane edits only `simulate/audit/`, `tests/audit/` and `docs/audit/`. It reports and never fixes. Findings are in [`FINDINGS.md`](FINDINGS.md).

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
