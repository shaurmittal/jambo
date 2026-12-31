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
| What an owner hears | `shaurya/port-heard-pace` | Joined, one way to count it | `owner_hears` in `hears.py`. `hearing.py` stays behind |
| Supplier offers | `cloud/messy-records` | **Joined, not connected.** Rules with tests that no run calls | - |
| Messy till records | `cloud/messy-records` | Joined. Runs after the export, by its own command | - |
| Independent audit | `cloud/rebuild-check`, `shaurya/port-register` | Joined: the checker's draft, the second audit, the register | **`docs/realism-rebuild/register/`** |
| Owner adoption | `advice_adoption` on `shaurya/realism-rebuild`, `adviser` here | One stays. See below | **`adviser`** |
| Employee behaviour | `shaurya/port-staff` | **Not joined yet.** Its lane is still measuring it | Open: `busy_floor` or `floor_staff`, `owner_evenings` or `owner_time` |

## Why `adviser` and not `advice_adoption`

Both say how much of a piece of advice an owner takes. `adviser` puts a short list before the owner, who approves, changes, puts
off or skips each line, and it writes down what they did (`advice_given`). That is what the product does. `advice_adoption` softens
a rule that orders for the whole shop every evening, and no record says what was advised.

What is worth taking from it, and is **not done yet**:
- **An answer has to stand.** Here a skipped suggestion comes back after 5 days (`WAITS_DAYS`) with new dice, so an owner who follows
  half of the advice has followed nearly all of it within five weeks. The same fault was found and mended over there.
- **The owner's trust** goes up after a sale that would have come anyway. The rebuild lane is on it (`port-adviser-2`).

**Until both are in, no result about advisers is a finding**, those of 31 December over 36 shops included.

## Results from before this page

None made with `tag_price`, `goods` or an adviser on is a finding any more. The scorecard left card fees out, a sale took no sales
from the other shoes, shoppers knew the coming winter, and 40 of 100 seasonal items had their season at the wrong time of the year.
They have to be run again on this version.
