# Data card supplement for optional world rules

Scope as of 27 December 2026. Use the shared synthetic v1 data card
for the base engine and exported columns. This supplement covers
mechanisms available in the world package. A mechanism can exist here
before the shared runtime has a command-line switch for it. Read the
run manifest to determine which rules the runtime actually applied.

**Source for all distributions below is assumption.** The choices are
for testing sensitivity. None was fitted to retail evaluation data.
Discrete lists have equal probabilities unless weights are specified.
Each named store or supplier draw persists across the run. Disabled
mechanisms leave other draw keys alone.

## Visitors and items

| Mechanism | Unit of variation | Values and dependencies |
| --- | --- | --- |
| Annual traffic | Store | None, additive or multiplicative. Cosine period 365.2425 days. Uniform amplitude 0.10–0.65 and phase 0–1 cycles. Additive baseline is weekly visits divided by seven. Clamp negative intensity to zero. |
| Weekend and hourly profiles | Store | Independent 80% eligibility for each inherited profile. Profiles can be flat even when eligible. Closed days remain closed. |
| Count distribution | Store and local day | Poisson, gamma–Poisson or zero-inflated Poisson. Gamma shape 1, 4 or 16 with reciprocal scale. Excess-zero probability uniform 0.02–0.20. Otherwise multiply intensity by the reciprocal of the nonzero-day probability. One daily draw shared across hours. |
| Trend eligibility | Store | 50%. The run-wide off switch wins. Only matching style groups respond to a regional shock. |
| Lifecycle mix | Store, then style and colour | Balanced or one of four favored shapes. Favored shape 70%, each other shape 10%. Basic, fad, slow start and seasonal retain base appeal and timing parameters. All sizes share a shape. |
| Response | Store | None, linear, saturating or threshold. Threshold 10%, 20% or 30%. Original zero sensitivity suppresses all responses. See [equations](MECHANISMS.md#store-product-rules-ready-for-integration). |
| Demand habits | Store | Off by default. Spread of appeal, ageing, pull of trends, closed days, shocks, holidays, weather, returns, the size mix of styles and the pull of the range from ranges. See the [table](DEMAND-HABITS.md#a-stores-habits). |
| Store calendar | Store | Off by default. Seasons of the trade, holidays and weekdays on which it is shut, seven weekday factors, and momentum over weeks and years. See the [tables](CALENDAR.md). |
| Drawn spells | Region | Off by default. Trends of 7 to 42 days and moods of 45 to 180 days, on no grid. See the [table](DEMAND-HABITS.md#a-regions-trends-and-moods). |
| Catalog habits | Store | Off by default. Price level, price endings, opening cover, traffic guess, buyer's eye, suppliers and colours from ranges. See the [table](CATALOG-HABITS.md#the-ranges). |
| Shop sizes | Store | Off by default. 65% smaller shops with 50 to 100 styles, 35% mid-sized with 85 to 170, and of 100 stores 7 with under 50 and 7 with over 170. At least one of every size. See the [table](BREADTH.md#what-a-store-draws). |
| Many suppliers | Store | Off by default. 1 to 60 suppliers from a pool of 400, half as many as likely as twice as many. |
| Shopper types | Store and visitor | Off by default. 15% of stores have only the usual shopper. In the others 20% to 90% are usual, and bargain hunters, exact, easy and returning shoppers split the rest. In 75% of stores 5% to 60% of those who ask for nothing try a shoe on. See the [table](SHOPPER-TYPES.md#what-a-store-draws). |
| Lost shoppers | Store | Off by default. In one store in three nobody stays away. In the others 0 to 100% of the share that lately left with nothing, half forgotten after 14 to 90 days. See the [table](LOST-SHOPPERS.md#what-a-store-draws). |
| Patient shoppers | Store and visitor | Off by default. In one store in three nobody waits for a markdown. In the others 0 to 50% of the share of the store that was marked down lately, half forgotten after 14 to 90 days. They wait up to 14 to 120 days, for 5 to 30% off. See the [table](PATIENT-SHOPPERS.md#what-a-store-draws). |
| Comes again | Store and visitor | Off by default. In one store in three nobody comes back for a size that was gone. In the others 0 to 60% of those who left with nothing do, 1 to 3 times within 7 to 60 days. Half of the stores take names and call. See the [table](COMES-AGAIN.md#what-a-store-draws). |
| Markdown steps | Store | Off by default. 80% of owners ask when the shoe last sold, and not each size. 75% take 10 to 30% more off after 14 to 60 days without a sale, down to 40 to 80%. Half order no more of a shoe on sale, and 20% put it back to the full price when a box brings half of the sizes. See the [table](MARKDOWN-STEPS.md#what-an-owner-draws). |
| On the wall | Store and visitor | Off by default. Of those who want a shoe that is gone in every size, 5 to 100% ask for it by name, half as many after each 7 to 365 days. The others take their second choice, 30 to 100% of the rest find something else, and the others leave without a word. See the [table](ON-THE-WALL.md#what-a-store-draws). |
| Next size | Store and visitor | Off by default. When their size is gone, 0 to 25% of the shoppers of a shoe store and 0 to 50% of those of a clothes store take the next size of the same shoe before anything else. 50 to 95% of them go up. See the [table](NEXT-SIZE.md#what-a-store-draws). |
| Fixed tastes | Visitor and variant | Uniform midpoint in one of 2⁵² bins. Rank by negative natural log of the draw divided by the item's score. Keep at most three alternatives in the same size if substitution is allowed. No stock inputs. |
| Operational eligibility | Store | Returns, shrinkage, receipt errors and late entries each independently enabled with probability 80%. This controls whether the base event process can happen. Actual event rates stay in the runtime. |

## Orders and invoices

| Mechanism | Unit of variation | Values and dependencies |
| --- | --- | --- |
| Carton | Store, supplier and variant | Each size contributes 1, 2 or 3 units with probabilities 50%, 25%, 25%. One style and colour per offer. Minimum of 1, 2 or 3 cartons. |
| Owner habits | Store | Off by default. Markdown timing and depth, look back, cover, margin, counting, reviews, first buys and cash kept back from ranges, plus orders changed by hand. See the [table](OWNER-HABITS.md#the-ranges). |
| First buys by sales | None drawn | Off by default. The recorded pace of the size, over the owner's wait and review. See the [rule](CATALOG-HABITS.md#first-buys-that-follow-what-the-store-sells). |
| Season view | Store | Off by default. 30% of owners see no season coming. The others believe a mix of their own guess and the hidden strength, with a sight of 0 to 0.9. See the [table](SEASON-VIEW.md#what-an-owner-knows). |
| Range drops | Store | Off by default. None, a half or one item dropped for each that arrives, or 0 to 5% of the range every 13 weeks. See the [table](RANGE-DROPS.md#what-a-store-draws). |
| Level shelves | Store | Off by default. None, a half or one item dropped for each that arrives (10%, 30%, 60% of stores). Leftovers leave after 28 to 182 days for 5% to 50% of their cost, in 10% of stores never. Stock and money for 20 to 45 weeks. See the [table](LEVEL-SHELVES.md#what-changes). |
| One back | Store | Off by default. Half of the owners buy one back after a single sale and no more. See the [table](LEVEL-SHELVES.md#one-back-after-a-single-sale-one_back). |
| Style markdowns | Store | Off by default. One discount for a style in a colour, once 30% to 100% of its sizes in stock are quiet. In 50% to 100% of cases on every size, else on the quiet ones. See the [table](STYLE-MARKDOWNS.md#what-a-store-draws). |
| Fixed costs | Store | Off by default. Rent of 5% to 45% and wages of 5% to 55% of the margin the owner expects, none in 10% and 25% of stores. 0 to 6 months of them in the bank at the start. Half of the owners have 1 to 12 months of money of their own to put in. A store closes once a bill is 30 to 90 days late. See the [table](FIXED-COSTS.md#what-a-store-draws). |
| Supplier stock | Supplier, item and day | Off by default. 0 to 60% of the runs of a size are sold out before the next one, which comes after 42 to 182 days, and 0 to 40% of the shoes are stopped in a year, and half as many want one after 60 to 365 days. Such orders are refused within 5 days. Needs `on_the_wall`. See the [table](SUPPLIER-STOCK.md#what-a-supplier-draws). |
| Exchanges | Store | Off by default. Of what comes back unworn, 20 to 80% in a shoe store and 10 to 60% in a clothes store is for the size, and 30 to 100% of those people ask for the size beside it on the spot. See the [table](EXCHANGES.md#what-a-store-draws). |
| Cuts hours | Store | Off by default. 70% of owners look at the books every 28 to 91 days and take 5 to 30% off the paid hours after a loss, down to 30 to 90% of the usual ones. See the [table](CUTS-HOURS.md#what-an-owner-draws). |
| People | Store | Off by default. The wages buy the hours at $15 to $28 each, in shifts of 4 to 8 hours. See the [table](PEOPLE.md#what-a-shop-draws). |
| Busy floor | Store and shopper | Off by default. 7 to 18 minutes for each shopper of shoes and 4 to 12 of clothes, and they wait 10 to 60 minutes on average. See the [table](BUSY-FLOOR.md#what-a-shop-draws). |
| Able staff | Store and person | Off by default. People 15% to 30% apart, who begin at 40% to 80% of what they can do. See the [table](ABLE-STAFF.md#what-a-shop-draws). |
| Stretched | Store | Off by default. A mistake is 1.5 to 3 times as likely on a full floor as on an empty one, and the year stays as it was. See the [table](STRETCHED.md#what-a-shop-draws). |
| Boxes wait | Store | Off by default. Unpacked in 20% to 80% of the time that no shopper needs, and after 5 to 21 days in any case. See the [table](BOXES-WAIT.md#what-a-shop-draws). |
| Owner evenings | Store | Off by default. 20 to 150 minutes for the bills, the stock and the price tags, fewer after a long day. See the [table](OWNER-EVENINGS.md#what-an-owner-draws). |
| Late orders | Store | Off by default. One owner in three never cancels. The others cancel what is missing 7 to 90 days after the promised day. See the [table](LATE-ORDERS.md#what-an-owner-draws). |
| Discount and terms | Store and supplier | No breaks, 5% from four and 10% from eight, or 10% from six and 15% from twelve. All units receive the qualifying price. Round to nearest cent, ties up, minimum one cent. Net 0, 15, 30 or 60 days from receipt. |
| Delivery | Supplier, promised fortnight and order | Inherit the supplier's 7, 14 or 28 day lead. Fortnight disruption risk 0%, 8% or 25% by supplier. A disruption adds 3–35 days and a 15% cancellation chance. Otherwise apply ordinary order draws, also used on surviving delayed orders. |
| Ordinary order draws | Order | 25% chance of 1–28 days extra wait. For more than one carton, 20% chance of a uniform partial shipment from one to one less than the ordered count. Remaining cartons follow 1–14 days later with a 5% chance of cancellation. Unsplit orders face the same 5% chance. |
| Billing | Supplier and receipt line | Exact, unit price error, quantity error or equal mixture of the two errors. Chance per line 1%, 5% or 10% when enabled. Add one unit or 5% to price, rounded half up with minimum one cent extra. No bill on a pure cancellation. |
| Dispute | Supplier and receipt line | Credit probability 50%, 90% or 100%. Delay 0, 7, 14 or 30 calendar days. Credit the full overcharge once or leave it open. Explicit bills and manual credits can exercise other cases. |

## Visibility and limits

- Keep profile settings, future supplier outcomes, scheduled credits,
  true demand and physical balances private. Restocking, payments and
  credits become observable only when recorded. Do not use this
  document's synthetic parameters as model features.
- The baseline path uses cumulative item sampling, standard store
  settings, single-size orders and exact receipt invoicing. Changing
  the sampler can alter first choices even at identical prices. Keep it
  fixed across policy arms. Keep code revision, seed, local start date,
  switches and resolved profiles with the evaluation report.
- No price elasticity has been estimated. The model cannot establish
  real lost sales, liquidation value, return-policy profitability or
  contractual supplier behavior. Cartons do not pool styles, and
  automatic disputes cover overcharges only. There is no credit recovery
  after the simulation stops unless a separate settlement trial runs
  through all outstanding dates.
- [Annual sensitivity](MECHANISMS.md#paired-year-with-all-four-settings),
  [markdown replay](PRICE.md), [carton assumptions](SUPPLIERS.md) and
  [invoice checks](COMMITMENTS.md) give the exact development settings.
