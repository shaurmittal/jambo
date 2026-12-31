# 11. Interactions and feedback loops

Agent 3 (adversarial realism challenge). Simulator commit `b289c9c`, every audited setting on.

## The short answer

My assignment was to assume that reasonable parts can add up to an unreasonable whole, and to test it. The simulator is built from about eighty separate mechanisms. Each has its own careful description and its own tests. What joins them is thin: **almost everything in a simulated shop is connected through two numbers only, the stock on the shelf and the cash in the bank.** Whatever in a real shop is connected through people, through attention, through reputation or through the outside world is not connected here.

I measured the strength of each connection by switching one mechanism off and running the same shops again. Four findings stand out:

1. **Several mechanisms that look important change almost nothing.** Record errors, supplier credit, the rescue ladder, cutting staff hours and an informed opening order each moved a year's results by well under 1% when switched off.
2. **Two connections run the wrong way.** Marking down loses money in every shop. Cutting staff costs nothing.
3. **There is no upward loop.** A shop can lose customers by disappointing them. It cannot gain a single one by serving them well. Shops that served their customers best in 2026 grew no faster than the worst.
4. **Things that move together in life are independent here.** Mistakes do not follow busy days, shops in the same town do not share good and bad weeks, a product's season has nothing to do with the calendar, and troubles do not share causes.

## How the paired runs were made

The same 12 shops (seed 42), the same 365 days, the audited settings, one setting changed each time, compared with an unchanged control run. Because every random draw is keyed by shop and day, two runs differ only through the changed setting and what follows from it. Scripts: `ml/data/_tools/audit3/batch1.sh`, `batch2.sh`, `compare_money.py`. Money is never added across currencies: five of the twelve shops trade in Canadian dollars and seven in US dollars, so each result is given twice.

Limits: twelve shops and one seed. None of the twelve closed in the control run, so these runs describe shops that survive, and say less about the distressed shops in the 32-shop baseline. A small difference (under about 1%) should be read as "no measurable effect in this sample", not as an exact size.

## The connections, measured

"Days unchanged" is the share of the 4,380 shop-days on which the number of units sold was identical to the control. It shows how far a change spreads.

| What was switched | Gross margin (CAD shops, USD shops) | Units sold | First choices missed (control: 27.7%, 20.4%) | Cash at year end | Days unchanged | Reading |
| --- | --- | --- | --- | --- | --- | --- |
| Staff-hours cutting off (`cuts_hours`) | 0.0%, 0.0% | 0.0%, 0.0% | same | 0%, -0.05% | 100% | Staff hours touch nothing but the wage bill |
| Supplier credit off (`supplier_credit`) | -0.1%, -0.1% | -0.2%, -0.2% | 28.0%, 20.5% | +0.2%, -0.1% | 94% | No measurable effect |
| Rescue ladder off (`rescues`) | 0.0%, +0.6% | -0.1%, -0.1% | 27.8%, 20.3% | -0.6%, -7.5% | 93% | Changes the bank balance a little, sales not at all |
| Informed opening order off (`informed_opening`) | -0.5%, -0.9% | -0.1%, +0.3% | 27.6%, 20.1% | -2.7%, -3.9% | 54% | The owner knowing their market on day one is worth under 1% |
| Theft, damage, receiving mistakes, late entries off | +0.2%, -0.1% | +0.3%, +0.4% | 27.4%, 20.2% | +0.3%, +1.2% | 79% | Wrong records are nearly harmless |
| Wrong boxes and wrong rings off | +0.2%, 0.0% | -0.3%, +0.5% | 27.8%, 19.9% | -0.8%, +0.1% | 56% | The same |
| Owner's pay off (`owner_pay`) | 0.0%, +0.5% | +0.3%, +0.2% | 27.5%, 20.3% | **+119%, +64%** | 89% | Money taken out does not limit sales in shops that survive |
| Lasting loss of visitors off (`lasting_loss`) | 0.0%, +2.8% | 0.0%, +5.3% | 27.7%, 20.7% | 0%, +1.5% | 92% | One of the twelve shops had such a loss |
| "Disappointed shoppers stay away" off (`lost_shoppers`) | +1.8%, +6.0% | +2.7%, +6.0% | 28.1%, 20.2% | +1.6%, +6.8% | 63% | The one loop from service to footfall. Visits +8.5%, +6.4% without it |
| Using days-in-stock when ordering, off (`stock_aware_buying`) | -4.4%, -9.1% | -5.6%, -8.3% | **33.7%, 27.4%** | +2.2%, -5.8% | 41% | A real effect. It depends on a perfect daily stock history |
| Opening stock x 0.3 | -7.8%, -6.9% | -4.6%, -4.5% | 33.2%, 22.6% | -42%, -10% | 31% | One shop closed |
| Opening stock x 3 | +5.8%, +5.9% | +5.4%, +6.7% | 20.3%, 15.4% | +30%, +34% (free stock) | 35% | More stock helps, and nothing pushes back |
| Owner's buying replaced by "weeks of stock" | -3.1%, +5.0% | +3.8%, +11.5% | 27.8%, **11.4%** | -13.9%, -1.6% | 27% | A plain rule matches or beats the simulated owner |
| Owner's buying replaced by "what sold last month" | -18.3%, -23.9% | -15.1%, -20.4% | 44.7%, 36.2% | -44%, -33% | 27% | A poor rule is clearly punished |
| Markdowns and campaigns off | **+18.0%, +12.6%** | -2.6%, -3.3% | 27.2%, 20.0% | +14.3%, +13.1% | 55% | Discounting destroys value here, in 12 of 12 shops |
| No buying at all | -52%, -67% | -64%, -72% | 71.1%, 66.8% | (books off) | 16% | Buying is what matters most |

Read as a whole, the table says where the simulator's weight really lies: **how much is bought** matters a great deal, **how prices are cut** matters and in the wrong direction, and **almost everything else is decoration** as far as a year's outcome goes.

That does not make the smaller mechanisms pointless. They shape what the records look like, which matters for testing software that reads records. But it does mean that an AI scored on a year's outcome is being scored almost entirely on buying depth and on not discounting.

## The loops that exist

| Loop | How it works in the simulator | Measured | Realistic? |
| --- | --- | --- | --- |
| Empty shelf, fewer sales, smaller reorder, emptier shelf | The owner orders from recent sales. A size that was out sold nothing, so the rule would order less. The owner corrects for days out of stock | Without the correction, missed first choices rise by 6 to 7 points | The loop is real in the trade. The correction relies on data most shops do not have |
| Empty shelf, disappointed shopper, fewer visitors for some weeks | `lost_shoppers`. Half the shops are drawn with this at zero | Costs 6% to 8% of visits in the twelve shops | Real in kind. Only downward (see below) |
| Less cash, trimmed orders, emptier shelves, fewer sales, less cash | Orders are cut to the money free after bills | In the baseline, 13 of 32 shops put orders off for money, 7 on more than 100 days | Real and well built |
| Late payment, supplier demands cash, then stops shipping | `supplier_credit` | No measurable effect in the twelve shops | Real in kind. Rarely reached in this sample |
| Losses, cut staff hours, lower wage bill | `cuts_hours` | Saves wages. Sales unchanged | Half a loop. The half where service suffers is missing |
| Many markdowns, shoppers learn to wait | `patient_shoppers`, two thirds of shops | Part of why markdowns lose money here | Real in kind |
| A better range, more visitors ask | `range_appeal` | Removing the best-selling half of styles cost 14% to 78% of requests (document 04, D4) | Real in kind. Counts the range on paper, never what is in stock |
| The owner learns a brand's true lead time | `_observed_lead_days` | Not separately measured | Real |

## The loops that are missing

| In a real shop | Here |
| --- | --- |
| **Good service grows the business.** Happy customers return and tell others | Absent. No shopper has an identity and nothing can add a visitor beyond the number the shop was drawn with |
| **A wanted product brings new people in**, and they buy other things | Absent. A hot product only takes requests from the shop's other products (document 14, scenario 4) |
| **A sale brings people in off the street** | Absent. A discount can only convert more of those already coming |
| **Too few staff, lost sales, less money for staff** | Absent. No staff |
| **A busy day causes mistakes, which cause stockouts later** | Absent. Mistakes are the same every day |
| **Too much stock costs money and space**, which forces markdowns | Absent. Stock has no holding cost and no size |
| **A price rise loses some customers** | Absent. The price on the tag does not affect demand |
| **An owner burnt by a mistake changes their habits** | Absent. Habits are drawn once and kept |
| **A competitor reacts** to what the shop does | Absent. No competitor |
| **A supplier treats a growing account better** and a shrinking one worse | Absent. Only the payment record counts |

### The missing upward loop, measured

If serving customers well ever helped a simulated shop grow, shops that filled more first choices in 2026 should have more visitors in early 2027 than a year before. In the baseline (28 shops still open, comparing 5 January to 29 April in both years):

| Measure | Value |
| --- | --- |
| Visits a year later as a share of visits the year before | Middle shop 0.96. Seven shops grew 10% or more, eleven shrank 10% or more |
| Link between a shop's first-choice fill rate in 2026 and its growth in visits (rank correlation; shops that "lost their street" left out) | **0.01** |
| Growth of the best-serving third of shops | 0.98 |
| Growth of the worst-serving third | 1.00 |

Growth and decline in this world are weather: a slow drift each shop was drawn with. Nothing a shop does well shows up in its footfall.

For Jambo this is a structural limit. The product's case to an owner is "serve the demand you are missing and the business grows". Here the most that can be recovered is the sale itself.

## Things that are independent and should not be

| These move together in a real shop | Here | Evidence |
| --- | --- | --- |
| Mistakes at the till and how busy it is | Unrelated. 8.1 wrong rings per 1,000 sales on the busiest fifth of days, 9.6 on the quietest | Document 03 |
| Mistakes and who is working | No "who" | Document 14, scenario 9 |
| Theft and what is worth stealing, or how many staff are watching | Every unit has the same chance every day. Losses per 100 shop-days: 50.4 busiest fifth, 48.1 quietest | Document 03 |
| Good and bad weeks of shops in the same town | Unrelated. Median correlation of daily visits between two shops in the same time zone: 0.02, the same as between shops in different zones | Document 04 |
| A product's selling season and the time of year | Unrelated. Season start dates are spread across all twelve months | Document 09 |
| Weather and what people buy | Unrelated. Weather scales visits only | Document 09 |
| Weather this week and next week | Unrelated. Link between one three-day block and the next: -0.08 to +0.08 | Document 14, scenario 11 |
| How popular a size is and how well it is kept in stock | Unrelated. The most wanted tenth of sizes was empty on 29% of days, the least wanted half on 29% | Document 14, scenario 6 |
| The return rate and the product (boots, gifts, fit) | One rate per shop for everything, drawn from 0% to 40% | Document 04 |
| A hot shoe in one shop and the same shoe in the next | No shared products | Document 04 |
| One trouble and another (slow sales, a late supplier, a staffing gap) | Separate dice, linked only through cash | Document 14, scenario 13 |
| The price a shop charges and how many buy | Unrelated | Document 04, D1 |
| The size of a shop and how a brand treats it | Unrelated | Document 07 |
| How much stock a shop holds and what it pays to hold it | Unrelated | Document 06 |
| Rent and how the shop is doing | Rent is set from sales the owner expected on day one and rises on a schedule | Document 08 |

Each of these would pass a unit test, because each mechanism does what its description says. The unrealism is in the absence of a link, and nothing tests for an absence.

## Artificial predictability, and its opposite

**Too regular:**

| What | How regular | A real shop |
| --- | --- | --- |
| The owner | Acts on a rule every evening. The longest gap with no owner action was 1 to 5 days in all 32 shops | Weeks go by |
| Bills | 96.9% of supplier bills paid on the due day itself, none early | A scatter |
| A style's popularity | One number for life, shaped by a fixed curve | Rises, dies, sometimes returns |
| A supplier's habits | Fixed for the run, apart from bad fortnights | Change with ownership, season and how much they need the account |
| The share of visitors who ask | One number per shop. Week to week it varied by a middle value of 9% of itself | Moves with staffing, stock and season |
| Outgoings | Rent, wages, fees on fixed days | Lumpy |

**Too random:**

| What | How random | A real shop |
| --- | --- | --- |
| Big days | A "shock" of up to eight times normal visits on a random day with no cause and no warning | Known weeks ahead: a festival, a sidewalk sale |
| Weather | A fresh draw every three days | Spells and seasons, with a forecast |
| Product seasons | A random start day per style | Two seasons a year, shared by the whole trade |
| Which shops struggle | Drawn that way on day one. Four shops began a rescue within the first two weeks | Has a history and reasons |

The combined effect on a learning system is awkward: the parts of the world a model could usefully learn (calendar, weather, product type) are noise here, and the parts that are hard in reality (what the owner will do, when a bill is paid, how a style will sell next month) are close to fixed.

## What piles up over time

The baseline is 480 days, long enough to compare the same weeks a year apart (28 shops still open).

| Measure | What happened |
| --- | --- |
| Units on the shelf, 29 April 2027 against 29 April 2026 | Middle shop 16% more. Twelve shops held at least a fifth more, three at least a fifth less |
| Cash, the same two dates | 19 of 28 shops had less a year later |
| Dead stock at the end | 41% of stock at cost had not sold in 90 days |
| Record accuracy | Improved slightly over the run (13.9% of size-days wrong in the first 120 days, 10.7% in the last), where a real shop's records decay between counts |
| Closed for good | 4 of 32 |
| Grew through its own doing | None can |

So over sixteen months the typical simulated shop slowly fills with stock and drains of cash, while its owner goes on taking a wage and nothing happens to force the issue except the bank balance reaching zero. Whether that describes real independents I cannot say from data. A retailer would probably say the direction is familiar for a weak shop and wrong for a good one, and that a good shop has a January clearance that resets the picture every year. There is no such reset here, because there is no shared season.

## Businesses that look right by the year and wrong by the day

This is the pattern I was asked to hunt for. Four examples from the baseline, each with yearly figures a reviewer would wave through:

| Shop | Looks right | Is wrong |
| --- | --- | --- |
| store-27 | Wage share of sales 10.5% | Sells 54 pairs a day, with up to 75 asking shoppers in one hour, on about 42 paid staff-hours a week in a shop open 63 hours |
| store-19 | $1.27M a year from 16 styles | Its most-wanted shoe in size 9 was on the shelf on 59 of 480 days. It lost 54% of its visitors on one day in September and the owner did nothing in particular |
| store-11 | A clothes shop with ordinary yearly traffic | 2,015 visitors on Thursday 28 May 2026, eight times its usual day, with no cause and no warning: one every 11 seconds for six hours |
| store-22 | A small clothes shop that failed, as some do | It sold five items a day while the owner was set to draw $8,180 a month. It was never a business |

All four are in document 13 or documents 03, 05 and 08 with their numbers.

## Questions for the founders

1. Is it acceptable that an AI scored on a year's outcome here is scored almost only on buying depth and on not discounting? If not, stock needs a cost inside the run before anything else is evaluated.
2. Which missing loop matters most to the product's story: service growing the business, staffing affecting sales, or the owner's limited time? Each is a large piece of work, and I would not attempt all three.
3. Should mistakes be tied to busy days and to people? That needs staff to exist in some form, so it is the same decision as question 2.
