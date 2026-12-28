# Can a receipt reveal that a shopper settled for a different item?

A warning means a predictor did better on other stores with the real fields than when we mixed those fields up inside each store. The margin stays at 0.01 AUC. It is possible for the shuffled fields to make prediction worse than leaving them out. That is why we also show the difference from leaving them out.

## How to repeat

From ml, with an observed export and the matching synthetic run in separate folders, run

```bash
python -m jambo_ml.simulate.audit.second_choice_probe --export "$EXPORT" --run "$RUN" --repeats 5
```

The probe builds the original till features one store at a time, then checks the sale IDs and fulfilled variants against the answer key. It rejects missing or duplicate matches. Each line of JSON is a sample of up to 60,000 sales. Sample seeds start at zero. The corresponding shuffle seeds start at one. Whole stores stay together in four folds. The same rows and folds are used in both halves of every comparison. Different samples can overlap. These are repeated checks of the same stores, not independent replications.

The clock group includes seconds, milliseconds and microseconds. Late entry and eventual return are separate flags. Each group is tried by itself on top of the same regular inputs. The effects do not add up. The same-day check also preserves each store's set of transaction numbers for each day. It cannot rule out information that the whole day shares. The regular inputs include later events, so this is a retrospective test, not a forecast made at checkout.

## Seed 7, wider shops

Generator `b54205b` (same Python source as `660c83b`), `audit.dice.WITH_SHOPS` with `range_drops=False`, `style_markdowns=False` and the stated value of `record_habits`. Use 32 stores, 480 days starting 2026-01-05. The diagnostic uses Polars 2.2.0 and LightGBM 4.7.0. Sampling depends on row order and library versions.

For the run with individual recordkeeping, one worker stopped after 31 stores. The missing store, store-9, was generated separately with the same settings and run ID. The visible input used only the normal export columns in store order. The hidden outcomes were kept separate. The run covered all 32 stores on all 480 days, 19,698,199 stock snapshots and 790,528 matched sales (computed once). This recovery checks the diagnostic, not the complete export pipeline.

### Results (computed once except the original pair)

With recordkeeping off, the first draw reproduces the checks lane's 0.6906 versus 0.6710 AUC. The mean difference over five draws is much smaller. With recordkeeping on, the combined warning repeats. Each comparison below is real minus control, in AUC units.

| Input and control | Off, mean | On, mean | Off, draws above 0.01 | On, draws above 0.01 |
|---|---:|---:|---:|---:|
| All fields vs store shuffle | +0.00423 | +0.01799 | 2/5 | 5/5 |
| All fields vs same-store same-day shuffle | −0.00373 | +0.00472 | 0/5 | 1/5 |
| Sequence vs store shuffle | +0.00590 | +0.01093 | 2/5 | 4/5 |
| Sequence vs same-store same-day shuffle | −0.00233 | −0.00508 | 0/5 | 0/5 |
| Clock vs store shuffle | −0.00597 | +0.00284 | 1/5 | 0/5 |
| Late entry vs store shuffle | −0.00026 | −0.00286 | 0/5 | 0/5 |
| Return vs store shuffle | +0.00527 | −0.00820 | 1/5 | 0/5 |
| All fields vs regular inputs alone | +0.00592 | +0.00886 | 3/5 | 2/5 |
| Sequence vs regular inputs alone | +0.00624 | +0.00219 | 2/5 | 0/5 |

The same-day shuffle moved about 84% of sampled sequence numbers in both settings (computed once). Exact order within a day gave no consistent advantage. Transaction numbers also track the passage of days and how many entries a shop records. The store-wide shuffle loses that information. It can make the comparison artificially easy. The joint control moves all six fields together, preserving their association with each other and their store and day. With individual recordkeeping on, the five differences were +0.00468, +0.01015, −0.00620, +0.00657 and +0.00839 (computed once). The average advantage is smaller here, but these controls cannot distinguish daily activity from information shared by all sales that day. Keep the warning open pending other seeds. Neither run includes range drops or style markdowns.

## All four seeds, everything on

28 Dec 2026, 16:20 IST, by the checks lane's cloud session on `ishnoor/audit-cloud`. Generator `b54205b`, every setting of `WITH_SHOPS` on, 32 stores, 480 days. Five draws of 60,000 sales for each seed, same command, computed once. Real minus control, in AUC units.

| Input and control | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
|---|---:|---:|---:|---:|
| All fields vs store shuffle | +0.0017 | **+0.0188** | −0.0101 | −0.0001 |
| Draws above 0.01 | 0/5 | 3/5 | 0/5 | 0/5 |
| All fields vs same-store same-day shuffle | −0.0051 | +0.0025 | −0.0021 | +0.0001 |
| Draws above 0.01 | 0/5 | 2/5 | 0/5 | 0/5 |
| Sequence vs same-store same-day shuffle | −0.0028 | +0.0057 | −0.0011 | +0.0014 |
| All fields vs regular inputs alone | +0.0073 | +0.0129 | −0.0113 | +0.0043 |

- **Seed 7 is the only one that warns, and most of it goes when the fields move within one day.** So what is left there is mostly what a whole day shares, such as how busy it was, and not something about one sale.
- **On the other three the average is under the margin** with both controls.
- **Single draws swing by 0.02 to 0.04.** The gate looks at one draw. In `audit.check` seeds 42 and 11 were just over (0.011 and 0.012) and seed 7 was not (−0.002). Here it is the other way round. One draw is too few to decide on this question.
- **We leave the warning open.** On seed 7 two of five draws are still over 0.01 with the stricter control.
