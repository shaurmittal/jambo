# How often each optional form is in the data

Asked by Shaurya's session at 00:36 on 28 Dec 2026, for the data card. Generated data, no real store. The four runs of 1,000 stores with the settings proposed for training (code `4a1cfc9`, thirteen settings, brought up to date at 02:25 for the flat weekends). Each cell: stores, and in brackets their share of the requests the run expects.

**A form is counted here only where it acts.** Row 4 of the [gate](GATE.md) counts what was drawn, and a rule can be drawn and do nothing.

| Mechanism | Form | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
|---|---|---:|---:|---:|---:|
| daily counts | gamma_poisson, shape 1 | 119 (11%) | 118 (11%) | 121 (11%) | 114 (10%) |
| daily counts | gamma_poisson, shape 16 | 120 (11%) | 131 (11%) | 115 (11%) | 104 (11%) |
| daily counts | gamma_poisson, shape 4 | 109 (14%) | 111 (11%) | 113 (11%) | 99 (10%) |
| daily counts | poisson | 330 (33%) | 356 (38%) | 339 (32%) | 332 (38%) |
| daily counts | zero_inflated | 322 (31%) | 284 (28%) | 312 (36%) | 351 (31%) |
| late_entries | off | 187 (18%) | 189 (18%) | 193 (20%) | 210 (22%) |
| late_entries | on | 813 (82%) | 811 (82%) | 807 (80%) | 790 (78%) |
| markdowns | from 10% off | 44 (4%) | 50 (4%) | 45 (4%) | 53 (6%) |
| markdowns | from 20% off | 50 (5%) | 48 (5%) | 43 (6%) | 37 (5%) |
| markdowns | from 30% off | 46 (4%) | 51 (5%) | 55 (6%) | 33 (3%) |
| markdowns | linear | 105 (11%) | 117 (13%) | 131 (13%) | 103 (12%) |
| markdowns | none, by the store's rule | 119 (11%) | 117 (10%) | 117 (10%) | 155 (14%) |
| markdowns | none, shoppers never react | 544 (53%) | 479 (48%) | 497 (50%) | 491 (49%) |
| markdowns | saturating | 92 (11%) | 138 (15%) | 112 (10%) | 128 (13%) |
| receipt_errors | off | 192 (18%) | 198 (18%) | 207 (20%) | 197 (21%) |
| receipt_errors | on | 808 (82%) | 802 (82%) | 793 (80%) | 803 (79%) |
| returns | off | 212 (23%) | 210 (21%) | 194 (17%) | 187 (19%) |
| returns | on | 788 (77%) | 790 (79%) | 806 (83%) | 813 (81%) |
| shrinkage | off | 197 (18%) | 210 (22%) | 184 (18%) | 174 (15%) |
| shrinkage | on | 803 (82%) | 790 (78%) | 816 (82%) | 826 (85%) |
| styles | even | 184 (20%) | 194 (18%) | 207 (20%) | 208 (23%) |
| styles | mostly basic | 194 (18%) | 202 (22%) | 191 (20%) | 187 (16%) |
| styles | mostly fads | 216 (19%) | 202 (17%) | 206 (23%) | 203 (18%) |
| styles | mostly seasonal | 216 (25%) | 203 (20%) | 181 (16%) | 196 (18%) |
| styles | mostly slow starts | 190 (19%) | 199 (24%) | 215 (21%) | 206 (24%) |
| trends | off | 485 (49%) | 475 (49%) | 493 (52%) | 506 (50%) |
| trends | on | 515 (51%) | 525 (51%) | 507 (48%) | 494 (50%) |
| weekends | busier | 364 (38%) | 346 (33%) | 364 (38%) | 364 (38%) |
| weekends | like weekdays, drawn so | 77 (7%) | 81 (9%) | 81 (8%) | 73 (8%) |
| weekends | like weekdays, switched off | 203 (21%) | 209 (23%) | 185 (19%) | 212 (19%) |
| weekends | quieter | 356 (34%) | 364 (34%) | 370 (35%) | 351 (35%) |
| year | additive | 342 (34%) | 359 (33%) | 307 (33%) | 319 (32%) |
| year | multiplicative | 297 (30%) | 328 (35%) | 353 (33%) | 340 (34%) |
| year | none | 361 (37%) | 313 (32%) | 340 (34%) | 341 (34%) |

## What to know

- **266 to 290 of 1,000 stores have weekends like weekdays, about the 27% that Ishnoor chose.** Most of them because the traffic rules switch the weekend off, the rest because the world draws a factor of exactly 1. It shows in the visits too: in these stores a weekend day has 0.98 to 1.01 times the visits of a weekday in the middle store, against about 2 in the busier ones and 0.7 in the quieter ones. Without `flat_weekends_27` it was 471 to 489. Only the three rows on weekends changed with that setting.
- **Shoppers never react to a markdown in about half of the stores,** and in another 117 to 155 the store's own rule says no reaction. So 596 to 663 of 1,000 stores teach a model that a markdown sells nothing more. Each of the three thresholds is in only 33 to 55 stores.
- **Suppliers are the rarest thing of all.** The same four suppliers serve a whole run, and seven stores in ten buy from all four. Each has one lead time, one billing habit and one risk of bad spells, however many stores there are, so four seeds hold 16 of them. Carton terms and pack sizes do vary by store. Hold out whole seeds, and make more seeds rather than more stores if a model has to learn from suppliers.
- **Nothing else is rare.** Every other form is in at least 92 stores of each run.

**What this does not count:** carton orders (no table marks them), and settings drawn from a range, such as the height of a wave.

```bash
uv run python -m jambo_ml.simulate.realism.forms --runs <run> <run>
```
