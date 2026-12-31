# 60 register lines and 20 evidence records, checked

31 December 2026, on `cabec2e`. The 60 lines are `random.Random("rebuild-check-register").sample(...)` of all 890.

## The register: 60 lines

I read the named code for each line. That is what "true" means here. I ran nothing for them.

| Result | Lines | How many |
| --- | --- | ---: |
| True in the code | all others | 48 |
| **Wrong** | A1:case-27 | 1 |
| **Not true any more, or only for some shops** | A3:D-25, A3:D-13, A2:R-124 | 3 |
| Nothing in code to check, and the line says so | A2:interview-I, A3:unknown-05 | 2 |
| A number from somebody else's run, which nobody repeated, and I did not either | A1:case-15, A1:case-20, A3:exp-stock_triple, A3:case-store-30, A3:case-store-17, A3:d04-06 | 6 |

- **A1:case-27** says "the shop has no weather, street, neighbour or local event" and is marked `absent`. Weather is in
  `world/scenarios.py:conditions`, a lasting loss of the street in `world/lasting_loss.py`, and both are on in every run
  with all settings. Neighbours are really missing. The line itself says that the code was not opened.
- **A3:D-25** says that the return rate is one number a shop, from none to 40%. With `shopper_types`, in about 85 of 100
  shops, a group brings back 30 to 80% (`BRINGS_BACK`). A1:CUST-014 in the same register says so. The two contradict each other.
- **A3:D-13** says that half of the shops have shoppers who ignore discounts. That holds for the usual shopper.
  With `shopper_types` most of those shops have bargain hunters as well, whom a discount always moves.
- **A2:R-124** explains that "shortages hit every shop alike". `none_left` draws by brand **and** by the shop's own
  variant, so two shops with the same brand run out at different times. That a small shop is not served last is true.

**All 890 lines, by script** (`scripts/register_paths.py`): every file and every name that a line points to exists. 38 lines
point to no code.

**21 lines are marked "not checked" and at the same time "verified existing".** Both cannot be. Until somebody
opens the code they are not verified. In all, 98 lines are "not checked".

## The evidence: 20 records

10 are those that numbers in the code rest on. 10 were drawn (`Random("rebuild-check-evidence")`). **This machine may not open the
sites.** So I went by what a web search shows of the same page, which is weaker than reading it.
Of all 150 records 61 say themselves that nobody opened the source.

| Record | What it is for | Seen in a search | Result |
| --- | --- | --- | --- |
| EC-001 | size missing: 51.7 / 20.2 / 28.1% | all three numbers, 217 shops, 503 shoes | agrees |
| EC-010 | crowds convert less | "diminishing returns to scale with respect to traffic", one clothes chain | agrees |
| ES-006 | 16% not found | 16% at one chain. The 22% after training was not shown | agrees, one part not seen |
| ES-033 | absence 3.4 / 2.4 / 1.0 / 1.7 | all four. 3.6 in the table of 2024 | agrees |
| ES-036 | owners work 54 hours | 54. It is 59 where staff are missing | agrees |
| EM-025 | Square pays the next business day | yes, none sent on Saturday, 1.95% | agrees |
| EM-038 | a dashboard: +3.6% revenue | 3.6%. The working paper that the link names says 2.5 to 3.6% | agrees, give the range |
| EV-002 | early discount 2 / 4 / 6 / 8% | all four steps. Longer terms go by credit history | agrees |
| EV-013 | Net 60 | yes. Another page of the brand says it does not sell wholesale now | agrees |
| ES-030 | keeping stock costs 12 to 35% | 12 to 34% for the book of 1993, by way of another paper | partly: the link is a paper of 1980, which cannot hold a book of 1993 |
| ES-005 | records wrong by 5 units on average | the study and its 65%. Not the 5 units, nor the 15% | partly |
| EV-009 | money kept for the season: 20-30 / 15 / near 5% | 20-30 and 15. **For designer shops the article seems to give no number** | partly: where does "near 5%" come from? |
| EM-024 | sales tax is held in trust | the permit can be taken away, payment plans exist. "In trust" was not on that page | partly |
| EM-001, EM-002, EM-004 | margin, wages and profit of small Canadian shops | the table was not shown | **not checked** |
| EV-023 | shoe trade: -14 to +10% on the year before | only months of 2025 | **not checked** |
| EM-012 | what owners do when short of money | the report, not the numbers | **not checked** |
| EV-007 | a brand stops deliveries after low advertised prices | the document, not the steps | **not checked** |
| EC-017 | elasticity -1 to -2 | not the numbers. The study has some clothes above 1 and some below | **not checked** |

9 agree, 4 partly, 7 not checked. **The most important number of the price rule, an elasticity of 2.2, rests on EM-001 and
EM-004, which I could not see, and on an inference.** `goods.py` says so honestly.

Seen through a search on 31 December 2026:
[EC-001](https://econpapers.repec.org/RePEc:inm:ormsom:v:25:y:2023:i:2:p:468-488),
[EC-010](https://pubsonline.informs.org/doi/fpi/10.1287/msom.1110.0356),
[ES-005](https://ideas.repec.org/a/inm/ormnsc/v54y2008i4p627-641.html),
[ES-006](https://www.chicagobooth.edu/review/first-measure-then-manage),
[ES-030](https://international.vlex.com/vid/inventory-holding-costs-measurement-849594352),
[ES-033](https://www.bls.gov/cps/cpsaat47.htm),
[ES-036](https://www.cfib-fcei.ca/hubfs/research/reports/2023/2023-04-8-day-workweek-EN.pdf),
[EM-024](https://revenue.iowa.gov/taxes/make-payment/collections),
[EM-025](https://squareup.com/help/us/en/article/3807-square-transfers),
[EM-038](https://www.nber.org/papers/w31089),
[EV-002](https://docs.google.com/document/d/1nMmUxALjurkfMqw6qLXtHD4bliaLb9GC/export?format=pdf),
[EV-009](https://mr-mag.com/what-percentage-of-my-otb-should-i-leave-open-for-in-season-purchases),
[EV-013](https://www.allbirds.com/pages/allbirds-terms-of-use-wholesale).
