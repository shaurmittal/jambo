# Patches from the independent checker

Nothing here is switched on, and nothing under `ml/src` on this branch is changed by it.

| Patch | Cut against | What it adds |
| --- | --- | --- |
| `markdown-coin.diff` | `c8930fef` | `markdown_coin`, off by default: a coin decides which shoes get their first markdown, so that experiment 3 can be asked at all. With its tests, its paper (`docs/world/MARKDOWN-COIN.md`) and its lines in the data card |

```bash
git apply ml/docs/rebuild/readiness/trial/markdown-coin.diff
```

It is for runs of an experiment, and must not go into `REBUILT`.
