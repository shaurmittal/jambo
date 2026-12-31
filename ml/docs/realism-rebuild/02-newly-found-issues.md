# Issues the three audits did not name

The brief asks for what the audits missed. This list has what this lane found while reading outside evidence, while building, and while measuring the audited world. An issue is here only when no entry of the three audits says it. Where an audit touches the subject without the point, the register issue is named.

Ids in brackets are claims in `evidence/`. "Class" is the class of the evidence, by `evidence/README.md`. Nothing here is built unless the last column says so.

## Found while building and measuring

| # | What is wrong | How it was found | What it distorts | State |
| --- | --- | --- | --- | --- |
| N-01 | **A bank balance below zero costs a shop nothing.** No interest, no limit, no bounced bill. A shop that starts 28,600 in the red trades on for 90 days | `stock_is_bought` with three times the stock, shop 4, seed 42 | Any policy that spends money the shop does not have is under-charged. It is a second door to "stock is free" | Not built. The scorecard counts the evenings (`days_below_zero`) |
| N-02 | **Gross margin is high for the trade.** The middle shop keeps 56.7% of its takings after the cost of goods, and three of 12 keep 63 to 66%. Measured: 47.5 to 51% for US and Canadian shoe and clothing retail [R4-008, R4-009] | Audited settings, seed 42, 12 shops | Every policy looks more profitable than it would be. A lost sale costs more here than in life, which favours deep stock | Not built. Related: RB-089 (price bands and markup) |
| N-03 | **The owner's own plan under a simple buying rule looks back 28 days,** whatever that owner's habit is | Reading `assembly_back_office.py` for `advice_adoption` | With advice, the "own number" an owner pulls towards is not quite that owner's | Not built. Said in `docs/world/ADOPTION.md` |
| N-04 | **Whether a day is busy can only be read off the day's requests.** No part of the runtime knows how many people were on the floor | Building `owner_hears` | Anything that should get worse on a stretched floor leans on a stand-in | The staff package replaces it |
| N-05 | **Nobody asks for what the shop does not carry.** Every wish is for an item of the shop's own catalog. A real want book is mostly brands, widths and colours the shop never had | Building `owner_hears` | A request log here can only say "more of what you have". It cannot say "carry this", which is the buying decision that matters most (RB-084 says the owner never picks styles, and not this) | Not built |
| N-06 | **A simple buying rule beats the simulated owner without trying.** Six weeks of stock is better in 7 shops of 12 at cost, and sells 9.9% more units | Audited settings, seed 42 | RB-075 says nobody checked the owner's skill. This is the check, and the owner fails it. Any assistant will look good beside this owner | Open. The comparison is in the checkpoint |
| N-54 | **A shopper who walks out is in no count of missed sales** on `ishnoor/realism-rebuild`. `floor_staff` and `stock_costs` take the request out of the day before it is served and write it to a hidden table of its own, which the answer key (`measure.py`) and the paired tool's "missed" never read | Reading `core/store_run.py` and `audit/paired.py` at `2a2fd4e` | A policy that loses shoppers to a thin floor or a full stock room looks as if it missed fewer | Reported on issue #1. Not built |
| N-55 | **The answer key took every missed first choice for an empty shelf.** With a pair that is there and not found, that is false | The builder of `tight_space` reading `measure.py` | "Ran out during the day" is over-counted, and a forecaster is told of demand that a recount would have served | Built on `shaurya/rr-space` only: a reason of its own, "there, and not found" |
| N-56 | **A pair nobody finds costs the owner nothing later.** The recount it can trigger always finds the pair | The same | A full stock room has no lasting cost: no record goes wrong because of it | Not built |
| N-57 | **More than half of what is sold at a cut is core stock, which loses nothing by waiting.** 52% in a shoe shop and 70% in a clothes shop (seed 42, shops 4 and 7, 500 days) | The builder of `carry_over`, counting units sold at a cut | Every such cut gives money away, so "never mark down" wins whatever is done to seasonal stock. It is the owner's rule of what to mark down, and not the shoppers, that makes markdowns lose | Open. The rule is being read on the base branch |
| N-58 | **An old range drives nobody away.** A shopper who does not want last year's shoe moves to another shoe in the shop | The same | Ageing costs leftover pairs and almost no sales, so waiting is cheap | Not built. `range_pull` could carry it |
| N-59 | **The scorecard may value last year's shoes too high.** It values what is left by the faster of the last 91 days and the whole run, and an aged shoe sold faster when it was new | Read in `scorecard.py` by the builder of `carry_over`, not tested | Leftover stock is over-valued with ageing on, which favours buying deep | Not checked |
| N-60 | **The tool that separates luck from skill rebuilds demand without the price rule and without stopped shoes** (`audit/luck.py`) | The same, reading the code | Its answers are not to be relied on with those settings on | Not checked. The file is the checks lane's |
| N-61 | **On the two branches a brand's price rise does opposite things.** Here the list price of the day is the usual price, so nobody is lost. On `ishnoor/realism-rebuild` the usual price is the shop's middle markup on the cost, the cost does not move, and so the rise loses shoppers as if the shop had put the tag up by itself | Setting the two price rules side by side | Neither is right: a rise that every shop passes on loses fewer shoppers than a shop's own, and more than none | Open on both |
| N-62 | **Fewer than three requests for a size that was never in stock round to nothing** in the owner's pace on `ishnoor/realism-rebuild`, since the pace is whole units over at least seven days | Writing the fix `hears.as_sales` | The size nobody stocks, which is where a request book is worth most, is the one it cannot speak for | Said in the commit. Not built |

## Found in outside evidence

### Demand and calendar

| # | What real shops have and the simulator lacks | Evidence | Class |
| --- | --- | --- | --- |
| N-10 | **Sales-tax holidays.** In US states that have one, shoe purchases rise 45 to 98% in those days | R6-048, R6-050 | measured-adjacent |
| N-11 | **Easter moves.** When it fell in March, one family shoe chain's March rose 13.0% and its April fell 9.9%. A model that learns "March" learns the wrong thing every few years | R6-043 | measured-adjacent |
| N-12 | **Tax refunds.** When refunds came late in February 2017, sales moved with them | R6-045 | measured-adjacent |
| N-13 | **A sale sign means less the more shoes carry one** | R6-071 | measured-adjacent |
| N-14 | **Children's trips are linked buys.** A new size every 2 to 6 months up to the age of six, and two pairs for school for more than half of parents. A party of four is one sale | R2-065, R2-074, R2-072 | mechanism, measured-adjacent |
| N-15 | **Staff offer something else in only about one conversation in five** | R2-054 | measured-adjacent |

### Suppliers

| # | What real shops have and the simulator lacks | Evidence | Class |
| --- | --- | --- | --- |
| N-20 | **The share bought before the season depends on the brand,** from about half to more than nine tenths. One share for the whole world is wrong | R3-044, R3-045 | measured-adjacent |
| N-21 | **Small orders pay a surcharge** (5 for one pair, rising to 15 for five, nothing from six at one boot group), and freight is free only above 500 to 750 | R3-002, R3-024, R3-058 | practice |
| N-22 | **A late payment costs supply, not only interest.** Shipments stop, open orders are cancelled, the discount is gone | R3-020, R3-027, R3-088 | practice |
| N-23 | **Brands drop shops.** One brand cut about half its accounts. A shop that bought 350,000 a year was dropped without a reason | R3-095, R3-032, R3-090 | practice, anecdote |
| N-24 | **A delivery claim has a deadline** of 3 to 60 days. A box that nobody checked loses the claim as well as the record | R3-022, R1-077 | practice |
| N-25 | **An order can be changed only up to a cut-off,** 14 to 45 days before it ships | R3-012, R3-017 | practice |

### Money

| # | What real shops have and the simulator lacks | Evidence | Class |
| --- | --- | --- | --- |
| N-30 | **Sales tax is not the shop's money.** It builds up in the bank and leaves in one lump, monthly or quarterly. A bank balance read as "money for stock" is wrong by that much | R4-057 | practice |
| N-31 | **Rent jumps.** In one year 41% of Canadian retailers who rent saw rises of 6 to 29%, and 10% saw 30% or more | R4-074 | measured-adjacent |
| N-32 | **Most debt is not a credit line.** 79% of US retailers owe something and only 38% use a line. A cash advance cost 94% a year in one sample | R4-040, R4-041, R4-063 | measured-adjacent |
| N-33 | **No evidence stands behind a flat holding cost of 20 to 30% a year.** It should be built from the cost of money, ageing by kind of goods, and room | R4-088 | retailer-estimate |

### Records

| # | What real shops have and the simulator lacks | Evidence | Class |
| --- | --- | --- | --- |
| N-40 | **The meaning of a column changes partway through a shop's history** (a cost rule, a tax setting, a stock definition) | R5-049, R5-022, R5-087 | practice |
| N-41 | **The price plan of the till decides which records exist.** Stock history is a paid extra on one common system. So what is missing is not missing at random | R5-067, R5-075 | practice |
| N-42 | **An edited order keeps the removed line in the export,** unmarked. A size swap looks like two sales | R5-059, R5-060 | anecdote |
| N-43 | **A refund and a restock are two acts.** A refund typed as an amount moves no stock | R5-013, R5-070 | practice, anecdote |
| N-44 | **"SKU" means a style in one shoe-shop system and a size in others** | R5-031 | practice |
| N-45 | **Exporting changes the file.** A spreadsheet destroys barcodes. One system sends any export of more than 50 orders by email, to the store owner as well as to whoever asked | R5-086, R5-063 | practice |
| N-46 | **Counting adds errors as well as removing them.** In one agency about four fifths of the mismatches came from the correcting itself | R1-085 | measured-adjacent |
| N-47 | **Record errors lean one way.** About six wrong records in ten show more stock than the shelf holds | R1-003, R1-033 | measured-adjacent |

### Owners and staff

| # | What real shops have and the simulator lacks | Evidence | Class |
| --- | --- | --- | --- |
| N-50 | **The till price is often below the tag, and the owner mostly does not see it.** Small shops gave a discount to 46 of 100 who asked, 10% in the middle, and staff asked a manager in 6 cases of 751 | R7-110, R7-111 | measured-adjacent |
| N-51 | **People order less than advised just after a stock-out,** because the low sales look like low demand | R7-009 | mechanism |
| N-52 | **Somebody is missing or late.** In small hourly businesses 8% of shifts were missed and 18% began late | R7-082 | measured-adjacent |
| N-53 | **One visible mistake of an adviser costs it trust at once,** and the next four decisions too | R7-013 | mechanism |

## What to do with this list

Each line should become an issue in the register (`register/register_issues.py`, added at the end so the numbers stay) with a package or the word "deferred". N-01 to N-53 are in the register as NF-01 to NF-53, on `shaurya/port-register`. N-54 to N-62 are not yet. The lines that change a decision the product makes, and so come first: N-01, N-02, N-05, N-06, N-30, N-50. N-54 to N-62 were found on Dec 31 after that was written. N-54 and N-57 belong with the first.
