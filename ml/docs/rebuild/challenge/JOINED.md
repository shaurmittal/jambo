# The plans again on the joined version

1 January 2027, commit `e273d4f` of `ishnoor/realism-rebuild`, all 16 joined settings on, no adviser. Seeds 1409, 1511 and 1613, which nobody used before, 12 shops each, 365 days.
Later commits (`d9771cc` and after) are not in here. Everything below is **found** in the simulator and says nothing about a real shop. A plan that loses here is not thereby right.

"Earned" comes from the version's own scorecard, in points of the shop's sales: with what is left at cost, and at what it fetches within 26 weeks. The second counts.

| Plan | Shops of 36 that earn more, at cost / 26 weeks | Earned, at cost / 26 weeks | Pairs | Closed (6 with the own owner) |
| --- | ---: | ---: | ---: | ---: |
| **Nobody paid all year** | 27 / 26 | +12.4 / +12.2 | -2% | 1 |
| **Half the hours** | 27 / 27 | +6.2 / +6.2 | -2% | 2 |
| **No markdowns** | 34 / 34 | +4.2 / +2.7 | -6% | 4 |
| Pretend sale: tags +25%, always 20% off | 34 / 32 | +2.4 / +1.5 | -2% | 4 |
| 30% off late in the season, nothing else | 22 / 21 | +0.9 / +0.3 | -1% | 3 |
| Sale in turn: tags +7%, a third of the styles at 20% off for 30 days each | 6 / 6 | -1.5 / -1.8 | -1% | 4 |
| Always 20% off | 1 / 1 | -6.3 / -5.8 | +19% | 7 |
| Every price times 3 | 4 / 4 | -27.2 / -26.8 | -91% | 17 |
| The usual hours, never cut | 2 / 2, and 18 the same | 0.0 / 0.0 | 0% | 6 |

## Still broken

1. **Staff.** 27 of the 36 shops pay wages. 25 of those 27 earn more with everybody sent home. Only 4 of the 27 then sell at least 30% fewer pairs, and 2 of these 4 still earn more.
   The checks lane has since decided that `floor_staff` goes out and the wiring lane's rule stays, and says itself that this rule does not pass the question either.
2. **Never marking down** beats the own owner in 34 of 36 shops. A clearance late in the season loses to it in 33 of 36, by 3.1 points at 26 weeks. The seasons are right in this version, so that excuse is gone.
   No sensible plan for markdowns that I tried beats having none. That does not show that none exists.
3. **The answer key** still leaves out who walked out or was not shown the pair: 18,644 shoppers, 10.5 of 100 (1.6 to 23.1 by shop; seed 1723, 12 shops).

## Did not come back

- **The pretend sale.** It looks like a winner in the table, but only because higher tags make the owner's own markdowns smaller. Without any markdowns, it earns more than the same shops without the sale
  in 15 of 36 and the middle change is 0.0. On `cabec2e` the same comparison gives 35 of 36 and +7.0 (dead stock at 30%), so there it was a fault of its own.
- **The sale in turn**, my attempt to get round "people get used to a sale": loses in 30 of 36.
- **Absurd prices.** Times 3 loses in 32 of 36. Times 10 and 30 sell nothing (3 shops, 60 days). Times 100 stops the run with an error in `shopper_types.py:tries_on`, because nobody wants anything any more. Small.
- **The coming winter.** Not tried again by me. The world lane says that it is mended.

## Leaks

Seed 1723, 12 shops, 365 days: eight of ten attacks hold, two say "leaks".

- **Row numbers: a false alarm, and the check needs a mend.** The new table `request_notes` counts its own lines from 1. The attack mixes these numbers with the store's other records and finds 1.6 million "holes".
  With that table kept apart, as `stores` is, it finds 0. The notes' numbers count only lines that the owner can read, so I see nothing hidden in them. As it stands, **this check can no longer warn about a real hole** in a run with a notebook.
- **Trying seeds: true, and expected.** The seed 1723 was guessed from the catalog. Any seed below 100,000 can be. Sets for a final test need large secret seeds. On `cabec2e` the same attack did not find 1301,
  so a "holds" from it is worth little.

The three attacks that need a fit were not run, because my task is not to train anything.

## Commands

From `ml/` of a checkout of `e273d4f`, with `CHECK` the full path of `challenge/scripts` on `cloud/rebuild-check`:

```bash
bash "$CHECK/run_joined.sh"
```

```bash
SEEDS="1409 1511 1613" JOINED=1 uv run python "$CHECK/table.py"
```

The run for the leaks is the command at the end of `REPORT.md` with `--seed 1723 --run-id leak1723` and these added:
`--owner-time --owner-hears --sound-shops --sound-returns --reasoned-sales --stock-is-bought --trades-calendar --departments --size-runs --carry-over --next-versions`
