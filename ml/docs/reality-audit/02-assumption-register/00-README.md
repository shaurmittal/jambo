# 02. Complete assumption register

Everything the simulated world takes for granted, one entry per assumption, read from the source code.

**What was audited:** branch `shaurya/simulation` at commit `b289c9c` (30 Dec 2026), with the settings list called `EVERYTHING` (`ml/src/jambo_ml/simulate/audit/dice.py`, line 84). That is the configuration behind "the sixth column": 128 shops (seeds 42, 7, 11 and 23, 32 shops each, 480 days from Monday 5 January 2026) that the founders were asked to judge.

Nothing in the simulator was changed for this audit.

## How to read an entry

Every entry has the same fourteen lines.

| Line | What it tells you |
| --- | --- |
| **Assumes** | The assumption in one or two plain sentences. |
| **How it works** | What the code does, step by step. |
| **Numbers** | The actual values, ranges, chances and formulas. |
| **Variation** | How much shops, owners, products or days differ, and what causes the difference. |
| **Over time** | Whether it changes during a run. |
| **Basis** | Where the number came from (see the scale below). |
| **Where** | The file and function. Paths are under `ml/src/jambo_ml/simulate/`. |
| **Example** | What it would look like in a shop. |
| **May be unrealistic** | What an experienced retailer might dispute. |
| **Cannot represent** | What this part of the world has no way to show. |
| **If wrong, affects** | Which of Jambo's decisions or model tests would be misled. |
| **Validate** | High, Medium or Low: how much it matters to check with real retailers. |
| **Ask** | One question the founders can put to a retailer. |
| **Status** | Whether it is at work in the audited configuration (see below). |

## The "Basis" scale

| Label | Meaning |
| --- | --- |
| **Founder: owner's words** | A founder passed on a number and named it as a shop owner's own words. So far this is one shop ("Shop A", a larger US shoe shop with two showrooms, 28 Dec 2026). |
| **Founder: estimate** | A founder gave the number without saying an owner said it. |
| **Engineering judgement** | The builders chose it and wrote down a reason. |
| **Placeholder** | The code itself calls it interim, illustrative or uncalibrated. |
| **Structural** | Not a number: a consequence of how the program is built. |
| **Unknown** | No source is recorded anywhere that was read. |

One fact applies to nearly every number in this register, so it is said once here: **the code's own comments say that almost every range "is OUR ASSUMPTION" and "comes from no real store".** The founders' answers were used to check that a range is wide enough to contain the answer, and by the builders' own rule a range is never fitted to an answer (`ml/docs/realism/OWNER-ANSWERS.md`, first paragraph). No number in the simulator was measured from sales data.

## The "Status" scale

| Label | Meaning |
| --- | --- |
| **Active** | Built, and switched on in the audited configuration. |
| **Active in some shops** | Switched on, but each shop draws whether it has it. The entry says how many of the 128 do. |
| **Built, off** | Built and tested, but switched off in the audited configuration. |
| **Partial** | Some of the real-world behaviour is there and a named part is missing. |
| **Absent** | Nothing in the code represents it. Verified by searching the code, not by reading a paper. |

## ID scheme

| Prefix | Area | Part |
| --- | --- | --- |
| RUN | How a run works: time, the order of events, stock, what a shop "is" in the program | 01 |
| SHOP | The shop's identity, size and location | 01 |
| TRAF | Footfall: how many people come, and when | 01 |
| ENV | Weather, holidays, seasons of the trade, shocks, the street | 01 |
| CUST | Customers: who walks in, what they ask for, substitutes, waiting, coming back, returns | 02 |
| DEM | What is wanted: appeal, life stories of styles, trends, seasons, the size of the range | 03 |
| CAT | What a shop stocks: styles, colours, sizes, opening stock, collections | 04 |
| PRC | Costs, tag prices, suppliers per style, brand price rises | 04 |
| OWN | The owner: what they know, reordering, new styles and seasons, markdowns and offers, the range | 05 |
| SUP | Suppliers: who they are, lead times, packs and minimums, late and short boxes, what they have in stock, bills, credit and trust | 06 |
| FIN | Money: the bank, rent, wages and other costs, paying bills, closing, the owner's pay, and what an owner in trouble does | 07 |
| REC | Record keeping: how the stock record goes wrong (loss, typing, late entry, wrong rings, wrong boxes, a wrong first day) and how it is put right (counts) | 08 |
| OBS | The data: which tables a shop's systems are assumed to hold, what is hidden, what a model is given, the answer key | 08 |
| OFF | Rules that are built but switched off, dials left unset, and rules the code marks as interim | 09 |

The register has 262 entries. To look a topic up, start with the map in part 09. `AGENT-1-PROGRESS.md` in the folder above says which source files have been read.

## Files in this folder

| Part | File | Entries |
| --- | --- | --- |
| 01 | `01-the-run-the-shop-footfall-and-the-outside-world.md` | RUN-001 to 020, SHOP-001 to 013, TRAF-001 to 006, ENV-001 to 017 |
| 02 | `02-customers.md` | CUST-001 to 030 |
| 03 | `03-what-is-wanted.md` | DEM-001 to 021 |
| 04 | `04-the-range-and-its-prices.md` | CAT-001 to 010, PRC-001 to 007 |
| 05 | `05-the-owner.md` | OWN-001 to 035 |
| 06 | `06-suppliers.md` | SUP-001 to 031 |
| 07 | `07-money.md` | FIN-001 to 033 |
| 08 | `08-records-and-data.md` | REC-001 to 017, OBS-001 to 016 |
| 09 | `09-switched-off-interim-and-the-map.md` | OFF-001 to 006, then **the map**: every item in the brief's areas A to P, its status and its entries |

## Checks that can be run again

`../checks/` holds the small read-only scripts behind the figures. None of them changes the simulator or writes into the repository.

| Script | What it does |
| --- | --- |
| `dump_resolved.py`, then `sum1.py`, `sum2.py`, `sum3.py` | Builds the 128 shops in memory (no run) and saves what each drew; the three others tabulate it |
| `dump_owner.py`, then `sum4.py`, `sum5.py` | Saves each owner's, supplier's and money settings; `sum4.py` tabulates the owners, `sum5.py` the suppliers |
| `check_range_pull.py` | The check quoted in DEM-013 |
| `run_few.py` | Runs a few of the 128 shops through all 480 days, one at a time (about 20 seconds to 2 minutes a shop), and saves every table |
| `sum6.py`, `sum7.py`, `sum8.py` | From those runs: what happened to orders and boxes, how late bills were paid, and how much of "early" and "late" is only the weekend rule |
| `sum9.py` | Tabulates the money settings of the 128 shops (rent, wages, loans, owner's pay, rescue habits) |
| `sum10.py` | From the nine runs: what came in and went out, the bank balance, what the owner took, rescue steps |
| `count_cartons.py` | Runs a few shops with a counter on carton orders (SUP-007). The counter lives in the script's own process |
| `dump_opening_record.py`, then `sum11.py` | Builds the 128 shops and saves how each stock record starts against the shelf; `sum11.py` tabulates that and every record-keeping setting |
| `sum12.py` | From the nine runs: losses, typing mistakes, late sales, wrong rings, wrong boxes, counts, and how often the record differs from the shelf |
| `sum13.py` | From the nine runs: how many records were wrong at a full count, and the simulator's own "does the stock add up" check (`reconcile`) on each run |
| `profile.py`, `scan.py`, `day.py`, `period.py`, `style.py`, `supplier.py`, `season.py` | From saved runs: a shop's profile, its notable days, one day in full, a table by day, week or month, one style's life, one supplier, one change of collection. They made deliverable 13 (the case studies) |

## Numbers quoted "in the 128 shops" and "in nine shops run"

Where an entry says what the 128 audited shops actually drew, the figure was computed for this audit by building each shop in memory with the simulator's own function (`world_store`) and reading what it drew. No shop was run for those figures and nothing was written into the repository.

From part 06 on, some entries also say what happened "in nine shops run". Those nine (42/0, 42/1, 42/6, 7/1, 7/12, 11/3, 11/20, 23/5, 23/17) were taken through all 480 days for this audit with `checks/run_few.py`, unchanged. Nine shops show that something happens and roughly how often. They are not a measurement of all 128.
