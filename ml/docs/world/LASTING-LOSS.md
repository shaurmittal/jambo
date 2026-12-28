# A loss of customers that stays

With `lasting_loss` some stores lose a part of their visitors from one day on, for months or for good. Off by
default. The code is `world/lasting_loss.py`. Both founders asked for it on 28 December 2026.

**Every number is our assumption.** None was measured in a store, and none comes from a dataset.

## Why

A store had bad days (`shock_chance`), weather in blocks of three days, and drifts over 250 to 500 days that
turn round. Its street never changed. Real shops lose a big neighbour, stand behind roadworks for half a year,
or see a brand sell its shoes direct. An owner who goes on ordering as before then fills up with stock.

## What is drawn

| What | Range | Drawn | Why this range |
| --- | --- | --- | --- |
| Stores it happens to | 30%, one loss at most | | About one store in seven within the first year of a run. Enough to learn from, and most streets stay as they are |
| When it begins | 60 to 730 days after the run does | Evenly | Never in the first weeks: a store that was hit earlier is just a quieter store |
| People who stay away | 15% to 60% | Evenly | Less than that is lost in the noise. More than that is a shop that shuts |
| How it sets in | Half at once, the others over 14 to 120 days | Evenly | A road is closed overnight. A brand takes customers one by one |
| How long | Half for good, the others 60 to 365 days | Evenly | They come back as slowly as they left |

**One setting for all causes.** In a store's records they look the same: fewer people come. Brands that sell
direct would also take their own shoes first. That is not in it.

## What changes

The expected visitors of each hour are multiplied by the share that still comes. Everything else follows: what
they want, the weather and the owner are as before. The owner is not told, and neither are the records.

## What is hidden

The hidden table `lasting_losses` has a row on the day it begins. The manifest has the draw under `resolved`,
also when it begins after the run. **A model must never see either.** It is meant to notice from the sales.
