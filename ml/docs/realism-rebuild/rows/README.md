# The saved results behind the report

Copied here on Jan 1, 2027 so that the numbers in `05-before-and-after.md` can be recomputed from the branch. Before this they were only on one Mac, in folders that git ignores. Nothing here is a dataset for training: each file is one line or one row for each shop of a run.

| Folder | What it holds | Made by |
| --- | --- | --- |
| `base-7912a77/` | The joined base, 12 shops, 365 days, seeds 42 and 7, and 15 runs of seed 11: one JSON line for each shop of each run. `j-42` is the control of seed 42. Names beginning with `m` were run on the first-evening mend (`e8b171b`). `bflat-…` is the flat-markup plan on the base (`flat_markup.py`). `paykept-…` is the owner's pay stopped with the same first day's money, `fuller-…` the pay kept with the older rules' first-day money, and `paysame-11` the same script changing nothing, which equals `j-11` byte for byte (`pay_only.py`) | `python -m jambo_ml.simulate.audit.paired run` in a checkout of `ishnoor/realism-rebuild` at `7912a77` |
| `base-bec76cc/` | The stress tests of Jan 1 on the base `bec76cc` (`REBUILT`, 12 shops, 26 weeks, seeds 42, 7 and 11), made with `stress.py` **before it was mended**. The row for six weeks of stock is withdrawn, and those for triple stock and half the hours are weaker than they look | `scripts/realism_rebuild/stress.py` on the base |
| `two-years-b55f44eb-pay.jsonl` | 16 shops (the first four of seeds 42, 7, 101 and 606) for 728 days in four versions: as it is, `owner_pay=false`, only the pay stopped, only the first day's money changed. One line for each shop of each version | `pay_two_years.py` in a checkout of `b55f44eb`; `pay_two_years_table.py` prints the tables |
| `price-mend/` | The same tool on `shaurya/mend-price-kink` (`2cd887d`): controls `uj-42` and `uj-7`, price levels `up…`, no markdowns `unomd…` and `unomark…`, the six-week rule `uws…`, the flat-markup plan `uflat…` and `uhalf…`. Other names are earlier code: `mj-42` and `mflat-42` are the first-evening mend, `k…` the first price mend that was thrown away, `dx32-42` the deep-excess markdown test of section 3, and `pp-…` early tries that the report does not use | The same tool, and `scripts/realism_rebuild/flat_markup.py` |
| `line-a/` | This lane's own line at `5cf2e6e`: for each run the shops (`_stores.parquet`), the scorecard (`_score.parquet`) and the settings (`_meta.json`). Prefix `b` is the audited world, `r` the rebuilt one, then the seed | `scripts/realism_rebuild/run.py` and `summarise.py` |

## Reading them

```bash
# a table of section 1, 2 or 4 (from ml/)
uv run python scripts/realism_rebuild/report_tables.py docs/realism-rebuild/rows/line-a c0 p125,p080,stock3 r42 r7 r11
# the sum of reaction against margin, section 3
uv run python scripts/realism_rebuild/price_reaction.py docs/realism-rebuild/rows/price-mend uj-42 up095-42 0.95
# the paired tool's own comparison: copy two files into data/audit/paired of a checkout of the base, then
uv run python -m jambo_ml.simulate.audit.paired compare j-42 p110-42
```

Not here, because they are too large for git: the day-by-day summaries of this lane's line, and the four-shop sample behind the single histories of section 7. The report's "The commands" section says how to make each again.
