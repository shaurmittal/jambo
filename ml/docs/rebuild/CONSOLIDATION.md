# One simulator again: what was joined on 31 December 2026, and what became of each double

Ishnoor asked for this before any further round of new rules: two lanes had begun to build the same things. This page says
where each piece went. **"Connected" means that a setting switches it on in a run and that tests hold it to that. It does
not mean that the rule is right.** Everything is off by default, and both reference fingerprints are where they were.

| Subject | Came from | Now | Of two, which one stays |
| --- | --- | --- | --- |
| Financial scoring | `shaurya/port-scorecard-2` | Joined. `audit/paired.py` takes every result from it | **`simulate/scorecard.py`.** The sums `paired.py` had of its own are gone |
| Price behaviour | `shaurya/port-price-2`, `shaurya/world` | Connected (`tag_price`): one price rule, a shoe takes sales from others, people get used to a sale | One rule in `goods.py`. `price_sense.py` was never on this branch and does not come |
| Product ageing | `shaurya/port-ageing` | Connected (`carry_over`, `next_versions`) | Both causes stay. An item has the larger of the two losses and never both |
| Seasons, departments, climate | `shaurya/world` | Connected (`trades_calendar`, `departments`) | - |
| Product sizing | `shaurya/world` | Connected (`size_runs`) | - |
| The adviser | `shaurya/port-adviser-2` | Joined | One file, `world/adviser.py`, with `looks_back.py` for the trust |
| What an owner hears | `shaurya/port-heard-pace` | Joined, one way to count it | `owner_hears` in `hears.py`. `hearing.py` stays behind |
| Supplier offers | `cloud/messy-records` | **Joined, not connected.** Rules with tests that no run calls | - |
| Messy till records | `cloud/messy-records` | Joined. Runs after the export, by its own command | - |
| Independent audit | `cloud/rebuild-check`, `shaurya/port-register` | Joined: the checker's draft, the second audit, the register | **`docs/realism-rebuild/register/`** |
| Owner adoption | `advice_adoption` on `shaurya/realism-rebuild`, `adviser` here | One stays. See below | **`adviser`** |
| Employee behaviour | `shaurya/port-staff` (`62bbe2c`) | Connected on 1 January: `staff_roster`, `busy_floor`, `able_staff`, `stretched_mistakes`, `boxes_wait`, `owner_evenings` | **Those six. `floor_staff` and `owner_time` are gone, with their files.** With them a family shop with nobody to send home still lost a third of its sales when hours were cut, and nobody could see who had worked |

## Why `adviser` and not `advice_adoption`

Both say how much of a piece of advice an owner takes. `adviser` puts a short list before the owner, who approves, changes, puts
off or skips each line, and it writes down what they did (`advice_given`). That is what the product does. `advice_adoption` softens
a rule that orders for the whole shop every evening, and no record says what was advised.

The rebuild lane agreed on 31 December: `advice_adoption` stays on its own branch. Its `port-adviser-2` is joined here: the `sales`
adviser reads the till and nothing that the owner heard, the diagnosis no longer gives the owner perfect ears, and trust goes by
what the advice added.

**An owner's answer to a size now stands for 28 days** (joined later the same evening), and so does a cut they made. Before, a skipped
suggestion came back after 5 days with new dice. The rebuild lane counted 38 to 56 of 100 taken in the end against 19 to 31 at the first
ask in three shops; now it is 33 to 35 against 17 to 22. The 28 days are our choice and no measurement.

**No result about advisers from before this is a finding**, those of 31 December over 36 shops included. They have to be run again.

## Results from before this page

None made with `tag_price`, `goods` or an adviser on is a finding any more. The scorecard left card fees out, a sale took no sales
from the other shoes, shoppers knew the coming winter, and 40 of 100 seasonal items had their season at the wrong time of the year.
They have to be run again on this version.

## Joined, but it does nothing in a run yet

- **Booking early, swaps and returns to a brand.** Closeouts are connected since 1 January (`closeouts`), the rest of
  `docs/world/SUPPLIER-OFFERS.md` is not.
- **What the clerk typed as a department** (`filed_under`). The true department works in a run. The store's own catalog has no such
  field, so a model cannot see one either.

## Known faults of the joined version, each with somebody on it

| Fault | Who |
| --- | --- |
| Half the staff hours: mended on 1 January. Of 19 shops with paid staff 4 gain over a point by it and 8 lose ([15-beside-the-founders-answers.md](../realism-rebuild/15-beside-the-founders-answers.md)) | Done |
| **Never marking down still gains** over a point in 21 of 48 shops and loses in 7. Why: [WHY-MARKDOWNS-LOSE.md](../world/WHY-MARKDOWNS-LOSE.md) | Open, for a shop owner |
| **A buyer who knows no seasons beats the simulated owner** in 29 of 48 shops and loses in 14 (+2.7 points). The largest fault left | Mac |
| Six of 24 shops missed over half of the first choices: two with `quiet_hours` | Done |
| **The adviser by rules is worth nothing** since owners order in quiet hours (0.0 points in 48 shops, it was 0.3 to 0.5) | Mac |
| A shop can be open with $309 in the bank and owe $35,736: no supplier ever ends it | World lane |
| How strongly shoppers mind a price does not look at the shop's own margin, so a plainly lower price pays in two shops of three | Rebuild lane |
| The money in the bank on the first day does not look at when the year's buying falls: one shop of 32 fell over it | World lane |

## Added on 1 January 2027, after the joining

Ishnoor lifted the stop on new rules for what surrounds a shop: `economy`, `neighbours`, `opening_hours`, `known_dates`, `mishaps`
([THE-STREET.md](../world/THE-STREET.md)), `settled_stock` (a shop that has been there for years does not open its first day with five weeks of stock), and the two
staff rules above. Then `overheads` (energy, insurance and the like as a bill, out of the wages), a loan that a bank would have given (`sound_shops`) and `closeouts`, and last `price_elsewhere` (World lane) and `sale_draws`. **`REBUILT` in `simulate/audit/dice.py` is the whole rebuilt world in one name**, and `--rebuilt` switches it on in `audit.paired` and `audit.dice`.

## How it was checked

The numbers are in the entry of 31 December in [PROGRESS.md](PROGRESS.md). Twelve mistakes were planted in the lines that connect the
rules. The first tests missed four, and now all twelve are caught.
