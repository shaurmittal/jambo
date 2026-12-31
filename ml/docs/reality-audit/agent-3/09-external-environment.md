# 09. External environment

Agent 3 (adversarial realism challenge). Simulator commit `b289c9c`, every audited setting on.

## The short answer

A simulated shop stands alone in an empty landscape. Around it are: a calendar with five named retail seasons, a weather number, a fashion trend and a "price mood" shared with other shops in the same time zone, and a possibility that the street goes quiet one day for an unnamed reason. That is the whole outside world.

There is **no competitor, no local economy, no inflation in what shoppers will pay, no town, no street, no neighbour, no event with a name, and no season in the products.** Because nothing outside has a name or a cause, nothing outside can be known in advance, and a real owner's most valuable knowledge ("the college is back on the 2nd", "the outlet opens in March", "it's going to snow Thursday") has no place.

## Category by category (brief section G)

| Topic | Status | What the simulator does | What it cannot represent | Evidence |
| --- | --- | --- | --- | --- |
| Where the shop is | Minimal | One of four places with equal chance: US Pacific, US Eastern, Toronto, Vancouver. It sets the time zone, the currency and the national holidays | A city, a neighbourhood, a mall or a high street, a tourist town, a college town, a climate. Calgary, Texas, Florida and Quebec do not exist | `world/business.py` |
| Weather | Minimal | One number from -1 to 1 for each time zone for each block of three days, every value equally likely, summer and winter alike. It scales visits by a factor the shop was drawn with (which can be negative: busier in bad weather) | Temperature, rain, snow. A cold snap in October. A warm winter that kills boot sales for the whole season. Forecasts the owner can act on | `world/environment.py` |
| Weather and product mix | Absent | Weather never touches which product is asked for | Boots, sandals, rain boots, winter coats. The largest weather effect in this trade | `world/choice.py`: weather is not an input |
| Seasons of the year | Partial | The shop's visits may follow one yearly wave. Named seasons: Christmas run-up, Black Friday, Boxing week, back to school, quiet January and February. 80% of shops feel each | Easter, Mother's Day, Father's Day, prom, graduation, wedding season, Thanksgiving weekend travel, Victoria Day, summer holidays, tax-refund weeks | `world/calendar.py` |
| Seasons of the products | Present, misaligned | A seasonal style has a season of 90 to 210 days. **Its start date is the style's own: any day of the year.** Two seasonal styles in the same shop have unrelated seasons | Spring-summer and fall-winter: the whole industry's two-season rhythm, with deliveries in February and August and clearances in January and July | `world/core_styles.py` `season_begins` (a random day 1 to 365), `world/lifecycle.py` |
| Public holidays | Active | Shops close on a drawn set of national holidays | Holiday trading hours, the Sunday before Christmas | `world/calendar.py` |
| School calendars | Partial | Back to school as a traffic multiplier (shoes up to x2.5, clothes up to x1.8) | Different dates by state and province. The demand being for children's sizes | `world/calendar.py` |
| Local events | Absent with a name | Random "shock" days: 0% to 6% of days, visits x0.05 to x8, no cause, not known ahead | A festival the owner plans for | `world/demand_habits.py` |
| Tourism | Absent | - | Summer towns, ski towns, border towns | Concept search |
| Economic conditions | Minimal | A slow drift in visits (turning every 250 to 500 days) and shorter swings, each shop its own. A "price mood" per time zone moves shoppers between cheap and dear styles | A recession that hits every shop at once. Unemployment. Fuel prices. Interest rates that change the loan | `world/environment.py` |
| Inflation | Partial | Supplier prices rise 3% to 7% once or twice a year. Rent rises. **Shoppers do not react to price, so inflation has no effect on demand** | Shoppers trading down. Wage inflation | `world/price_rises.py`, `world/other_costs.py`, document 04 |
| Tariffs | Partial | A "tariff year" (one year in five) in which 60% to 80% of styles rise instead of 20% to 40% | A tariff on one country that hits some brands and not others. A tariff announced, delayed, changed | `world/price_rises.py` |
| Exchange rates | Absent | A Canadian shop buys and sells in Canadian dollars at fixed numbers | The Canadian shop buying US brands, whose costs move with the dollar | Concept search |
| Competitors | Absent | Nothing | A rival opening, a rival closing (the best thing that can happen to a shop), a rival's sale, a brand's own shop, the mall, online | Concept search: no competitor anywhere |
| Online | Absent | Nothing | Showrooming, the shop's own web sales, marketplace sales, "I saw it cheaper on my phone" | Same |
| Neighbourhood changes | Partial | `lasting_loss`: in 30% of shops, from some day, 15% to 60% of visitors stop coming, in half of cases for good. The code's own comment: "a big neighbour leaves, the road is dug up, a brand sells direct" | A change for the better. A cause the owner can see and respond to | `world/lasting_loss.py` |
| Supply-chain disruptions | Partial | Each supplier has its own bad fortnights | A disruption that hits many brands at once | `world/supplier_habits.py` |
| Regulatory events | Absent | - | Minimum-wage rises, a new tax, a lockdown | Concept search |
| Unexpected events | Partial | Shock days, closed-by-chance days (0% to 2%) | A burst pipe that closes the shop for three weeks | `world/demand_habits.py` |
| Fashion trends | Partial | Per time zone, lasting 7 to 42 days, lifting or pressing one of eight hidden style groups. Half the shops feel none | See document 04 | `world/environment.py` |

## What is shared between shops, and what is not

| Shared by shops in the same time zone | Each shop's own |
| --- | --- |
| The weather number | How strongly weather moves it (and in which direction) |
| The trend (which hidden style group is hot) | Whether it feels trends at all |
| The price mood | The slow drift and swings of its traffic |
| National holidays | Which named seasons it feels and how strongly |
| A supplier's habits (shared by all shops that buy from it) | Its shock days |

Measured in the baseline (February to October, weekday pattern and slow drift removed): the median correlation of daily visits between two shops in the same time zone is 0.02. A few pairs of weather-sensitive shops reach 0.6 to 0.9. So "the same town" exists only as the weather.

## The misaligned product seasons, shown

Read in `world/core_styles.py`: for a style whose life-cycle shape is not "seasonal", the first day of its season is `randint(1, 365)`, a different draw for each style in each shop. For a "seasonal" shape it is centred on the style's own peak day, which is also drawn per style.

A worked picture, using the rule as written, for three seasonal styles in one shoe shop with a 150-day season:

| Style | Season begins (its own draw) | In season | A shoe retailer would call it |
| --- | --- | --- | --- |
| A | 12 March | March to August | A spring-summer shoe. Fine |
| B | 3 July | July to November | Starts in the summer clearance and ends before Christmas. Nothing |
| C | 20 December | December to May | Starts after the boot season is over. Nothing |

Measured in the baseline: of the 989 seasonal styles that sold fast enough to be noted, the month in which the season began was spread across the whole year (65 to 112 in every month; January 65, April 79, July 92, October 79, December 112). There is no spring peak and no fall peak.

So "seasonal" in the simulator means "wanted for part of the year", and not "belongs to spring or to fall". The consequences reach far:

- **No shared season change.** A real shop turns over most of its floor twice a year and has two clearance periods. A simulated shop has styles coming into and going out of season every week of the year.
- **Weather cannot matter**, because no style is a winter boot.
- **A forecasting model trained here cannot learn the industry calendar**, which is the single strongest pattern in real footwear data.

## What the outside world cannot do to a simulated shop

Each of these is a normal year's event for some real shop. None can be produced, by any setting:

1. A competitor opens within sight of the door.
2. The main brand opens its own shop, or starts selling direct at 20% less.
3. A competitor closes and its customers arrive.
4. A warm November.
5. A recession that lasts a year and hits every shop.
6. A local employer shuts.
7. The exchange rate moves 10%.
8. A named event the owner has known about for months.
9. Shoppers refusing a price rise.

The nearest thing to 1, 2 and 6 is `lasting_loss`, which removes a share of visitors with no cause. It cannot be told apart from the others in the shop's records, and the owner cannot respond to what caused it.

## What a retailer would recognise, dispute and say is missing

| Recognise | Dispute | Missing |
| --- | --- | --- |
| "Christmas, Black Friday, back to school" | "Weather doesn't just change how many come. It changes what they buy" | Competitors |
| "January and February are dead" | "My seasons are spring and fall. Everyone's are" | Online |
| "Some weeks are just bad" | "A 2,000-person day I didn't see coming?" | The town: events, employers, tourists, students |
| "A street can die when the anchor leaves" | "When prices went up, people noticed" | The economy |
| "Prices rise every year" | "Rain is good for me, cold is good for boots, heat kills me" | The exchange rate (for Canadian shops) |
