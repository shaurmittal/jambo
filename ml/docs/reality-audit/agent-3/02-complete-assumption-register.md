# 02. Complete assumption register

Agent 3 (adversarial realism challenge). Simulator commit `b289c9c`, every audited setting on.

## What this is, and what it is not

Each entry below is one assumption the simulator makes, with the fourteen fields the brief asks for. Every entry was read in the source file named in field 8. Where a value is described as "baseline", it was measured in the run made for this audit (seed 42, 32 shops, 480 days).

**It is not complete, and the title should not be read as a claim that it is.** It holds 129 full entries and 46 short ones. The simulator has about 95 settings and several hundred drawn numbers. What is missing is listed in document 18. The entries were chosen by importance to the decisions Jambo wants AI to make, not by ease.

How to read field 7 ("support"):

| Word | Meaning |
| --- | --- |
| Founder input | The code or its docs say a founder gave the number or the rule. In nearly every case the founder gave a middle value or one fact ("once or twice a year", "about 120,000 dollars") and the builders chose the spread around it, so the range is still engineering judgement. The founders' own rule, written in `ml/docs/realism/OWNER-ANSWERS.md`, is that an answer is used to check that a range is wide enough to hold it, and never to set the range |
| Engineering judgement | The module's own header says "Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset", or equivalent |
| Placeholder | Marked INTERIM in the code |
| External evidence | A measured source is cited. **No entry in this register has this status.** |
| Unknown | I could not tell |

That last point is the most important single fact in this register: **not one of the simulator's numbers that I read is tied to a measurement of a real shop.** The modules say so themselves. A few ranges are a founder's own estimates (rent and staff shares, the share of core styles, the share of seasonal hits reordered, suppliers' on-time shares). Everything else is a builder's judgment of what is plausible.

The five words the brief asks to be kept apart:

| Word | What it would take | How many of the 129 full entries reach it |
| --- | --- | --- |
| Implemented | The code does it | 129 (absences are recorded as "the simulator assumes there is none") |
| Correctly implemented | It does what its description says | Tested by a run or a demonstration only where field 3 or 9 gives a "baseline" figure or names a demonstration (about 50 entries). None of those contradicted its own description. The rest were read, not run |
| Plausible | A retailer would not object | Judged per entry in field 10. 48 entries are rated High importance to validate, 54 Medium, 27 Low |
| Supported by evidence | A measured source | 0 |
| Independently validated | Checked against real shops by someone other than the builder | 0 |

"Importance to validate" is my judgment of how much a wrong value would change what an AI learns or how it is scored: High, Medium, Low.


## Index

| ID | Assumption | Importance to validate | Support |
| --- | --- | --- | --- |
| S-01 | A shop sells either footwear or apparel, never both | Medium | Engineering judgement |
| S-02 | Apart from the size run, a shoe shop and a clothes shop behave almost the same | Medium | Engineering judgement |
| S-03 | A shop is in one of four places | Medium | Engineering judgement |
| S-04 | Opening hours are the same every open day, all year | Medium | Engineering judgement |
| S-05 | Some shops shut one weekday every week | Low | Engineering judgement |
| S-06 | Shop size is drawn from three bands of weekly visitors | High | Engineering judgement |
| S-07 | Shops are made to sell between about $100k and $5M a year | High | Founder input |
| S-08 | The share of visitors who ask for something is one fixed number per shop | High | Engineering judgement |
| S-09 | A shop has one size curve for all its styles | High | Engineering judgement |
| S-10 | Shoe sizes are seven whole sizes, 6 to 12; clothes are five | High | Engineering judgement |
| S-11 | Some sizes of a style are simply not carried | Low | Engineering judgement |
| S-12 | A product is a style, a colour and a size, with a cost, a price and a supplier. Nothing else | High | Engineering judgement |
| S-13 | No two shops carry the same product | High | Engineering judgement |
| S-14 | Unit cost is spread evenly from very cheap to dear | Medium | Engineering judgement |
| S-15 | List price is cost times a markup drawn per style | High | Engineering judgement |
| S-16 | A shop starts the run already open, with a full range and stock | Low | Engineering judgement |
| S-17 | The owner's opening stock leans toward what will really sell | Medium | Engineering judgement |
| S-18 | 10% to 30% of shops in a run are newly opened | Low | Engineering judgement |
| D-01 | Visitors arrive at random moments, independently of each other | Low | Engineering judgement |
| D-02 | Each day gets its own random luck on top of the pattern | High | Engineering judgement |
| D-03 | The time-of-day pattern is one fixed bell curve per weekday | Medium | Engineering judgement |
| D-04 | Weekends are quieter in some shops and up to three times busier in others | Low | Engineering judgement |
| D-05 | A shop's year follows at most one smooth wave | Medium | Engineering judgement |
| D-06 | Five retail seasons exist | High | Engineering judgement |
| D-07 | Weather is one number per time zone per three days | High | Engineering judgement |
| D-08 | Now and then a day has wildly more or fewer visitors for no reason | High | Engineering judgement |
| D-09 | Traffic drifts and swings on its own | Medium | Engineering judgement |
| D-10 | How many visitors ask does not depend on today's fashion, fads or seasons | High | Engineering judgement |
| D-11 | A better range makes more visitors ask, with diminishing effect | Medium | Engineering judgement |
| D-12 | The tag price has no effect on whether a visitor asks | High | Engineering judgement |
| D-13 | Half of shops' shoppers ignore discounts entirely | High | Engineering judgement |
| D-14 | A discount converts more of the same visitors; it never brings new ones | High | Engineering judgement |
| D-15 | There are five kinds of shopper | Medium | Engineering judgement |
| D-16 | Nobody is a regular | High | Engineering judgement |
| D-17 | A missed shopper may make others stay away, for a while | High | Engineering judgement |
| D-18 | A shopper has at most three second choices, in the same size | Medium | Engineering judgement |
| D-19 | In half of shops nobody ever takes a substitute (base rule); with shopper kinds the share varies | High | Engineering judgement |
| D-20 | Some shoppers take the next size up or down | Medium | Engineering judgement |
| D-21 | Some shoppers come back for a missing size, and some wait for a markdown | Medium | Engineering judgement |
| D-22 | A shopper may not find a style that is not on the wall | Low | Engineering judgement |
| D-23 | A shopper asks for one item, sometimes two or three | Medium | Engineering judgement |
| D-24 | Every sale is one unit at the tag price | Low | Engineering judgement |
| D-25 | The return rate is one number per shop, anywhere from none to 40% | High | Engineering judgement |
| D-26 | Returns come back within days to weeks | Low | Engineering judgement |
| D-27 | Most returned items go back on the shelf | Medium | Engineering judgement |
| D-28 | A style's popularity is fixed for life and very unequal | Medium | Engineering judgement |
| D-29 | Styles follow one of four life shapes | Medium | Engineering judgement |
| D-30 | A seasonal style's season starts on its own random date | High | Engineering judgement |
| D-31 | Fashion trends are short and shared across a time zone | Medium | Engineering judgement |
| D-32 | A 'price mood' moves shoppers between cheaper and dearer styles | Low | Engineering judgement |
| O-01 | The owner reviews every size of every style, every evening | High | Engineering judgement |
| O-02 | The owner can only see sales and stock records, never a request | High | Engineering judgement |
| O-03 | The owner knows how many of the last 28 days each size was in stock | Medium | Engineering judgement |
| O-04 | How much to order follows a formula | Medium | Engineering judgement |
| O-05 | Three owners in four bend the formula a little | Low | Engineering judgement |
| O-06 | The owner keeps a fixed share of cash back from buying | Low | Engineering judgement |
| O-07 | The owner marks down after a fixed number of days without a sale | High | Engineering judgement |
| O-08 | The owner accepts every markdown the rule proposes | Medium | Placeholder |
| O-09 | The owner sometimes runs a short offer | Medium | Engineering judgement |
| O-10 | Owner habits never change during a run | High | Engineering judgement |
| O-11 | One hidden 'careful' trait leans several habits the same way | Low | Engineering judgement |
| O-12 | The owner orders ahead for seasons and core styles differently | Medium | Founder input |
| O-13 | The owner remembers how a style did last season, imperfectly | Low | Engineering judgement |
| O-14 | The owner cancels a late order after a fixed wait | Low | Engineering judgement |
| O-15 | In trouble, the owner follows a ladder of rescue efforts | High | Engineering judgement |
| O-16 | The owner never takes a day off | Medium | Engineering judgement |
| O-17 | The owner's pay follows one of three styles | High | Founder input |
| O-18 | There are no employees | High | Engineering judgement |
| O-19 | Cutting staff hours saves wages and changes nothing else | High | Engineering judgement |
| O-20 | Service is instant and unlimited | High | Engineering judgement |
| I-01 | Stock takes no space and has no limit | High | Engineering judgement |
| I-02 | Holding stock costs nothing inside the world | High | Founder input |
| I-03 | Every unit is on the shelf and sellable the moment it arrives | Medium | Engineering judgement |
| I-04 | Stock on the shelf vanishes at a small fixed daily rate | Medium | Engineering judgement |
| I-05 | Slow stock is eventually sold to an anonymous buyer for a fraction of cost | Medium | Engineering judgement |
| I-06 | A style leaves the range when a new one arrives | Low | Engineering judgement |
| I-07 | New styles arrive in collections on a schedule | High | Engineering judgement |
| I-08 | The owner orders one size at a time | High | Engineering judgement |
| I-09 | Refills of a size are capped until the style proves itself | Low | Engineering judgement |
| I-10 | A stock count sets the record exactly right | Medium | Engineering judgement |
| I-11 | Most owners check a few sizes every night | High | Founder input |
| U-01 | A shop buys from a handful to dozens of brands out of a shared pool | Medium | Engineering judgement |
| U-02 | A brand behaves the same toward every shop | Low | Engineering judgement |
| U-03 | Promised lead times run from days to weeks | High | Engineering judgement |
| U-04 | Deliveries are late with a per-brand chance | Medium | Founder input |
| U-05 | Orders may come in two parts, short, or not at all | Medium | Engineering judgement |
| U-06 | A brand can be out of a shoe, and tells the shop until when | Medium | Engineering judgement |
| U-07 | Brands set a smallest order | Medium | Founder input |
| U-08 | Payment terms are net days from the receipt | High | Placeholder |
| U-09 | A brand tightens credit when paid late, and forgives later | Medium | Engineering judgement |
| U-10 | Supplier prices rise once or twice a year | Low | Founder input |
| U-11 | Bills are sometimes wrong and usually corrected | Low | Engineering judgement |
| U-12 | Suppliers never make an offer | High | Engineering judgement |
| U-13 | Freight is a percentage of goods at most shops | Medium | Engineering judgement |
| M-01 | Rent is a share of expected sales | Medium | Founder input |
| M-02 | Staff cost is a share of expected sales | Medium | Founder input |
| M-03 | There are no other operating costs | High | Engineering judgement |
| M-04 | Bills are paid in full on the due day if the money is there | High | Placeholder |
| M-05 | Landlord and staff wait a fixed time, then the shop closes | Medium | Engineering judgement |
| M-06 | Opening cash is a few months of costs | Medium | Engineering judgement |
| M-07 | 40% of shops start with a loan | Low | Engineering judgement |
| M-08 | A bank lends to a shop in trouble about half the time | Medium | Engineering judgement |
| M-09 | Card fees apply to every sale | Low | Engineering judgement |
| M-10 | Sales money is in the bank the instant of the sale | Low | Engineering judgement |
| M-11 | US and Canadian money never mix and there is no exchange rate | Medium | Engineering judgement |
| M-12 | Rent and staff are tuned to what the simulator's own shops sell | Medium | Engineering judgement |
| R-01 | Deliveries are sometimes typed in wrong | Medium | Engineering judgement |
| R-02 | Some days' sales are keyed in the next morning | Low | Engineering judgement |
| R-03 | Sales are sometimes rung as the wrong size or colour | Medium | Engineering judgement |
| R-04 | Pairs go back in the wrong box | Low | Founder input |
| R-05 | Errors are independent of busyness, people and each other | High | Engineering judgement |
| R-06 | The product file is perfect | High | Engineering judgement |
| R-07 | Every return points to its original sale | Medium | Engineering judgement |
| R-08 | A stock level is recorded for every size every day | High | Engineering judgement |
| R-09 | Purchase orders, receipts and bills are all in the system and linked | High | Engineering judgement |
| E-01 | There are no competitors | High | Engineering judgement |
| E-02 | A street can lose its traffic for good, with no stated cause | Medium | Engineering judgement |
| E-03 | There is no economy | Medium | Engineering judgement |
| E-04 | Nothing outside has a name or can be known ahead | Medium | Engineering judgement |
| T-01 | The run starts on Monday 5 January 2026 and lasts 480 days in the audited shape | Medium | Engineering judgement |
| T-02 | Nothing in a shop changes with age except what rules move | Medium | Engineering judgement |
| T-03 | Every random draw is independent unless deliberately shared | High | Engineering judgement |
| T-04 | The same seed gives exactly the same world | Low | Engineering judgement |
| T-05 | Events inside a day happen in a fixed order | Low | Engineering judgement |
| V-01 | True demand is what each person first asked for | Medium | Engineering judgement |
| V-02 | A lost sale is valued at the list price of the first choice | High | Engineering judgement |
| V-03 | Dead stock is anything with no sale in 90 days | Medium | Engineering judgement |
| V-04 | Policies are compared with the same people walking in | Medium | Engineering judgement |
| V-05 | The only policies that can be switched are two simple refill rules | High | Engineering judgement |

## The shop and its products

### S-01. A shop sells either footwear or apparel, never both

| Field | |
| --- | --- |
| 1. What it assumes | A shop sells either footwear or apparel, never both |
| 2. How it works | A coin toss per shop decides the trade |
| 3. Values | 50% footwear, 50% apparel |
| 4. Variation | Between shops only |
| 5. Cause of variation | One random draw per shop |
| 6. Changes over time | Never changes |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/business.py (store draw)` |
| 9. Example | A shoe shop that also sells socks, bags and a rack of jackets is one or the other here |
| 10. What may be unrealistic | Most independents sell a mix; accessories are often 10% to 20% of sales and the best margin |
| 11. Cannot represent | Mixed shops, accessories, care products |
| 12. Decisions affected if wrong | Basket size, margin mix, add-on recommendations |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | What share of your sales is not your main category (socks, insoles, bags, care)? |

### S-02. Apart from the size run, a shoe shop and a clothes shop behave almost the same

| Field | |
| --- | --- |
| 1. What it assumes | Apart from the size run, a shoe shop and a clothes shop behave almost the same |
| 2. How it works | Trade changes the size list and a handful of ranges (back-to-school strength, wrong-box share, next-size share, exchange share, smallest order) |
| 3. Values | 7 shoe sizes, 5 clothes sizes; other differences are range tweaks |
| 4. Variation | Between trades |
| 5. Cause of variation | Fixed by trade |
| 6. Changes over time | Never |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/business.py, world/catalog.py, world/calendar.py` |
| 9. Example | A boutique and a work-boot shop get the same return-rate draw, the same markdown habits, the same supplier lead times |
| 10. What may be unrealistic | Return rates, seasonality, markdown depth and lead times differ strongly between apparel and footwear |
| 11. Cannot represent | Trade-specific economics |
| 12. Decisions affected if wrong | Any model trained on both trades as one population |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | How different is running a shoe shop from running a clothes shop, in returns, markdowns and reordering? |

### S-03. A shop is in one of four places

| Field | |
| --- | --- |
| 1. What it assumes | A shop is in one of four places |
| 2. How it works | Equal chance of US Pacific, US Eastern, Toronto, Vancouver. The place sets time zone, currency, holidays and who shares weather, trend and price mood |
| 3. Values | 4 places, 25% each |
| 4. Variation | Between shops |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Never |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/business.py` |
| 9. Example | A shop in Calgary, Chicago, Miami or Halifax cannot exist |
| 10. What may be unrealistic | No climate, no city size, no neighbourhood type |
| 11. Cannot represent | Mall vs street, tourist town, college town, rural |
| 12. Decisions affected if wrong | Regional seasonality, weather effects, pilot-shop match |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | Where are your pilot shops, and what about their location most shapes their trade? |

### S-04. Opening hours are the same every open day, all year

| Field | |
| --- | --- |
| 1. What it assumes | Opening hours are the same every open day, all year |
| 2. How it works | One opening hour and one closing hour per shop |
| 3. Values | Opens 8, 9, 10 or 11; closes 17 to 21 |
| 4. Variation | Between shops |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Never |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/business.py` |
| 9. Example | A shop open 10 to 6 on a Tuesday in February is open 10 to 6 on the Saturday before Christmas |
| 10. What may be unrealistic | Real shops shorten Sundays, extend December, close early in a dead January |
| 11. Cannot represent | Seasonal or weekday hours, late opening, early closing |
| 12. Decisions affected if wrong | Hourly traffic forecasts, staffing advice |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | Do your hours change by weekday or season, and how often do you open late or close early? |

### S-05. Some shops shut one weekday every week

| Field | |
| --- | --- |
| 1. What it assumes | Some shops shut one weekday every week |
| 2. How it works | With the store calendar on, a share of shops close every Sunday or every Monday |
| 3. Values | 12% Sunday, 8% Monday |
| 4. Variation | Between shops |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Never |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/calendar.py (store calendar)` |
| 9. Example | A downtown shop closed Sundays |
| 10. What may be unrealistic | Plausible. Share unvalidated |
| 11. Cannot represent | Changing the closed day |
| 12. Decisions affected if wrong | Weekly patterns |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | Which day, if any, are you closed, and has that changed? |

### S-06. Shop size is drawn from three bands of weekly visitors

| Field | |
| --- | --- |
| 1. What it assumes | Shop size is drawn from three bands of weekly visitors |
| 2. How it works | Equal chance of small, medium, large; uniform inside the band; then a floor so at least 4 to 6 requests a week are expected |
| 3. Values | 30-149, 150-599, 600-2,400 visits a week |
| 4. Variation | Between shops; baseline measured 13 to 322 visits a day |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Drifts slowly and swings (see T-01) |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/business.py, world/traffic.py` |
| 9. Example | A third of shops get 600 to 2,400 visitors a week |
| 10. What may be unrealistic | A third of independents having 100 to 340 visitors a day looks high for footwear independents; door counts are rarely known |
| 11. Cannot represent | Shops below 30 visits a week |
| 12. Decisions affected if wrong | Scale of everything; the mix of shop sizes a model sees |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | How many people walk into your shop on a normal weekday and a normal Saturday? |

### S-07. Shops are made to sell between about $100k and $5M a year

| Field | |
| --- | --- |
| 1. What it assumes | Shops are made to sell between about $100k and $5M a year |
| 2. How it works | After drawing, a shop outside the limits is drawn again |
| 3. Values | Smallest about $100k-$140k, largest $3M-$5M a year (drawn per run) |
| 4. Variation | Between runs |
| 5. Cause of variation | Random draw of the limits |
| 6. Changes over time | Fixed for a run |
| 7. Support | Founder input (stated in the code or docs) |
| 8. Source | `world/shop_limits.py` |
| 9. Example | store-4 in the baseline sold $4.2M a year with 65 styles |
| 10. What may be unrealistic | The limit goes by planned sales, so finished shops fall outside (store-22: $64k a year); $3M-$5M with one location is a large store, not a typical independent |
| 11. Cannot represent | A realistic size distribution (most independents $300k to $1.5M) |
| 12. Decisions affected if wrong | Population mix; which shops dominate dollar-weighted results |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | What do a small, a typical and a large independent shoe shop sell in a year? |

### S-08. The share of visitors who ask for something is one fixed number per shop

| Field | |
| --- | --- |
| 1. What it assumes | The share of visitors who ask for something is one fixed number per shop |
| 2. How it works | Drawn once; multiplied by range pull and discount lift each day |
| 3. Values | Uniform 5% to 65%; baseline measured 7% to 54% |
| 4. Variation | Between shops |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Fixed (apart from range and discounts) |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/shopper.py (preferences), world/choice.py` |
| 9. Example | store-22: 8 in 100 visitors asked for anything, for ever |
| 10. What may be unrealistic | Conversion is not a constant: it follows staffing, stock, weather, the day of the week and who is on the floor |
| 11. Cannot represent | Conversion that responds to service or staffing |
| 12. Decisions affected if wrong | Traffic-to-sales models, staffing value, any conversion advice |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | Out of 100 people who walk in, how many buy, and what makes that number move? |

### S-09. A shop has one size curve for all its styles

| Field | |
| --- | --- |
| 1. What it assumes | A shop has one size curve for all its styles |
| 2. How it works | Drawn per shop: centre, width and shape (flat, peaked, two-humped); bent a little per style |
| 3. Values | Width 0.65 to 2.2; three shapes each a third; per-style lean 0 to about 0.4 |
| 4. Variation | Between shops; little between styles |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Never |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/shopper.py, world/demand_habits.py (size_lean)` |
| 9. Example | In store-19 one size (9) took 1,015 of 1,151 requests for a style |
| 10. What may be unrealistic | Real curves differ by gender, by last, by brand ('runs small'), by style type |
| 11. Cannot represent | Men's and women's and kids' curves in one shop |
| 12. Decisions affected if wrong | Size-share forecasts, size-run buying advice |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | Does every style in your shop sell in the same size pattern? Where does it differ most? |

### S-10. Shoe sizes are seven whole sizes, 6 to 12; clothes are five

| Field | |
| --- | --- |
| 1. What it assumes | Shoe sizes are seven whole sizes, 6 to 12; clothes are five |
| 2. How it works | A fixed list per trade |
| 3. Values | Footwear '6'..'12'; apparel XS..XL |
| 4. Variation | None |
| 5. Cause of variation | Fixed |
| 6. Changes over time | Never |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/catalog.py` |
| 9. Example | No 8.5, no wide, no size 13, no kids' 3 |
| 10. What may be unrealistic | Half sizes are about half of adult shoe sales; widths matter in comfort and work footwear |
| 11. Cannot represent | Half sizes, widths, kids, extended sizes |
| 12. Decisions affected if wrong | Size-level forecasting and stockout measures (far fewer, far fatter cells than reality) |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | How many distinct sizes does one of your typical styles come in, counting half sizes and widths? |

### S-11. Some sizes of a style are simply not carried

| Field | |
| --- | --- |
| 1. What it assumes | Some sizes of a style are simply not carried |
| 2. How it works | Each size of a style is left out of the range with a chance fixed per shop |
| 3. Values | 0%, 15% or 40% by shop |
| 4. Variation | Between shops |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/catalog.py` |
| 9. Example | A style carried in 7 to 11 only |
| 10. What may be unrealistic | Plausible in kind |
| 11. Cannot represent | Buying end sizes on purpose for a known customer |
| 12. Decisions affected if wrong | Size coverage measures |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | Do you deliberately not carry the end sizes of some styles? |

### S-12. A product is a style, a colour and a size, with a cost, a price and a supplier. Nothing else

| Field | |
| --- | --- |
| 1. What it assumes | A product is a style, a colour and a size, with a cost, a price and a supplier. Nothing else |
| 2. How it works | No category, gender, brand name, season code, material or description |
| 3. Values | 1 to 3 colours per style (4 with catalog habits) |
| 4. Variation | Between styles |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/catalog.py, world/product.py` |
| 9. Example | A winter boot and a sandal are indistinguishable |
| 10. What may be unrealistic | Category is the first thing every retailer and every model uses |
| 11. Cannot represent | Category, gender, brand, season code |
| 12. Decisions affected if wrong | Any feature-based forecasting; weather and season effects; cold-start for new styles |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | What attributes do you use to describe a product in your system? |

### S-13. No two shops carry the same product

| Field | |
| --- | --- |
| 1. What it assumes | No two shops carry the same product |
| 2. How it works | Style ids are local to a shop |
| 3. Values | None, or not applicable |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | By construction |
| 6. Changes over time | Never |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/catalog.py` |
| 9. Example | 'style-13' in one shop has nothing to do with 'style-13' in another |
| 10. What may be unrealistic | Real shops share brands and styles, which is what lets one shop's history inform another's |
| 11. Cannot represent | Cross-shop learning about a product |
| 12. Decisions affected if wrong | Cold-start forecasting, any network effect in Jambo's data |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | How much do your brands and styles overlap with other independents near you? |

### S-14. Unit cost is spread evenly from very cheap to dear

| Field | |
| --- | --- |
| 1. What it assumes | Unit cost is spread evenly from very cheap to dear |
| 2. How it works | Uniform draw per style; catalog habits narrow it per shop |
| 3. Values | $5 to $120 base; baseline average cost of items sold by shop $11 to $95 |
| 4. Variation | Between shops and styles |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Rises with supplier price rises |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/catalog.py, world/catalog_habits.py` |
| 9. Example | store-21 sells shoes that cost it $11 for $20 |
| 10. What may be unrealistic | Independent shoe shops with a $20 average ticket are rare; wholesale costs cluster by segment |
| 11. Cannot represent | Price positioning of a shop (comfort, athletic, fashion, work) |
| 12. Decisions affected if wrong | Margin dollars, value of a lost sale |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | What is your average selling price, and what does a typical pair cost you? |

### S-15. List price is cost times a markup drawn per style

| Field | |
| --- | --- |
| 1. What it assumes | List price is cost times a markup drawn per style |
| 2. How it works | Uniform; catalog habits give each shop its own band and price endings |
| 3. Values | 1.35 to 3.5 times cost; baseline realised margin by shop 34% to 68% |
| 4. Variation | Between shops and styles |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Fixed unless the supplier raises cost |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/catalog.py, world/catalog_habits.py` |
| 9. Example | A $40 cost shoe priced anywhere from $54 to $140 |
| 10. What may be unrealistic | Footwear keystone is about 2 to 2.2 times cost with brand-set suggested prices; 1.35 is below any sustainable markup, 3.5 is private-label territory |
| 11. Cannot represent | Suggested retail prices, minimum advertised prices |
| 12. Decisions affected if wrong | Margin, markdown room, pricing advice |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | What markup do you take, and who decides the price: you or the brand? |

### S-16. A shop starts the run already open, with a full range and stock

| Field | |
| --- | --- |
| 1. What it assumes | A shop starts the run already open, with a full range and stock |
| 2. How it works | Opening stock is 6 to 10 weeks of expected sales, split by the owner's partly wrong belief about sizes |
| 3. Values | Cover 6-10 weeks; size-curve confidence 0.25, 0.5 or 0.75 |
| 4. Variation | Between shops |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Start only |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/catalog.py, assembly.py` |
| 9. Example | Baseline shops held 9 to 63 weeks of stock on average over the run |
| 10. What may be unrealistic | The first 90 days are excluded from scoring for this reason |
| 11. Cannot represent | A shop's real history before Jambo connects |
| 12. Decisions affected if wrong | Any result in the first months |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | None, or not applicable |

### S-17. The owner's opening stock leans toward what will really sell

| Field | |
| --- | --- |
| 1. What it assumes | The owner's opening stock leans toward what will really sell |
| 2. How it works | With informed opening, depth follows a noisy copy of each style's hidden appeal; the noise is the owner's 'eye' |
| 3. Values | Baseline: rank correlation of opening units with later true requests, by style, median 0.375 (range -0.18 to 0.70) |
| 4. Variation | Between shops |
| 5. Cause of variation | The owner's eye, drawn |
| 6. Changes over time | Start only |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `assembly.py (informed_opening), world/catalog_habits.py (eye)` |
| 9. Example | A good buyer starts with more of the right styles |
| 10. What may be unrealistic | Reasonable. But it makes 'how many did the shop start with' a hint about hidden demand that a model can pick up |
| 11. Cannot represent | None, or not applicable |
| 12. Decisions affected if wrong | A forecasting model may learn to read stock depth as a demand signal |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | When you first buy a style, how good is your guess of how it will sell? |

### S-18. 10% to 30% of shops in a run are newly opened

| Field | |
| --- | --- |
| 1. What it assumes | 10% to 30% of shops in a run are newly opened |
| 2. How it works | Their shoppers build up over time |
| 3. Values | 30% to 100% of shoppers at first; all after 90 to 540 days |
| 4. Variation | Between shops |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Yes, by design |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/new_openings.py` |
| 9. Example | A new shop at 40% of its eventual traffic |
| 10. What may be unrealistic | Plausible in kind; shares unvalidated |
| 11. Cannot represent | Grand-opening spikes; a new shop that never catches on |
| 12. Decisions affected if wrong | Growth patterns in training data |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | How long did it take your shop to reach steady trade? |

## Customers and demand

### D-01. Visitors arrive at random moments, independently of each other

| Field | |
| --- | --- |
| 1. What it assumes | Visitors arrive at random moments, independently of each other |
| 2. How it works | Poisson draw per hour from the day's expected number |
| 3. Values | Poisson |
| 4. Variation | Hour to hour |
| 5. Cause of variation | Chance |
| 6. Changes over time | No |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `demand/arrivals.py` |
| 9. Example | Nobody arrives as a family or a group |
| 10. What may be unrealistic | People shop in pairs and groups; arrivals bunch |
| 11. Cannot represent | Groups, queues at opening |
| 12. Decisions affected if wrong | Hourly peaks; basket size |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | How often do customers come in groups, and does a group buy more? |

### D-02. Each day gets its own random luck on top of the pattern

| Field | |
| --- | --- |
| 1. What it assumes | Each day gets its own random luck on top of the pattern |
| 2. How it works | By shop: none, a gamma factor, or 'nobody comes today' |
| 3. Values | Gamma shape 1, 4 or 16; empty-day chance 2% to 20% |
| 4. Variation | Between shops and days |
| 5. Cause of variation | Random draw |
| 6. Changes over time | No |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/traffic.py (counts rule)` |
| 9. Example | Baseline: leftover variance of daily visits is 2 to 196 times pure chance |
| 10. What may be unrealistic | A shape of 1 means a day is as likely to be near zero as double; real daily traffic is steadier |
| 11. Cannot represent | None, or not applicable |
| 12. Decisions affected if wrong | Daily forecast accuracy looks worse here than in reality; safety stock sized for too much noise |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | On two ordinary Tuesdays in the same month, how different can the number of customers be? |

### D-03. The time-of-day pattern is one fixed bell curve per weekday

| Field | |
| --- | --- |
| 1. What it assumes | The time-of-day pattern is one fixed bell curve per weekday |
| 2. How it works | Peak position and width drawn per shop and weekday; flat in 15% of shops |
| 3. Values | Peak at 10% to 90% of the day; width 8% to 32% |
| 4. Variation | Between shops and weekdays |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Never |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/traffic.py` |
| 9. Example | A shop whose Monday peak is at 9:30am for ever |
| 10. What may be unrealistic | Real days have two humps (lunch, after work); the shape shifts with season and school terms |
| 11. Cannot represent | Double peaks, seasonal shift |
| 12. Decisions affected if wrong | Hourly traffic forecasting for staffing |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | When in the day are you busiest, and is it the same in summer and winter? |

### D-04. Weekends are quieter in some shops and up to three times busier in others

| Field | |
| --- | --- |
| 1. What it assumes | Weekends are quieter in some shops and up to three times busier in others |
| 2. How it works | A weekend factor plus seven weekday factors |
| 3. Values | Weekend x1, x0.4-0.95 or x1.1-3.0 |
| 4. Variation | Between shops |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Never |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/business.py, world/traffic.py` |
| 9. Example | A downtown shop that is dead on Saturdays |
| 10. What may be unrealistic | Plausible |
| 11. Cannot represent | Paydays, month-ends |
| 12. Decisions affected if wrong | Weekly pattern |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | How do your weekdays compare with Saturday and Sunday? |

### D-05. A shop's year follows at most one smooth wave

| Field | |
| --- | --- |
| 1. What it assumes | A shop's year follows at most one smooth wave |
| 2. How it works | None, additive or multiplicative cosine |
| 3. Values | Amplitude 0.10 to 0.65 |
| 4. Variation | Between shops |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Repeats yearly |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/traffic.py` |
| 9. Example | A shop 60% busier in July than January |
| 10. What may be unrealistic | Real years have several peaks (spring, back to school, holiday) |
| 11. Cannot represent | Multi-peak years |
| 12. Decisions affected if wrong | Seasonal forecasting |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | Draw your year: which months are high and which are low? |

### D-06. Five retail seasons exist

| Field | |
| --- | --- |
| 1. What it assumes | Five retail seasons exist |
| 2. How it works | Christmas run-up, Black Friday, Boxing week, back to school, quiet winter; 80% of shops feel each |
| 3. Values | Christmas x1-4.5 over 24-47 days; Black Friday x1-5 (US), x1-3 (Canada); Boxing week x1-2.5 (US), x1-5 (Canada); back to school x1-2.5 shoes, x1-1.8 clothes; quiet winter x0.5-1 |
| 4. Variation | Between shops |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Repeats yearly |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/calendar.py` |
| 9. Example | A shop with Christmas at 4.5 times normal traffic |
| 10. What may be unrealistic | No Easter, Mother's Day, Father's Day, prom, wedding, graduation, tax refunds |
| 11. Cannot represent | Other seasons; seasons that differ by product |
| 12. Decisions affected if wrong | Seasonal forecasting, pre-season buying |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | Which weeks of the year matter most to you, in order? |

### D-07. Weather is one number per time zone per three days

| Field | |
| --- | --- |
| 1. What it assumes | Weather is one number per time zone per three days |
| 2. How it works | Uniform -1 to 1, no relation to the season; scales visits by the shop's reach |
| 3. Values | Reach -0.5 to 0.9 |
| 4. Variation | Between shops; shared within a time zone |
| 5. Cause of variation | Random draw |
| 6. Changes over time | No |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/environment.py` |
| 9. Example | Good 'weather' is as likely in January as in July |
| 10. What may be unrealistic | Weather has seasons and forecasts; its main effect is on product mix |
| 11. Cannot represent | Temperature, rain, snow; product effects |
| 12. Decisions affected if wrong | Weather-aware forecasting, boot and sandal timing |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | What does a cold snap, a heat wave or a week of rain do to what you sell? |

### D-08. Now and then a day has wildly more or fewer visitors for no reason

| Field | |
| --- | --- |
| 1. What it assumes | Now and then a day has wildly more or fewer visitors for no reason |
| 2. How it works | A 'shock' multiplier on visits |
| 3. Values | Chance 0% to 6% a day; x0.05 to x8 |
| 4. Variation | Between shops |
| 5. Cause of variation | Random draw |
| 6. Changes over time | No |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/demand_habits.py` |
| 9. Example | store-11: 2,015 visitors on a Thursday in May against a usual 243 |
| 10. What may be unrealistic | Real spikes have causes the owner knows ahead |
| 11. Cannot represent | Known events |
| 12. Decisions affected if wrong | Peak staffing, safety stock, outlier handling |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | What causes your biggest unexpected days, and did you know they were coming? |

### D-09. Traffic drifts and swings on its own

| Field | |
| --- | --- |
| 1. What it assumes | Traffic drifts and swings on its own |
| 2. How it works | A slow drift and shorter swings multiply visits |
| 3. Values | Drift turns every 250-500 days, up to about x2; swings every 14-42 days |
| 4. Variation | Between shops |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Yes |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/environment.py (momentum)` |
| 9. Example | A shop that doubles its traffic over two years for no reason |
| 10. What may be unrealistic | A doubling with no cause is rare |
| 11. Cannot represent | Drift with a cause (new anchor store, new owner) |
| 12. Decisions affected if wrong | Trend extrapolation |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | Has your footfall changed a lot over the last three years, and why? |

### D-10. How many visitors ask does not depend on today's fashion, fads or seasons

| Field | |
| --- | --- |
| 1. What it assumes | How many visitors ask does not depend on today's fashion, fads or seasons |
| 2. How it works | The chance of asking uses each style's lifelong appeal, not today's weight |
| 3. Values | See D4 in document 04 |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/lifecycle.py (range_appeal), world/choice.py` |
| 9. Example | A viral shoe brings nobody new and no extra askers |
| 10. What may be unrealistic | Hot products pull people in |
| 11. Cannot represent | Destination products |
| 12. Decisions affected if wrong | Demand uplift from good buying; value of chasing a trend |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | When you have the shoe everyone wants, do more people come in, or do the same people buy it? |

### D-11. A better range makes more visitors ask, with diminishing effect

| Field | |
| --- | --- |
| 1. What it assumes | A better range makes more visitors ask, with diminishing effect |
| 2. How it works | Chance of asking x pull, where pull compares the appeal on offer today with the opening range |
| 3. Values | Range pull strength 0 to 0.6 by shop; dropping the best half of styles cost 14% to 78% of requests in 8 shops |
| 4. Variation | Between shops |
| 5. Cause of variation | Random draw |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/choice.py (_pull), world/demand_habits.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | It goes by what is listed, never by what is in stock |
| 11. Cannot represent | Stock presence affecting browsing |
| 12. Decisions affected if wrong | Range-width advice |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | If you cut your range by a third, what would happen to sales? |

### D-12. The tag price has no effect on whether a visitor asks

| Field | |
| --- | --- |
| 1. What it assumes | The tag price has no effect on whether a visitor asks |
| 2. How it works | Price does not enter the chance of asking; price mood only moves choices between styles |
| 3. Values | Zero effect (D1: identical to 4 decimals at x3 and ÷3) |
| 4. Variation | None |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | Never |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/choice.py` |
| 9. Example | Tripling every price loses no customer |
| 10. What may be unrealistic | Price is the most basic driver of demand |
| 11. Cannot represent | Price elasticity of any kind |
| 12. Decisions affected if wrong | Pricing advice, margin optimisation, markdown evaluation, inflation |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | If you raised every price 10% tomorrow, what would happen to units sold? |

### D-13. Half of shops' shoppers ignore discounts entirely

| Field | |
| --- | --- |
| 1. What it assumes | Half of shops' shoppers ignore discounts entirely |
| 2. How it works | Markdown response is zero in a share of shops; others respond in proportion to the discount |
| 3. Values | Sensitivity 0 in half, else 0.2 to 4 (extra demand = sensitivity x fraction off); with store product rules 37.5% respond by default |
| 4. Variation | Between shops |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/shopper.py, world/markdown.py` |
| 9. Example | D2: a 30% sale changed nothing in 2 of 8 shops and added 89% in one |
| 10. What may be unrealistic | No real shop has shoppers who ignore a 50% off sign |
| 11. Cannot represent | None, or not applicable |
| 12. Decisions affected if wrong | Markdown recommendations (the right answer differs wildly by a hidden shop trait) |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | What does 20% off do to the rate of sale of a slow style? And 40%? |

### D-14. A discount converts more of the same visitors; it never brings new ones

| Field | |
| --- | --- |
| 1. What it assumes | A discount converts more of the same visitors; it never brings new ones |
| 2. How it works | The lift applies to the chance of asking |
| 3. Values | None, or not applicable |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/choice.py (_lift)` |
| 9. Example | A sale sign in the window draws nobody from the street |
| 10. What may be unrealistic | Promotions create footfall |
| 11. Cannot represent | Promotional traffic, advertising |
| 12. Decisions affected if wrong | Promotion planning; campaign value |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | When you run a sale, do more people come in, or do the people who come buy more? |

### D-15. There are five kinds of shopper

| Field | |
| --- | --- |
| 1. What it assumes | There are five kinds of shopper |
| 2. How it works | Usual, easy (takes anything near), exact (only the one), bargain (reacts to discounts), returner |
| 3. Values | Mix drawn per shop; baseline 67% usual, 13% easy, 9% returner, 8% exact, 4% bargain; five shops 100% usual |
| 4. Variation | Between shops |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/shopper_types.py, assembly.py (_shoppers)` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Kinds are about behaviour at the shelf only: no age, sex, purpose or budget |
| 11. Cannot represent | Customer segments a retailer would name |
| 12. Decisions affected if wrong | Substitution estimates |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | What kinds of customer do you have, in your own words? |

### D-16. Nobody is a regular

| Field | |
| --- | --- |
| 1. What it assumes | Nobody is a regular |
| 2. How it works | Every visitor is a new draw keyed by shop, date and visit number |
| 3. Values | None, or not applicable |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `assembly.py (WorldDemand)` |
| 9. Example | The woman who buys four pairs a year does not exist |
| 10. What may be unrealistic | Repeat customers are the core of an independent's trade |
| 11. Cannot represent | Loyalty, customer lifetime, clienteling |
| 12. Decisions affected if wrong | Any customer-level feature; the 'remember every customer' part of the product |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | What share of your sales comes from customers you know by name? |

### D-17. A missed shopper may make others stay away, for a while

| Field | |
| --- | --- |
| 1. What it assumes | A missed shopper may make others stay away, for a while |
| 2. How it works | A share of visitors, in proportion to the share recently disappointed, is removed, fading with a half-life |
| 3. Values | Strength 0 in half of shops (16 of 32 in the baseline), else up to about 1; half-life 15 to 90 days; biggest baseline loss 21% of visits |
| 4. Variation | Between shops |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Fades |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/lost_shoppers.py` |
| 9. Example | store-18 lost a fifth of its visits this way |
| 10. What may be unrealistic | One-sided: good service can only avoid loss |
| 11. Cannot represent | Reputation growth |
| 12. Decisions affected if wrong | Value of availability (zero in half the shops, large in others) |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | If you are out of what people want for a month, what happens to footfall afterwards? |

### D-18. A shopper has at most three second choices, in the same size

| Field | |
| --- | --- |
| 1. What it assumes | A shopper has at most three second choices, in the same size |
| 2. How it works | Alternatives are drawn from the same size's menu |
| 3. Values | Up to 3 (4 in some kinds); baseline: 58% of requests had no alternative at all |
| 4. Variation | Between shoppers |
| 5. Cause of variation | Shopper kind |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/shopper.py, world/choice.py` |
| 9. Example | 'I'll take the black instead' |
| 10. What may be unrealistic | Second choices are shaped by the salesperson, and may be another size, brand or category |
| 11. Cannot represent | Staff-led substitution |
| 12. Decisions affected if wrong | Lost-sale and substitution estimates |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | When you are out of a size, how often does the customer leave with something else? |

### D-19. In half of shops nobody ever takes a substitute (base rule); with shopper kinds the share varies

| Field | |
| --- | --- |
| 1. What it assumes | In half of shops nobody ever takes a substitute (base rule); with shopper kinds the share varies |
| 2. How it works | Substitution chance per shop |
| 3. Values | Base: 0 in half of shops, else 10% to 95%. Baseline: substitutes were 1% to 21% of requests by shop |
| 4. Variation | Between shops |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/shopper.py, world/shopper_types.py` |
| 9. Example | store-1000029: 1% took a substitute |
| 10. What may be unrealistic | A shop where 1 in 100 accepts an alternative is implausible with any salesperson present |
| 11. Cannot represent | None, or not applicable |
| 12. Decisions affected if wrong | Lost-sale estimation |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | Same as D-18 |

### D-20. Some shoppers take the next size up or down

| Field | |
| --- | --- |
| 1. What it assumes | Some shoppers take the next size up or down |
| 2. How it works | A share accepts a neighbouring size |
| 3. Values | Takes it: about 30% in the shop read; up rather than down about 68% |
| 4. Variation | Between shops |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `assembly.py (WorldFits), next_size setting` |
| 9. Example | A 9 buyer takes a 9.5... but there are no half sizes, so a 9 buyer takes a 10 |
| 10. What may be unrealistic | A full size is a large jump in shoes |
| 11. Cannot represent | Half-size substitution |
| 12. Decisions affected if wrong | Size-level demand estimates |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | How often does a customer go up or down a size when theirs is missing? |

### D-21. Some shoppers come back for a missing size, and some wait for a markdown

| Field | |
| --- | --- |
| 1. What it assumes | Some shoppers come back for a missing size, and some wait for a markdown |
| 2. How it works | Two separate mechanisms. comes_again: a share of those who left with nothing look in again, and in some shops the shop takes a name and calls when a box brings the size (the list is hidden from the owner and the records). patient_shoppers: a share of full-price askers go home and wait for a markdown, more of them the more of the shop was marked down lately |
| 3. Values | comes_again: none in 1/3 of shops; in the rest 0-60% of the let-down, gap up to 3-21 days, wanted for 7-60 days, up to 1-3 tries; half of those shops take no names, the rest 0-80%; a called shopper comes within 4 days. patient_shoppers: none in 1/3 of shops; in the rest strength 0-0.5, memory half-life 14-90 days, waits up to 14-120 days, needs 5-30% off, 5-50% notice a markdown each day. Baseline: 12,355 waiting shoppers |
| 4. Variation | Between shops |
| 5. Cause of variation | Random draw |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/comes_again.py, world/patient_shoppers.py, assembly.py (WorldPatience)` |
| 9. Example | A shopper is told the 9 is gone, leaves a name, and is called when the box arrives; another sees half the shop on sale and decides to wait for her shoe to come down too |
| 10. What may be unrealistic | Plausible in kind. The name list never reaches the owner, so nobody orders because of it |
| 11. Cannot represent | Special orders with a deposit; an order placed for one customer; waiting for a known sale date |
| 12. Decisions affected if wrong | Lost-sale estimates; markdown evaluation (waiting shoppers are why discounting costs full-price sales here) |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | How often does a customer say 'call me when it comes in', do you order because of it, and do they come back? |

### D-22. A shopper may not find a style that is not on the wall

| Field | |
| --- | --- |
| 1. What it assumes | A shopper may not find a style that is not on the wall |
| 2. How it works | A style that has been out is 'found' with a chance that recovers over time |
| 3. Values | Finds 97%; by name 61%; half-life about 110 days (one shop read) |
| 4. Variation | Between shops |
| 5. Cause of variation | Random draw |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `assembly.py (WorldWall), on_the_wall` |
| 9. Example | 39,331 baseline requests were for something else because the wanted style was not on the wall |
| 10. What may be unrealistic | Good idea. Staff would mention it |
| 11. Cannot represent | None, or not applicable |
| 12. Decisions affected if wrong | Demand measurement after a stockout |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | None, or not applicable |

### D-23. A shopper asks for one item, sometimes two or three

| Field | |
| --- | --- |
| 1. What it assumes | A shopper asks for one item, sometimes two or three |
| 2. How it works | A second basket item is drawn from the shopper's own size |
| 3. Values | Baseline: 81% of asking visits one item, 18% two, 1.4% three or more |
| 4. Variation | Between shops |
| 5. Cause of variation | Basket rule, drawn |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `assembly.py (WorldDemand, baskets)` |
| 9. Example | Two pairs of shoes in the same size |
| 10. What may be unrealistic | The usual second item is socks, insoles or polish |
| 11. Cannot represent | Accessories, add-ons, a family buying three sizes |
| 12. Decisions affected if wrong | Basket and add-on recommendations |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | What does a typical basket look like? How often is there a second item, and what is it? |

### D-24. Every sale is one unit at the tag price

| Field | |
| --- | --- |
| 1. What it assumes | Every sale is one unit at the tag price |
| 2. How it works | The till sells exactly one unit per line at today's price |
| 3. Values | Units always 1 (615,472 of 615,472 baseline lines) |
| 4. Variation | None |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `inventory/checkout.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | No multi-buy offers, no price overrides |
| 11. Cannot represent | Bundles, BOGO, staff discount, haggling |
| 12. Decisions affected if wrong | Promotion design |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | How often is the price at the till different from the tag? |

### D-25. The return rate is one number per shop, anywhere from none to 40%

| Field | |
| --- | --- |
| 1. What it assumes | The return rate is one number per shop, anywhere from none to 40% |
| 2. How it works | Each sale is returned with the shop's chance |
| 3. Values | Uniform 0% to 40%; baseline by shop 0% to 36%, overall 18% |
| 4. Variation | Between shops |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/shopper.py` |
| 9. Example | store-3000023 took back 35% of $220 shoes |
| 10. What may be unrealistic | In-store footwear returns are far lower than online; 30% and more is an online figure |
| 11. Cannot represent | Returns by product, fit, season, gift |
| 12. Decisions affected if wrong | Net demand, stock, cash, the demand label |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | Out of 100 pairs you sell, how many come back? Does it differ by type of shoe or time of year? |

### D-26. Returns come back within days to weeks

| Field | |
| --- | --- |
| 1. What it assumes | Returns come back within days to weeks |
| 2. How it works | Delay drawn per return |
| 3. Values | Most within 14 to 45 days by shop; up to 15% later; none after 120; baseline median 8 days |
| 4. Variation | Between shops |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/demand_habits.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Plausible |
| 11. Cannot represent | Post-Christmas return wave |
| 12. Decisions affected if wrong | Stock and cash timing |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | How long after a sale do returns typically come? |

### D-27. Most returned items go back on the shelf

| Field | |
| --- | --- |
| 1. What it assumes | Most returned items go back on the shelf |
| 2. How it works | A share is sellable again |
| 3. Values | 50% to 100% by shop; baseline 72% (14% worn, 14% damaged) |
| 4. Variation | Between shops |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/demand_habits.py (sellable_share)` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | 28% of returns unsellable is high for a shop that inspects returns |
| 11. Cannot represent | Return to vendor for defects |
| 12. Decisions affected if wrong | Shrink, margin |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | What share of returns can you put straight back on the shelf? |

### D-28. A style's popularity is fixed for life and very unequal

| Field | |
| --- | --- |
| 1. What it assumes | A style's popularity is fixed for life and very unequal |
| 2. How it works | Lognormal appeal per style |
| 3. Values | Spread 0.4 to 1.8 by shop, clipped 0.05 to 15; baseline: the top half of styles held 86% to 91% of first choices |
| 4. Variation | Between shops and styles |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Stage changes; appeal does not |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/product.py, world/lifecycle.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Plausible shape (a few styles carry the shop) |
| 11. Cannot represent | A style that is rediscovered |
| 12. Decisions affected if wrong | Forecasting, range advice |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | What share of sales do your top ten styles make? |

### D-29. Styles follow one of four life shapes

| Field | |
| --- | --- |
| 1. What it assumes | Styles follow one of four life shapes |
| 2. How it works | Basic (flat), fad, slow start, seasonal |
| 3. Values | Fad starts 1.2 to 6 times higher and halves every 7 to 90 days |
| 4. Variation | Between styles |
| 5. Cause of variation | Random draw |
| 6. Changes over time | By design |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/lifecycle.py` |
| 9. Example | A fad that halves every week |
| 10. What may be unrealistic | Fads that halve weekly are rare in independent footwear |
| 11. Cannot represent | Carry-over styles that sell for a decade |
| 12. Decisions affected if wrong | New-style forecasting, markdown timing |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | How long does a typical style sell for? What does a fad look like in your shop? |

### D-30. A seasonal style's season starts on its own random date

| Field | |
| --- | --- |
| 1. What it assumes | A seasonal style's season starts on its own random date |
| 2. How it works | A random day of the year per style (or around its own random peak) |
| 3. Values | Any day 1 to 365; season 90 to 210 days; baseline: starts spread evenly over all 12 months |
| 4. Variation | Between styles |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Repeats yearly |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/core_styles.py (season_begins)` |
| 9. Example | A style in season from July to November |
| 10. What may be unrealistic | The trade has two seasons with shared dates |
| 11. Cannot represent | Spring-summer and fall-winter |
| 12. Decisions affected if wrong | Seasonal forecasting, pre-season buying, clearance timing |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | When do your seasons start and end, and how much of the floor changes? |

### D-31. Fashion trends are short and shared across a time zone

| Field | |
| --- | --- |
| 1. What it assumes | Fashion trends are short and shared across a time zone |
| 2. How it works | One of eight hidden style groups is lifted or pressed |
| 3. Values | Lasts 7 to 42 days; x1.5 to x8 or the inverse; half the time none; half of shops feel none |
| 4. Variation | Between time zones and shops |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Yes |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/environment.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Trends last seasons or years, and are visible (a named style) |
| 11. Cannot represent | Named, lasting trends |
| 12. Decisions affected if wrong | Trend detection |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | How long does a trend last in your shop, and how do you hear about it? |

### D-32. A 'price mood' moves shoppers between cheaper and dearer styles

| Field | |
| --- | --- |
| 1. What it assumes | A 'price mood' moves shoppers between cheaper and dearer styles |
| 2. How it works | Per time zone, a pressure on the price term of each style's weight |
| 3. Values | Lasts 45 to 180 days |
| 4. Variation | Between time zones |
| 5. Cause of variation | Random draw |
| 6. Changes over time | Yes |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/environment.py, world/lifecycle.py (weight)` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | It never changes how many buy |
| 11. Cannot represent | Trading down in a downturn reducing units |
| 12. Decisions affected if wrong | Mix forecasting |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | In a tight year, do customers buy cheaper shoes, fewer shoes, or both? |

## The owner and the staff

### O-01. The owner reviews every size of every style, every evening

| Field | |
| --- | --- |
| 1. What it assumes | The owner reviews every size of every style, every evening |
| 2. How it works | The evening routine builds a line for every known variant |
| 3. Values | All variants, 365 evenings a year; owner habit 'review every 1 to 21 days' decides whether an order may follow, and 0% to 40% of reviews are skipped |
| 4. Variation | Between owners |
| 5. Cause of variation | Drawn habits |
| 6. Changes over time | Never |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `assembly_back_office.py (evening, _review, _line)` |
| 9. Example | store-30: about 6,000 sizes judged each night |
| 10. What may be unrealistic | No owner looks at everything daily; attention is the scarcest thing in a small shop |
| 11. Cannot represent | Neglect, attention limits, 'I haven't looked at that wall in a month' |
| 12. Decisions affected if wrong | The value of Jambo's daily list (understated: the baseline owner already misses nothing) |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | How often do you actually look at what needs reordering, and how many items do you get through? |

### O-02. The owner can only see sales and stock records, never a request

| Field | |
| --- | --- |
| 1. What it assumes | The owner can only see sales and stock records, never a request |
| 2. How it works | The owner's inputs per size hold no count of people who asked |
| 3. Values | None, or not applicable |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `assembly_back_office.py (_line)` |
| 9. Example | store-19: 575 people asked for a size during 267 empty days; the owner did not reorder for 11 months |
| 10. What may be unrealistic | Staff hear 'do you have it in a 9?' all day; it drives reorders |
| 11. Cannot represent | Requests reaching the owner by ear |
| 12. Decisions affected if wrong | Baseline owner is deafer than a real one, which flatters any AI that sees requests or corrects for empty shelves |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | When customers keep asking for something you are out of, how does that reach you, and what do you do? |

### O-03. The owner knows how many of the last 28 days each size was in stock

| Field | |
| --- | --- |
| 1. What it assumes | The owner knows how many of the last 28 days each size was in stock |
| 2. How it works | From a perfect daily history of the stock record |
| 3. Values | Exact |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `assembly_back_office.py (_in_stock_days), stock_aware_buying` |
| 9. Example | 'In stock 9 of the last 28 days, so the true rate is three times what sold' |
| 10. What may be unrealistic | Few owners have or use this; most systems do not keep it |
| 11. Cannot represent | None, or not applicable |
| 12. Decisions affected if wrong | The baseline owner already corrects for stockouts, shrinking the gain an AI can show |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | Can your system tell you on which days a size was out of stock last month? |

### O-04. How much to order follows a formula

| Field | |
| --- | --- |
| 1. What it assumes | How much to order follows a formula |
| 2. How it works | Recent sales rate x (promised wait x cover) + a safety margin - stock - on order, rounded to the pack |
| 3. Values | Look-back 14 to 56 days; cover 100% to 170% of the wait; safety 0 to 2.6 x square root of the target |
| 4. Variation | Between owners |
| 5. Cause of variation | Drawn habits |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/buying.py, world/habits.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | A tidy reorder-point rule; real buying is lumpier and driven by reps, deals, minimums and gut |
| 11. Cannot represent | Judgment, deals, hunches |
| 12. Decisions affected if wrong | Replenishment baselines |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | Walk me through how you decided the last three reorders. |

### O-05. Three owners in four bend the formula a little

| Field | |
| --- | --- |
| 1. What it assumes | Three owners in four bend the formula a little |
| 2. How it works | They change a share of orders by a pack or to a liked number; some doubt slow items for weeks |
| 3. Values | 25% never; others change 0% to 50% of orders; liked numbers 5, 6, 10, 12; doubt 0% to 30% of slow items for 14 to 90 days |
| 4. Variation | Between owners |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/habits.py` |
| 9. Example | Ordering 6 when the sum said 4 |
| 10. What may be unrealistic | Good idea; size of effect unvalidated |
| 11. Cannot represent | None, or not applicable |
| 12. Decisions affected if wrong | Noise in the order history |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | Do you round orders to favourite quantities? |

### O-06. The owner keeps a fixed share of cash back from buying

| Field | |
| --- | --- |
| 1. What it assumes | The owner keeps a fixed share of cash back from buying |
| 2. How it works | A buffer share of the bank balance is never spent on stock |
| 3. Values | 0% to 40% |
| 4. Variation | Between owners |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/habits.py (cash_buffer_bps)` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Owners' buffers move with the season and their nerves |
| 11. Cannot represent | A buffer that changes |
| 12. Decisions affected if wrong | Cash-constrained buying |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | How much cash do you insist on keeping before you will order? |

### O-07. The owner marks down after a fixed number of days without a sale

| Field | |
| --- | --- |
| 1. What it assumes | The owner marks down after a fixed number of days without a sale |
| 2. How it works | Then by a fixed depth, in steps; some items are exempt |
| 3. Values | After 20 to 180 days; depth 5% to 70%; 0% to 50% of items never marked; next step after about 50 days |
| 4. Variation | Between owners |
| 5. Cause of variation | Drawn; a 'careful' owner leans earlier |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/merchant.py, world/markdown_steps.py, world/habits.py` |
| 9. Example | Baseline: 19% of sale lines were discounted; by shop 3% to 63% |
| 10. What may be unrealistic | Real markdowns follow the season calendar (January and July), not a per-item timer |
| 11. Cannot represent | Season-end clearance events |
| 12. Decisions affected if wrong | Markdown recommendations; deadstock |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | What makes you mark something down: time on the shelf, the season ending, or needing cash? |

### O-08. The owner accepts every markdown the rule proposes

| Field | |
| --- | --- |
| 1. What it assumes | The owner accepts every markdown the rule proposes |
| 2. How it works | No refusal |
| 3. Values | 100% |
| 4. Variation | None |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Placeholder (marked INTERIM in the code) |
| 8. Source | `assembly_back_office.py line 2188 ('INTERIM: the owner accepts every markdown')` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Owners resist markdowns (brand rules, pride, hope) |
| 11. Cannot represent | An owner who refuses to discount |
| 12. Decisions affected if wrong | Markdown evaluation |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | How often do you decide not to mark down something that 'should' be? |

### O-09. The owner sometimes runs a short offer

| Field | |
| --- | --- |
| 1. What it assumes | The owner sometimes runs a short offer |
| 2. How it works | Considered every few weeks |
| 3. Values | Every 14 to 56 days; depth 5% to 60% |
| 4. Variation | Between owners |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/merchant.py, assembly_back_office.py (_maybe_start_a_campaign, INTERIM)` |
| 9. Example | store-30 changed 4,200 tags twice in three days |
| 10. What may be unrealistic | Campaigns have reasons (holiday, clearing, competitor) and cost effort |
| 11. Cannot represent | Advertising the offer; effort of re-tagging |
| 12. Decisions affected if wrong | Promotion evaluation |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | How many sales events do you run a year, and why then? |

### O-10. Owner habits never change during a run

| Field | |
| --- | --- |
| 1. What it assumes | Owner habits never change during a run |
| 2. How it works | All habits are drawn once |
| 3. Values | Fixed |
| 4. Variation | Between owners |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | Never |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/habits.py, world/owner_types.py` |
| 9. Example | The same look-back in a boom and a crisis |
| 10. What may be unrealistic | People adapt, learn, tire |
| 11. Cannot represent | Learning, fatigue, a change of manager |
| 12. Decisions affected if wrong | Long-run evaluation of advice; 'the owner got better because of Jambo' cannot happen |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | How has the way you buy changed over the last five years? |

### O-11. One hidden 'careful' trait leans several habits the same way

| Field | |
| --- | --- |
| 1. What it assumes | One hidden 'careful' trait leans several habits the same way |
| 2. How it works | A shared number shifts markdown timing, cover, review frequency |
| 3. Values | Correlation between two leaning habits about 0.25 |
| 4. Variation | Between owners |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/owner_types.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Reasonable |
| 11. Cannot represent | Other traits (optimism, taste, fear of missing out) |
| 12. Decisions affected if wrong | Clustering owners |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | None, or not applicable |

### O-12. The owner orders ahead for seasons and core styles differently

| Field | |
| --- | --- |
| 1. What it assumes | The owner orders ahead for seasons and core styles differently |
| 2. How it works | Core styles are refilled all year; seasonal ones mostly bought once, before their season; 30% to 40% of seasonal hits are reordered |
| 3. Values | 10% to 80% of styles core (likeliest about 35-40%); owner mistakes one for the other about 12% to 17% of the time in the shops read |
| 4. Variation | Between owners |
| 5. Cause of variation | Drawn; founder's numbers |
| 6. Changes over time | Fixed |
| 7. Support | Founder input (stated in the code or docs) |
| 8. Source | `world/core_styles.py (quotes Ishnoor)` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | The split is a founder's own estimate. The owner's mistake is permanent and blind (store-19) |
| 11. Cannot represent | Reclassifying a style when customers keep asking |
| 12. Decisions affected if wrong | Replenishment vs pre-season advice |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | How many of your styles do you reorder in season, and how do you decide which? |

### O-13. The owner remembers how a style did last season, imperfectly

| Field | |
| --- | --- |
| 1. What it assumes | The owner remembers how a style did last season, imperfectly |
| 2. How it works | A noisy copy of last season's sales |
| 3. Values | Memory 'remembers' about 0.7 to 0.85 in shops read |
| 4. Variation | Between owners |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Updated each season |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `assembly_back_office.py (_remember_last_season)` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Reasonable |
| 11. Cannot represent | Notes, a buying diary |
| 12. Decisions affected if wrong | Pre-season buying baseline |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | None, or not applicable |

### O-14. The owner cancels a late order after a fixed wait

| Field | |
| --- | --- |
| 1. What it assumes | The owner cancels a late order after a fixed wait |
| 2. How it works | Per owner |
| 3. Values | 7 to 90 days; a third never cancel |
| 4. Variation | Between owners |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/late_orders.py` |
| 9. Example | store-0's owner: 33 days |
| 10. What may be unrealistic | Cancelling depends on the season and the brand relationship |
| 11. Cannot represent | Negotiated delays |
| 12. Decisions affected if wrong | Supplier-problem handling |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | When an order is late, what do you do and when? |

### O-15. In trouble, the owner follows a ladder of rescue efforts

| Field | |
| --- | --- |
| 1. What it assumes | In trouble, the owner follows a ladder of rescue efforts |
| 2. How it works | Looks at the bank every few weeks; starts 1 or 2 quick efforts and up to 3 hard ones |
| 3. Values | Quick: cut own pay, loan, sale 15% to 35% off for 3 to 14 days. Hard: freeze buying, clear at 30% to 70% off, narrow range 10% to 30%, lighter season buy, ask for time, win back. 20% close on purpose after 182 days |
| 4. Variation | Between owners |
| 5. Cause of variation | Drawn |
| 6. Changes over time | By state |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/rescues.py` |
| 9. Example | Baseline: 16 of 32 shops began an effort; store-17 ran six sales |
| 10. What may be unrealistic | A tidy menu; real owners also borrow from family, sell personal assets, sublet, cut hours for real |
| 11. Cannot represent | Family money, selling the shop, changing the concept |
| 12. Decisions affected if wrong | Cash-crisis advice; evaluation in distressed shops |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | Tell me about the tightest month you ever had. What did you do, in what order? |

### O-16. The owner never takes a day off

| Field | |
| --- | --- |
| 1. What it assumes | The owner never takes a day off |
| 2. How it works | Every evening runs |
| 3. Values | 365 a year |
| 4. Variation | None |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `core/store_run.py (day loop)` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Owners are absent for holidays, shows, illness |
| 11. Cannot represent | Absence; a manager with different habits |
| 12. Decisions affected if wrong | Any 'while you were away' value |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | When you are away for two weeks, who orders, and what goes wrong? |

### O-17. The owner's pay follows one of three styles

| Field | |
| --- | --- |
| 1. What it assumes | The owner's pay follows one of three styles |
| 2. How it works | Steady, 'into stock' first, or 'as it comes'; capped by a plan from expected sales |
| 3. Values | $1,000 to $15,000 a month; 10% take none; 75% stop in a loss; likes 1 to 16 weeks of outgoings in the bank |
| 4. Variation | Between owners |
| 5. Cause of variation | Drawn |
| 6. Changes over time | By state |
| 7. Support | Founder input (stated in the code or docs) |
| 8. Source | `world/owner_pay.py` |
| 9. Example | store-22: $8,180 a month from a shop selling 5 items a day |
| 10. What may be unrealistic | The plan uses hoped-for sales; 23 of 32 baseline owners took more than the shop made in cash |
| 11. Cannot represent | Pay tied to household need or to real profit |
| 12. Decisions affected if wrong | Cash-flow evaluation; closures |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | How do you decide what to pay yourself, and what happens to it in a bad quarter? |

### O-18. There are no employees

| Field | |
| --- | --- |
| 1. What it assumes | There are no employees |
| 2. How it works | Staff exist as a wage bill only |
| 3. Values | None, or not applicable |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/fixed_costs.py; concept search of simulate/` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | People are how a shop sells |
| 11. Cannot represent | Everything about staff |
| 12. Decisions affected if wrong | Staffing, scheduling, conversion, error patterns |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | How much do your sales depend on who is working? |

### O-19. Cutting staff hours saves wages and changes nothing else

| Field | |
| --- | --- |
| 1. What it assumes | Cutting staff hours saves wages and changes nothing else |
| 2. How it works | Wage bill reduced in steps |
| 3. Values | Steps of about 7% to 30%, looked at every few weeks |
| 4. Variation | Between owners |
| 5. Cause of variation | Drawn |
| 6. Changes over time | By state |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/cuts_hours (assembly_back_office.py _hours); its description says nobody is served differently` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Understaffing loses sales |
| 11. Cannot represent | Service effects |
| 12. Decisions affected if wrong | Labour-cost advice (always 'cut') |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | When you cut hours, what happens to sales? |

### O-20. Service is instant and unlimited

| Field | |
| --- | --- |
| 1. What it assumes | Service is instant and unlimited |
| 2. How it works | Each shopper is answered the moment they arrive |
| 3. Values | Baseline: up to 133 asking shoppers in one hour in one shop |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `core/store_run.py (_serve)` |
| 9. Example | store-27: 75 in an hour on 42 staff-hours a week |
| 10. What may be unrealistic | A fitting takes 5 to 20 minutes |
| 11. Cannot represent | Queues, walk-outs, capacity |
| 12. Decisions affected if wrong | Peak-day sales (overstated), staffing value (zero) |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | How many customers can one person serve in an hour on a busy Saturday? |

## Inventory and purchasing

### I-01. Stock takes no space and has no limit

| Field | |
| --- | --- |
| 1. What it assumes | Stock takes no space and has no limit |
| 2. How it works | No capacity anywhere |
| 3. Values | Unlimited; baseline deepest single size 428 units |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `Concept search: no capacity, stockroom or backroom in simulate/` |
| 9. Example | Tripled opening stock (100,597 units in one shop) ran with no penalty |
| 10. What may be unrealistic | Space is the hard limit in a small shop |
| 11. Cannot represent | Full stockroom, overflow, off-site storage |
| 12. Decisions affected if wrong | Overbuying has no physical cost; replenishment and deadstock evaluation |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | How many pairs can your shop physically hold, and what happens when you are over? |

### I-02. Holding stock costs nothing inside the world

| Field | |
| --- | --- |
| 1. What it assumes | Holding stock costs nothing inside the world |
| 2. How it works | A 20% a year holding cost is added only in the evaluation table |
| 3. Values | 0 in the world; 20% assumed in decision_table.py |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Founder input (stated in the code or docs) |
| 8. Source | `decision_table.py (HOLDING_RATE, 'An assumption of the founders, not a measurement')` |
| 9. Example | store-3000023: $1.82M of stock, 73% dead, cash up |
| 10. What may be unrealistic | Money tied up has a cost; old stock loses value |
| 11. Cannot represent | Interest, insurance, obsolescence |
| 12. Decisions affected if wrong | Every stock-level trade-off |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | What does it cost you to sit on a pair for a year? |

### I-03. Every unit is on the shelf and sellable the moment it arrives

| Field | |
| --- | --- |
| 1. What it assumes | Every unit is on the shelf and sellable the moment it arrives |
| 2. How it works | Deliveries are received at the opening instant |
| 3. Values | 0 minutes |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `core/store_run.py (_mornings_events, _receive)` |
| 9. Example | 3,399 units shelved at opening in one shop |
| 10. What may be unrealistic | Receiving takes hours to days |
| 11. Cannot represent | Backroom stock, unprocessed boxes |
| 12. Decisions affected if wrong | Lead-time-to-shelf; December availability |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | How long between a box arriving and its shoes being sellable? |

### I-04. Stock on the shelf vanishes at a small fixed daily rate

| Field | |
| --- | --- |
| 1. What it assumes | Stock on the shelf vanishes at a small fixed daily rate |
| 2. How it works | Each unit may be lost each day; part theft, part damage |
| 3. Values | 0.0025% to 0.04% a day per unit; theft share 30% to 95%; baseline 7,604 units against 111M unit-days |
| 4. Variation | Between shops |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `troubles.py, record_habits.py` |
| 9. Example | About 1% to 14% of a unit's value a year by shop |
| 10. What may be unrealistic | Rate is the same for a $20 and a $220 shoe, on quiet and busy days |
| 11. Cannot represent | Targeted theft, staff theft, missing cartons |
| 12. Decisions affected if wrong | Shrink detection, reconciliation |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | What do you lose to theft and damage in a year, and what goes? |

### I-05. Slow stock is eventually sold to an anonymous buyer for a fraction of cost

| Field | |
| --- | --- |
| 1. What it assumes | Slow stock is eventually sold to an anonymous buyer for a fraction of cost |
| 2. How it works | Leftovers of a dropped style leave after a wait |
| 3. Values | After 28 to 182 days; at 5% to 50% of cost; 10% of shops never clear |
| 4. Variation | Between shops |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/range_drops.py, world/level_shelves.py` |
| 9. Example | Baseline: 46,775 units cleared in 25 shops |
| 10. What may be unrealistic | Jobbers exist, but owners also pack away, donate, return to the brand |
| 11. Cannot represent | Pack-and-hold, RTV, donation |
| 12. Decisions affected if wrong | Deadstock value, markdown-versus-clear choice |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | What do you do with shoes that will not sell at any markdown? |

### I-06. A style leaves the range when a new one arrives

| Field | |
| --- | --- |
| 1. What it assumes | A style leaves the range when a new one arrives |
| 2. How it works | Per arrival: none, half or one style dropped |
| 3. Values | 10%, 30%, 60% of shops |
| 4. Variation | Between shops |
| 5. Cause of variation | Drawn |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/range_drops.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Reasonable (fixed wall space) but the choice of what to drop is by rule |
| 11. Cannot represent | The owner choosing which style to drop |
| 12. Decisions affected if wrong | Range advice |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | None, or not applicable |

### I-07. New styles arrive in collections on a schedule

| Field | |
| --- | --- |
| 1. What it assumes | New styles arrive in collections on a schedule |
| 2. How it works | A number of collections a year, renewing a share of the range |
| 3. Values | 0, 1, 2, 4 or 6 a year (20%, 20%, 25%, 20%, 15% of shops); 10% to 80% of the range a year; known 30 to 120 days ahead |
| 4. Variation | Between shops |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Repeats |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/collections.py` |
| 9. Example | store-0 and store-10 (both apparel) got no new style in 480 days |
| 10. What may be unrealistic | A fifth of shops never renewing the range is not credible, least of all in apparel |
| 11. Cannot represent | Two shared seasons |
| 12. Decisions affected if wrong | New-style forecasting; share of history that is cold-start |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | How many new styles do you bring in a year, and when? |

### I-08. The owner orders one size at a time

| Field | |
| --- | --- |
| 1. What it assumes | The owner orders one size at a time |
| 2. How it works | Each order line is a quantity of one size |
| 3. Values | Baseline: 29% of order LINES were for 1 or 2 units; the middle order to a brand (all lines on one evening) is 4 lines, 24 units, $752, and 4% of such orders are for 2 units or fewer |
| 4. Variation | Between shops |
| 5. Cause of variation | Pack size, cash |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/buying.py, assembly.py (split_packs: 'suppliers split their packs for a small shop')` |
| 9. Example | 'Order one size 9' |
| 10. What may be unrealistic | New styles are bought as size runs by the case |
| 11. Cannot represent | Pre-packed size runs |
| 12. Decisions affected if wrong | Replenishment advice ('order one') that brands will not fill |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | Can you reorder single pairs in single sizes from your main brands? |

### I-09. Refills of a size are capped until the style proves itself

| Field | |
| --- | --- |
| 1. What it assumes | Refills of a size are capped until the style proves itself |
| 2. How it works | 'Careful refills': only up to what sold, until it has sold fast for some days |
| 3. Values | 90% of owners; proof 7 to 42 days |
| 4. Variation | Between owners |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/careful_refills.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Reasonable |
| 11. Cannot represent | None, or not applicable |
| 12. Decisions affected if wrong | Replenishment baseline |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | None, or not applicable |

### I-10. A stock count sets the record exactly right

| Field | |
| --- | --- |
| 1. What it assumes | A stock count sets the record exactly right |
| 2. How it works | Record := shelf |
| 3. Values | 100% accurate |
| 4. Variation | None |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `core/store_run.py (line ~629)` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Counts contain errors |
| 11. Cannot represent | Miscounts |
| 12. Decisions affected if wrong | Reconciliation evaluation |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | After a full count, how wrong is the stock file a week later? |

### I-11. Most owners check a few sizes every night

| Field | |
| --- | --- |
| 1. What it assumes | Most owners check a few sizes every night |
| 2. How it works | Whole-shop counts a few times a year plus nightly odd checks |
| 3. Values | Whole count 0, 1, 2 or 4 times a year (7%, 50%, 36%, 7%); 70% of owners check 1 to 20 sizes a night; baseline: at least one size checked on 75% of shop-days, a record really corrected on 51%; 76% of checks find nothing |
| 4. Variation | Between owners |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Fixed |
| 7. Support | Founder input (stated in the code or docs) |
| 8. Source | `world/stock_counts.py` |
| 9. Example | store-18 had a stock check on 469 of 480 days |
| 10. What may be unrealistic | Nightly cycle counts are rare in independents |
| 11. Cannot represent | None, or not applicable |
| 12. Decisions affected if wrong | Record accuracy (too good), reconciliation value (understated) |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | How often do you count, and how? |

## Suppliers

### U-01. A shop buys from a handful to dozens of brands out of a shared pool

| Field | |
| --- | --- |
| 1. What it assumes | A shop buys from a handful to dozens of brands out of a shared pool |
| 2. How it works | Each style belongs to one brand for ever |
| 3. Values | Pool of 400; 1 to 60 per shop; baseline 1 to 36, median 6 |
| 4. Variation | Between shops |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `many_suppliers setting, world/catalog_habits.py` |
| 9. Example | store-19 bought everything from one or two brands |
| 10. What may be unrealistic | Plausible spread. No shop ever adds or drops a brand |
| 11. Cannot represent | Changing the brand list |
| 12. Decisions affected if wrong | Supplier-level features |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | How many brands do you buy from, and how many make up half your sales? |

### U-02. A brand behaves the same toward every shop

| Field | |
| --- | --- |
| 1. What it assumes | A brand behaves the same toward every shop |
| 2. How it works | Habits are drawn per supplier, not per shop-supplier pair |
| 3. Values | None, or not applicable |
| 4. Variation | Between suppliers |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Trouble spells only |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/supplier_habits.py` |
| 9. Example | A slow brand is slow for all |
| 10. What may be unrealistic | Good. But big accounts get priority in reality |
| 11. Cannot represent | Account size mattering |
| 12. Decisions affected if wrong | Cross-shop supplier scoring |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | Do brands treat you differently from bigger accounts? |

### U-03. Promised lead times run from days to weeks

| Field | |
| --- | --- |
| 1. What it assumes | Promised lead times run from days to weeks |
| 2. How it works | Per brand |
| 3. Values | 3 to 45 days; baseline median promised 12 days (season orders up to 235) |
| 4. Variation | Between suppliers |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/supplier_habits.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | At-once fill-in in 3 to 10 days is right for brands with open stock; many fashion brands have no fill-in at all |
| 11. Cannot represent | Brands with no in-season stock |
| 12. Decisions affected if wrong | Replenishment feasibility |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | For your top five brands: can you reorder in season, and how long does it take? |

### U-04. Deliveries are late with a per-brand chance

| Field | |
| --- | --- |
| 1. What it assumes | Deliveries are late with a per-brand chance |
| 2. How it works | Late chance and mean delay per brand; early also possible |
| 3. Values | Late 5% to 50%, by 3 to 25 days on average; early 0% to 25%; baseline 73% on time or early, 9.7% over a week late |
| 4. Variation | Between suppliers |
| 5. Cause of variation | Drawn; kind of brand |
| 6. Changes over time | Trouble fortnights (0% to 30%) |
| 7. Support | Founder input (stated in the code or docs) |
| 8. Source | `world/supplier_habits.py, world/supplier_kinds.py (on-time shares from a founder)` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Independent delays; no season-wide lateness |
| 11. Cannot represent | Shared disruptions |
| 12. Decisions affected if wrong | Lead-time learning, safety stock |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | Out of ten deliveries from a typical brand, how many are on time? |

### U-05. Orders may come in two parts, short, or not at all

| Field | |
| --- | --- |
| 1. What it assumes | Orders may come in two parts, short, or not at all |
| 2. How it works | Split, rest-never and cancel chances per brand |
| 3. Values | Split 2% to 50%; rest 2 to 25 days later; never 0% to 25%; cancel 0% to 15%; baseline 13% of lines had units cancelled |
| 4. Variation | Between suppliers |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/supplier_habits.py, world/shipments.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | 13% cancelled looks high; unvalidated |
| 11. Cannot represent | Substitutions, wrong items |
| 12. Decisions affected if wrong | Fill-rate estimates |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | How often does a brand ship short or cancel a line? |

### U-06. A brand can be out of a shoe, and tells the shop until when

| Field | |
| --- | --- |
| 1. What it assumes | A brand can be out of a shoe, and tells the shop until when |
| 2. How it works | Production runs; some sell out; some styles are stopped |
| 3. Values | Runs every 42 to 182 days; 0% to 60% sell out; 0% to 40% of styles stopped a year; answer in 1 to 5 days |
| 4. Variation | Between suppliers |
| 5. Cause of variation | Drawn |
| 6. Changes over time | By run |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/supplier_stock.py` |
| 9. Example | 5,880 'none until' answers in the baseline |
| 10. What may be unrealistic | Reasonable. No allocation by account |
| 11. Cannot represent | Allocation, back-order queues |
| 12. Decisions affected if wrong | Replenishment feasibility |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | When a brand is out of a shoe, what do they tell you and how reliable is it? |

### U-07. Brands set a smallest order

| Field | |
| --- | --- |
| 1. What it assumes | Brands set a smallest order |
| 2. How it works | By value, and for half of brands a minimum of a new style |
| 3. Values | 20% none; else $100 to $1,000; new style 6 to 12 pairs (24 to 36 at larger brands), 5 to 24 pieces of clothes |
| 4. Variation | Between suppliers |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Fixed |
| 7. Support | Founder input (stated in the code or docs) |
| 8. Source | `world/smallest_order.py` |
| 9. Example | 8,219 baseline order attempts were too small |
| 10. What may be unrealistic | Real minimums are per season and per account, often thousands of dollars |
| 11. Cannot represent | Annual minimums to keep an account |
| 12. Decisions affected if wrong | Small-order advice |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | What are the minimums at your main brands? |

### U-08. Payment terms are net days from the receipt

| Field | |
| --- | --- |
| 1. What it assumes | Payment terms are net days from the receipt |
| 2. How it works | Per brand |
| 3. Values | Net 0 to 60 days |
| 4. Variation | Between suppliers |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Tightens after late payment |
| 7. Support | Placeholder (marked INTERIM in the code) |
| 8. Source | `world/supplier_habits.py; assembly_back_office.py ('INTERIM: every supplier gives the store 30 days' without habits)` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Season orders usually carry dating; early-pay discounts are common |
| 11. Cannot represent | Dating, 2% 10 net 30 |
| 12. Decisions affected if wrong | Cash-flow and payment advice |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | What terms do your brands give, and do you get anything for paying early? |

### U-09. A brand tightens credit when paid late, and forgives later

| Field | |
| --- | --- |
| 1. What it assumes | A brand tightens credit when paid late, and forgives later |
| 2. How it works | Cash on delivery, then no deliveries, then trust returns |
| 3. Values | COD after 5 to 45 days late; stop after 10 to 60 more; trust back after 30 to 180 clean days; limit 4 to 16 weeks of expected buying; 20% of owners never use credit |
| 4. Variation | Between suppliers |
| 5. Cause of variation | Drawn |
| 6. Changes over time | By payment record |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/supplier_credit.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Plausible in kind |
| 11. Cannot represent | Holding next season's order as leverage |
| 12. Decisions affected if wrong | Payment prioritisation (which brand to keep sweet) |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | What happened the last time you paid a brand late? |

### U-10. Supplier prices rise once or twice a year

| Field | |
| --- | --- |
| 1. What it assumes | Supplier prices rise once or twice a year |
| 2. How it works | Rises on a share of styles |
| 3. Values | 3% to 7% on 20% to 40% of styles; 60% to 80% in a 'tariff year' (1 in 5) |
| 4. Variation | Between suppliers and years |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Yes |
| 7. Support | Founder input (stated in the code or docs) |
| 8. Source | `world/price_rises.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Reasonable. Shoppers do not notice (D-12) |
| 11. Cannot represent | Negotiation, buying ahead of a rise |
| 12. Decisions affected if wrong | Margin forecasts |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | How do cost increases reach you, and do you pass them on? |

### U-11. Bills are sometimes wrong and usually corrected

| Field | |
| --- | --- |
| 1. What it assumes | Bills are sometimes wrong and usually corrected |
| 2. How it works | Per brand |
| 3. Values | Wrong 0% to 12% of lines; credit 40% to 100% of the time after up to 45 days |
| 4. Variation | Between suppliers |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/supplier_habits.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Plausible |
| 11. Cannot represent | Disputes that drag on |
| 12. Decisions affected if wrong | Payables reconciliation |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | None, or not applicable |

### U-12. Suppliers never make an offer

| Field | |
| --- | --- |
| 1. What it assumes | Suppliers never make an offer |
| 2. How it works | No closeouts, show specials, bundles or deadlines; only carton tiers |
| 3. Values | Carton tiers e.g. 10% off from 6 cartons, 15% from 12 |
| 4. Variation | Between suppliers |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `cartons setting; concept search for closeout, rep, trade show: none` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Offers are a routine part of buying |
| 11. Cannot represent | Any real supplier offer |
| 12. Decisions affected if wrong | Supplier-offer evaluation (nothing to evaluate) |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | What was the last deal a rep offered you, and how did you decide? |

### U-13. Freight is a percentage of goods at most shops

| Field | |
| --- | --- |
| 1. What it assumes | Freight is a percentage of goods at most shops |
| 2. How it works | Billed monthly |
| 3. Values | 1% to 8% at 70% of shops; none at 30% |
| 4. Variation | Between shops |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/other_costs.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Real freight has free-freight thresholds that shape order size |
| 11. Cannot represent | Freight minimums |
| 12. Decisions affected if wrong | Order-size advice |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | How does freight work with your brands? |

## Money

### M-01. Rent is a share of expected sales

| Field | |
| --- | --- |
| 1. What it assumes | Rent is a share of expected sales |
| 2. How it works | Drawn per shop; 10% of owners own the building |
| 3. Values | 5% to 12% of sales for 95% of shops; baseline 0% to 18.5% of actual sales |
| 4. Variation | Between shops |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Rises 1% to 10% a year in 80% of shops |
| 7. Support | Founder input (stated in the code or docs) |
| 8. Source | `world/costs_of_sales.py (founders' ranges)` |
| 9. Example | store-4: $68,180 a month |
| 10. What may be unrealistic | Founders' numbers. Rent is set on hoped-for sales for new openings |
| 11. Cannot represent | Percentage rent, CAM, lease events |
| 12. Decisions affected if wrong | Viability; closure rates |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | What is your rent as a share of sales? |

### M-02. Staff cost is a share of expected sales

| Field | |
| --- | --- |
| 1. What it assumes | Staff cost is a share of expected sales |
| 2. How it works | A fixed amount per payday; 10% of shops are family-run with none |
| 3. Values | 15% to 25% of sales; baseline 0% to 41% of actual; paid every 7 or 14 days, within 10% of usual |
| 4. Variation | Between shops |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Cut in steps under cuts_hours |
| 7. Support | Founder input (stated in the code or docs) |
| 8. Source | `world/costs_of_sales.py, world/fixed_costs.py` |
| 9. Example | store-19: $1.3M of sales with no wages |
| 10. What may be unrealistic | Founders' numbers. The 'no wages' draw is not tied to shop size |
| 11. Cannot represent | Wages that follow hours worked |
| 12. Decisions affected if wrong | Viability; labour advice |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | What do you spend on staff as a share of sales, in a normal month and in December? |

### M-03. There are no other operating costs

| Field | |
| --- | --- |
| 1. What it assumes | There are no other operating costs |
| 2. How it works | Only rent, wages, loan, card fees, freight |
| 3. Values | 0 for utilities, insurance, marketing, software, accounting, repairs, taxes |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/other_costs.py; concept search` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Roughly a tenth of sales is missing |
| 11. Cannot represent | All other overheads; sales tax |
| 12. Decisions affected if wrong | Viability is overstated; cash traps missing |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | List everything you pay each month besides stock, rent and wages. |

### M-04. Bills are paid in full on the due day if the money is there

| Field | |
| --- | --- |
| 1. What it assumes | Bills are paid in full on the due day if the money is there |
| 2. How it works | Rent, wages, bank, carrier first; then supplier bills, oldest first |
| 3. Values | Baseline: 96.9% of paid supplier bills paid on the due day; 0% early; 1.006 payments per bill |
| 4. Variation | None |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Placeholder (marked INTERIM in the code) |
| 8. Source | `assembly_back_office.py (_pay_bills, 'INTERIM')` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Real payables are juggled |
| 11. Cannot represent | Part payments, chosen priorities, early-pay discounts |
| 12. Decisions affected if wrong | Supplier payment prioritisation; cash-flow advice |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | When you cannot pay everyone, who gets paid first and why? |

### M-05. Landlord and staff wait a fixed time, then the shop closes

| Field | |
| --- | --- |
| 1. What it assumes | Landlord and staff wait a fixed time, then the shop closes |
| 2. How it works | Per shop |
| 3. Values | 30 to 90 days |
| 4. Variation | Between shops |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/fixed_costs.py (patience_days)` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Staff unpaid for two months do not keep working; landlords negotiate |
| 11. Cannot represent | Negotiation, staff leaving |
| 12. Decisions affected if wrong | Closure timing |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | How long would your landlord wait? Your staff? |

### M-06. Opening cash is a few months of costs

| Field | |
| --- | --- |
| 1. What it assumes | Opening cash is a few months of costs |
| 2. How it works | Drawn; half of owners have extra money of their own |
| 3. Values | About 0.8 to 3.6 months in the bank in the shops read; own money 1 to 12 months in half of shops |
| 4. Variation | Between shops |
| 5. Cause of variation | Drawn |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/fixed_costs.py` |
| 9. Example | Four baseline shops began a rescue effort in the first two weeks |
| 10. What may be unrealistic | Shops are created mid-life with cash unrelated to their past |
| 11. Cannot represent | History before day one |
| 12. Decisions affected if wrong | Early failures that are artefacts |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | How many months of bills do you usually have in the bank? |

### M-07. 40% of shops start with a loan

| Field | |
| --- | --- |
| 1. What it assumes | 40% of shops start with a loan |
| 2. How it works | Monthly payments |
| 3. Values | 3% to 20% of expected margin a month; 6 to 60 payments left |
| 4. Variation | Between shops |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Runs off |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/other_costs.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Unvalidated |
| 11. Cannot represent | Lines of credit, cards |
| 12. Decisions affected if wrong | Cash pressure |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | What borrowing does a typical shop carry? |

### M-08. A bank lends to a shop in trouble about half the time

| Field | |
| --- | --- |
| 1. What it assumes | A bank lends to a shop in trouble about half the time |
| 2. How it works | Rescue loan |
| 3. Values | Yes 55%; 20% if a bill is already late; interest about 15% |
| 4. Variation | Between owners |
| 5. Cause of variation | Drawn |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/rescues.py` |
| 9. Example | store-17 borrowed $31,201 on day ten |
| 10. What may be unrealistic | Banks rarely lend to a small retailer in distress; what is available is expensive |
| 11. Cannot represent | Merchant cash advances, family loans |
| 12. Decisions affected if wrong | Cash-crisis outcomes |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | If you needed $30,000 in two weeks, where would it come from, at what cost? |

### M-09. Card fees apply to every sale

| Field | |
| --- | --- |
| 1. What it assumes | Card fees apply to every sale |
| 2. How it works | Billed monthly |
| 3. Values | 1% to 3.5% of all sales |
| 4. Variation | Between shops |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/other_costs.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Cash sales carry no fee; fees are netted daily |
| 11. Cannot represent | Tender mix, settlement delay |
| 12. Decisions affected if wrong | Small |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | None, or not applicable |

### M-10. Sales money is in the bank the instant of the sale

| Field | |
| --- | --- |
| 1. What it assumes | Sales money is in the bank the instant of the sale |
| 2. How it works | No settlement delay, no till float |
| 3. Values | 0 days |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `assembly_back_office.py (evening books)` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Card money takes one to three days |
| 11. Cannot represent | Settlement timing |
| 12. Decisions affected if wrong | Daily cash position |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | None, or not applicable |

### M-11. US and Canadian money never mix and there is no exchange rate

| Field | |
| --- | --- |
| 1. What it assumes | US and Canadian money never mix and there is no exchange rate |
| 2. How it works | A shop buys and sells in its own currency |
| 3. Values | None, or not applicable |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `decision_table.py ('never added together')` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Canadian shops buy many brands priced in or tied to US dollars |
| 11. Cannot represent | Exchange-rate risk |
| 12. Decisions affected if wrong | Canadian pilot shops |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | (Canada) How much of what you buy is priced off the US dollar? |

### M-12. Rent and staff are tuned to what the simulator's own shops sell

| Field | |
| --- | --- |
| 1. What it assumes | Rent and staff are tuned to what the simulator's own shops sell |
| 2. How it works | A constant says a usual shop sells 62% of what is asked for at full price |
| 3. Values | SELLS = 0.62 |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/costs_of_sales.py ('Seen in its own finished shops')` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | A number measured on the simulator's own output and fed back into it: change any other rule and it is stale |
| 11. Cannot represent | None, or not applicable |
| 12. Decisions affected if wrong | Viability drifts when other rules change |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | None, or not applicable |

## Records and data

### R-01. Deliveries are sometimes typed in wrong

| Field | |
| --- | --- |
| 1. What it assumes | Deliveries are sometimes typed in wrong |
| 2. How it works | Per delivery line |
| 3. Values | 0.5% to 12% of deliveries; off by 1 to 6 units; too many in 10% to 90% of mistakes; baseline 2.9% of lines |
| 4. Variation | Between shops |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `record_habits.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Same chance on a calm and a frantic day |
| 11. Cannot represent | Clustered errors |
| 12. Decisions affected if wrong | Reconciliation |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | How often is a delivery entered wrong, and when? |

### R-02. Some days' sales are keyed in the next morning

| Field | |
| --- | --- |
| 1. What it assumes | Some days' sales are keyed in the next morning |
| 2. How it works | 'Paper' or 'connection down' days |
| 3. Values | 0.3% to 6% of days (a third of shops never); keyed 15 to 300 minutes after next opening; baseline 0.7% of sales |
| 4. Variation | Between shops |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `record_habits.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Plausible. Nothing is ever lost |
| 11. Cannot represent | Sales never entered |
| 12. Decisions affected if wrong | Daily forecasting inputs |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | When the system is down, what happens to those sales? |

### R-03. Sales are sometimes rung as the wrong size or colour

| Field | |
| --- | --- |
| 1. What it assumes | Sales are sometimes rung as the wrong size or colour |
| 2. How it works | Per sale |
| 3. Values | Never in 25% of shops; else 0.1% to 4%; 70% wrong size (80% of those the next size), 30% wrong colour |
| 4. Variation | Between shops |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Fixed |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/wrong_rings.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Plausible. Never the wrong style, never a 'misc' key |
| 11. Cannot represent | Open-ring sales |
| 12. Decisions affected if wrong | Size-level demand |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | How often does the till record a different item from the one that left? |

### R-04. Pairs go back in the wrong box

| Field | |
| --- | --- |
| 1. What it assumes | Pairs go back in the wrong box |
| 2. How it works | After a try-on |
| 3. Values | Never in 10% of shops; else 1% to 15% of asks; clothes 0.3 times as often |
| 4. Variation | Between shops |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Fixed |
| 7. Support | Founder input (stated in the code or docs) |
| 8. Source | `world/wrong_boxes.py` |
| 9. Example | 19,217 in the baseline |
| 10. What may be unrealistic | A good, unusual detail |
| 11. Cannot represent | Mismated pairs |
| 12. Decisions affected if wrong | Phantom stockouts |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | None, or not applicable |

### R-05. Errors are independent of busyness, people and each other

| Field | |
| --- | --- |
| 1. What it assumes | Errors are independent of busyness, people and each other |
| 2. How it works | Every error is a separate throw |
| 3. Values | Baseline: wrong rings 8.1 per 1,000 sales on busiest days, 9.6 on quietest |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `troubles.py, record_habits.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Errors cluster in rushes and with particular people |
| 11. Cannot represent | Clustered, person-linked errors |
| 12. Decisions affected if wrong | Reconciliation methods tuned on the easy case |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | When does your stock file go wrong: evenly, or in bursts? |

### R-06. The product file is perfect

| Field | |
| --- | --- |
| 1. What it assumes | The product file is perfect |
| 2. How it works | One code per size for ever; cost, colour, size, supplier always present |
| 3. Values | None, or not applicable |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/catalog.py, observations/observed.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Duplicate, reused, missing and miscoded products are normal |
| 11. Cannot represent | Dirty catalogues |
| 12. Decisions affected if wrong | Onboarding; every model's inputs |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | How many of your products exist under more than one code? |

### R-07. Every return points to its original sale

| Field | |
| --- | --- |
| 1. What it assumes | Every return points to its original sale |
| 2. How it works | The return row carries the sale id |
| 3. Values | 100% |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `observations/observed.py (returns: sale_id)` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | No-receipt returns are common |
| 11. Cannot represent | Unlinked returns |
| 12. Decisions affected if wrong | Net-demand calculation |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | What share of returns come without a receipt? |

### R-08. A stock level is recorded for every size every day

| Field | |
| --- | --- |
| 1. What it assumes | A stock level is recorded for every size every day |
| 2. How it works | Daily snapshots |
| 3. Values | 18M rows in the baseline |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `core/store_run.py (_close)` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Most systems keep only the current level |
| 11. Cannot represent | Reconstructing past stock |
| 12. Decisions affected if wrong | Stockout-aware demand estimation (given for free here) |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | Can you export what your stock of a size was on a given day last year? |

### R-09. Purchase orders, receipts and bills are all in the system and linked

| Field | |
| --- | --- |
| 1. What it assumes | Purchase orders, receipts and bills are all in the system and linked |
| 2. How it works | Order id on every receipt; due date on every bill |
| 3. Values | 100% |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `observations/observed.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Many independents keep no purchase orders in the POS |
| 11. Cannot represent | Orders by phone, email or portal |
| 12. Decisions affected if wrong | Lead-time and on-order features |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | Where do your purchase orders live? |

## The outside world

### E-01. There are no competitors

| Field | |
| --- | --- |
| 1. What it assumes | There are no competitors |
| 2. How it works | Nothing |
| 3. Values | None, or not applicable |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `Concept search: none` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Competition is the main external force |
| 11. Cannot represent | Openings, closings, competitor sales, online |
| 12. Decisions affected if wrong | Demand shifts with no visible cause; price advice |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | Who do you lose sales to, and how do you know? |

### E-02. A street can lose its traffic for good, with no stated cause

| Field | |
| --- | --- |
| 1. What it assumes | A street can lose its traffic for good, with no stated cause |
| 2. How it works | From some day a share of visitors stops coming |
| 3. Values | 30% of shops; begins day 60 to 730; 15% to 60% lost; half sudden; half for good |
| 4. Variation | Between shops |
| 5. Cause of variation | Drawn |
| 6. Changes over time | Yes |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/lasting_loss.py` |
| 9. Example | 7 baseline shops |
| 10. What may be unrealistic | Good idea. Never a gain; never a cause the owner can see |
| 11. Cannot represent | Gains; visible causes |
| 12. Decisions affected if wrong | Change-point handling |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | Has your street ever changed suddenly? What happened? |

### E-03. There is no economy

| Field | |
| --- | --- |
| 1. What it assumes | There is no economy |
| 2. How it works | Each shop drifts on its own |
| 3. Values | None, or not applicable |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/environment.py` |
| 9. Example | Median correlation of daily visits between shops in one time zone: 0.02 |
| 10. What may be unrealistic | Downturns hit all shops together |
| 11. Cannot represent | Shared shocks |
| 12. Decisions affected if wrong | Risk across a portfolio of shops; pooled forecasting |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | What did the last downturn do to your sales? |

### E-04. Nothing outside has a name or can be known ahead

| Field | |
| --- | --- |
| 1. What it assumes | Nothing outside has a name or can be known ahead |
| 2. How it works | Shocks and drifts are random |
| 3. Values | None, or not applicable |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `world/demand_habits.py, world/environment.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Owners know their local calendar |
| 11. Cannot represent | Event calendars |
| 12. Decisions affected if wrong | The owner's information advantage; event-aware planning |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | Which local dates do you plan around? |

## Time and randomness

### T-01. The run starts on Monday 5 January 2026 and lasts 480 days in the audited shape

| Field | |
| --- | --- |
| 1. What it assumes | The run starts on Monday 5 January 2026 and lasts 480 days in the audited shape |
| 2. How it works | First 90 days not scored |
| 3. Values | 480 days; START_UP_DAYS 90 |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | Setting |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `make_dataset.py, audit/dice.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Every shop's history starts on the same day in the dead of winter |
| 11. Cannot represent | Shops with different amounts of history |
| 12. Decisions affected if wrong | Seasonal learning from at most 1.3 cycles |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | None, or not applicable |

### T-02. Nothing in a shop changes with age except what rules move

| Field | |
| --- | --- |
| 1. What it assumes | Nothing in a shop changes with age except what rules move |
| 2. How it works | No learning, no reputation growth, no staff experience, no wear |
| 3. Values | None, or not applicable |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `Whole simulator` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Businesses change |
| 11. Cannot represent | Maturation, decline, renewal |
| 12. Decisions affected if wrong | Multi-year evaluation |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | None, or not applicable |

### T-03. Every random draw is independent unless deliberately shared

| Field | |
| --- | --- |
| 1. What it assumes | Every random draw is independent unless deliberately shared |
| 2. How it works | Named random streams per shop, day and purpose |
| 3. Values | Shared: weather, trend, price mood (time zone); supplier habits |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `core/streams.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Real troubles come together (busy day + short staff + late delivery + errors) |
| 11. Cannot represent | Compound bad days with a common cause |
| 12. Decisions affected if wrong | Stress behaviour; tail risk |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | Describe your worst week. What went wrong together? |

### T-04. The same seed gives exactly the same world

| Field | |
| --- | --- |
| 1. What it assumes | The same seed gives exactly the same world |
| 2. How it works | Deterministic |
| 3. Values | None, or not applicable |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `core/streams.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Fine for science. A policy can be tuned to one seed |
| 11. Cannot represent | None, or not applicable |
| 12. Decisions affected if wrong | Overfitting to seeds; use many |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | None, or not applicable |

### T-05. Events inside a day happen in a fixed order

| Field | |
| --- | --- |
| 1. What it assumes | Events inside a day happen in a fixed order |
| 2. How it works | Late entries, receipts, price changes, returns, requests, losses, counts, close |
| 3. Values | None, or not applicable |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `core/ordering.py` |
| 9. Example | A delivery is always before the first customer |
| 10. What may be unrealistic | Real order is messy |
| 11. Cannot represent | Mid-day deliveries, mid-day price changes |
| 12. Decisions affected if wrong | Intraday features |
| 13. Importance to validate | Low |
| 14. Question for the founders or a retailer | None, or not applicable |

## How results are measured

### V-01. True demand is what each person first asked for

| Field | |
| --- | --- |
| 1. What it assumes | True demand is what each person first asked for |
| 2. How it works | Counted on the day first asked |
| 3. Values | None, or not applicable |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `truth.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | A sound definition. But 'asked for' requires the style to be in the range and on the wall |
| 11. Cannot represent | Demand for things the shop does not carry |
| 12. Decisions affected if wrong | What a forecast is scored against |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | None, or not applicable |

### V-02. A lost sale is valued at the list price of the first choice

| Field | |
| --- | --- |
| 1. What it assumes | A lost sale is valued at the list price of the first choice |
| 2. How it works | Requests that ended with nothing x list price |
| 3. Values | None, or not applicable |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `decision_table.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Overstates: no cost taken off, some would have been bought at markdown, 18% would have come back |
| 11. Cannot represent | Margin-based, return-adjusted lost-sale value |
| 12. Decisions affected if wrong | Policy ranking (favours over-stocking) |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | What is a missed sale really worth to you? |

### V-03. Dead stock is anything with no sale in 90 days

| Field | |
| --- | --- |
| 1. What it assumes | Dead stock is anything with no sale in 90 days |
| 2. How it works | At cost, from the real shelf |
| 3. Values | 90 days |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `decision_table.py (DEAD_AFTER_DAYS)` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | A seasonal item out of season is not dead |
| 11. Cannot represent | Season-aware ageing |
| 12. Decisions affected if wrong | Deadstock identification |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | After how long without a sale do you call something dead? |

### V-04. Policies are compared with the same people walking in

| Field | |
| --- | --- |
| 1. What it assumes | Policies are compared with the same people walking in |
| 2. How it works | Runs must have identical visits |
| 3. Values | None, or not applicable |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `decision_table.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Honest for small changes; rules out any policy whose benefit is more footfall |
| 11. Cannot represent | Traffic-building policies |
| 12. Decisions affected if wrong | What kinds of advice can be shown to work |
| 13. Importance to validate | Medium |
| 14. Question for the founders or a retailer | None, or not applicable |

### V-05. The only policies that can be switched are two simple refill rules

| Field | |
| --- | --- |
| 1. What it assumes | The only policies that can be switched are two simple refill rules |
| 2. How it works | buying_rule: owner, last_month, weeks_of_stock |
| 3. Values | None, or not applicable |
| 4. Variation | None, or not applicable |
| 5. Cause of variation | None, or not applicable |
| 6. Changes over time | None, or not applicable |
| 7. Support | Engineering judgement (the code's own words: "OUR ASSUMPTION") |
| 8. Source | `assembly_buying_rules.py` |
| 9. Example | None, or not applicable |
| 10. What may be unrealistic | Jambo's advice (markdowns, offers, payments, counts) has no switch |
| 11. Cannot represent | Recommend-and-approve loop; partial adoption |
| 12. Decisions affected if wrong | Almost all of Part 7 |
| 13. Importance to validate | High |
| 14. Question for the founders or a retailer | None, or not applicable |

## Part 2. Parameters read in the code that do not yet have a full entry

These are real assumptions with real numbers. They are listed so that nothing read is hidden, and so that another session can expand them. "In the shop read" means the value drawn for one baseline shop in the run manifest, not the range of the draw.

| ID | Assumption | Values | Source | Support |
| --- | --- | --- | --- | --- |
| X-01 | Low-traffic floor: a shop is lifted so that at least a few requests a week are expected | 4 to 6 requests a week | `world/traffic.py (low_traffic_floor)` | Engineering judgement |
| X-02 | Flat weekends in 27% of shops | 27% | `assembly.py (flat_weekends_27)` | Engineering judgement |
| X-03 | Holiday factor: how a public holiday scales traffic when the shop is open | about 0.35 in the shop read | `world/demand_habits.py (holiday_factor)` | Engineering judgement |
| X-04 | Chance a shop is shut on a random day | 0% to 2% of days | `world/demand_habits.py (closed_chance)` | Engineering judgement |
| X-05 | Slow start of a new style | share of full demand at launch about 5% in the shop read | `world/demand_habits.py (slow_start)` | Engineering judgement |
| X-06 | Ageing pace of styles, per shop | about 1.5 in the shop read | `world/demand_habits.py (ageing_pace)` | Engineering judgement |
| X-07 | Fad boost and fad floor | boost about 2.5, floor about 0.06 in the shop read | `world/demand_habits.py` | Engineering judgement |
| X-08 | Season swing of a seasonal style | about 0.7 in the shop read | `world/demand_habits.py (season_swing)` | Engineering judgement |
| X-09 | How wanted a seasonal style is out of season | 3% to 30%, fading over 21 days | `world/core_styles.py (wanted_after)` | Engineering judgement |
| X-10 | Share of a season's expected sales the owner buys ahead ('depth') | 0.57 and 0.93 in two shops read | `world/core_styles.py` | Engineering judgement |
| X-11 | Share of seasonal hits reordered in season | 30% to 40% likeliest (a founder's estimate) | `world/core_styles.py (refilled_share)` | Founder input |
| X-12 | Season order book: when a brand shows and closes its book | closes 120 to 240 days before the season; shows 14 to 45 days before closing; 80% of brands | `world/season_orders.py` | Founder input |
| X-13 | How far ahead the owner orders for a season, and when the order is sent | at most 11 to 13 weeks in shops read; sent 1 to 2 days after counting | `world/season_orders.py (orders_ahead)` | Founder input |
| X-14 | Late-return share and late-return days | about 7.5% late, about 12.5 days, in the shop read | `world/demand_habits.py` | Engineering judgement |
| X-15 | Exchanges: share of returns that are for the size, and share who take another | 25% for the size; 90% take another; 70% 'too small' in the shop read | `assembly.py (WorldExchanges)` | Engineering judgement |
| X-16 | Styles that 'run small or large' and how often shoppers find out and come back | per-style need 0.4 to 0.9; find out 93%, come back 73% in the shop read | `runs_small setting` | Engineering judgement |
| X-17 | Baskets: chance of a second wish, of the same again, of buying anyway | 63%, 22%, 4% in the shop read (applied to a subset of shoppers) | `baskets setting, assembly.py` | Engineering judgement |
| X-18 | Nearest box: share who take 'one more' when shown the neighbouring box | 17% in the shop read | `nearest_box setting` | Founder input |
| X-19 | Shopper kinds: how strongly a bargain hunter is pulled by a discount | pull about 2.9; full-price share 30% in the shop read | `world/shopper_types.py` | Engineering judgement |
| X-20 | 'Tries on' share of shoppers | about 60% in the shop read; baseline 328,725 try-ons | `world/shopper_types.py` | Engineering judgement |
| X-21 | Win-back effort: cost and how fast it builds and fades | about $460; builds 49 days, fades 26 days; adds at most 0.1% in the shop read | `world/rescues.py (wins_back)` | Engineering judgement |
| X-22 | Rescue: how often the owner looks at the bank and how many bad looks before acting | every 17 days; 6 bad looks; waits 61 days, in the shop read | `world/rescues.py` | Engineering judgement |
| X-23 | Rescue loan size and term | about 2.7 months of costs; 30 payments in the shop read | `world/rescues.py` | Engineering judgement |
| X-24 | Owner pay: how much cushion the owner likes | 1 to 16 weeks of outgoings | `world/owner_pay.py` | Engineering judgement |
| X-25 | Owner takes surplus 'home' on set dates | once or twice a year on fixed dates | `world/owner_pay.py (home_on)` | Engineering judgement |
| X-26 | Level shelves: first units of a new size, when a shelf is cleared | about 1.4 units per size; clearing at 45% of cost in the shop read | `world/level_shelves.py` | Engineering judgement |
| X-27 | Order days: some owners order on one evening a week | every 7 days in the shop read | `world/order_days.py` | Engineering judgement |
| X-28 | Launch packs: how many packs of a new style the owner takes | 3 in the shop read | `world/habits.py (launch_packs)` | Engineering judgement |
| X-29 | Opening pack limit under split packs | 1 in the shop read | `assembly.py (opening_pack_limit)` | Engineering judgement |
| X-30 | Partial refills, flexible launch, 'sold is established' corrections | on in the audited set | `assembly.py (WorldOptions)` | Engineering judgement |
| X-31 | Supplier habits beyond lead and lateness: rest days, split, part credit, undercharge share, wrong price size | see run manifest per supplier | `world/supplier_habits.py` | Engineering judgement |
| X-32 | Short boxes: share of boxes that come short, by kind of brand | 9% to 33% in the shop read | `world/supplier_kinds.py` | Founder input |
| X-33 | One shipment: brands that send several orders in one box, and days with no delivery | no box on weekend days for most brands | `one_shipment setting, world/shipments.py` | Engineering judgement |
| X-34 | Supplier credit: how many weeks of coming sales the owner counts on | about 1.9 weeks in the shop read; range 1 to 8 | `world/supplier_credit.py` | Engineering judgement |
| X-35 | 'Takes more' to reach a brand's minimum | 37% of the time, up to 25 weeks of stock, in the shop read | `world/smallest_order.py` | Engineering judgement |
| X-36 | Fair beliefs: the owner's average belief about a style is unbiased | average about 1.0 | `fair_beliefs setting` | Engineering judgement |
| X-37 | First buys by sales: the first buy of a new style follows the sales of similar ones | on | `first_buys_by_sales setting` | Engineering judgement |
| X-38 | Hits again: a seasonal style that sells fast is noticed and may be bought again | 989 notices in the baseline | `hits_again setting, assembly_back_office.py (_think_of_the_hits)` | Engineering judgement |
| X-39 | Stock counts: when the whole-shop count begins and how many sizes are counted a morning | 150 to 1,500 sizes a morning; 60% begin 2 Jan to 28 Feb | `world/stock_counts.py` | Founder input |
| X-40 | Staff write down 'till said one, shelf had none' | 20% to 100% of such moments | `world/stock_counts.py (writes_down)` | Engineering judgement |
| X-41 | Connection-down share of late-entry days | per shop | `record_habits.py` | Engineering judgement |
| X-42 | Costs for a newly opened shop: when the owner first takes pay | some months after opening; a year for surplus | `world/new_openings.py, world/owner_pay.py` | Engineering judgement |
| X-43 | Lease month and rent-rise month | month 1 to 12 | `world/other_costs.py` | Engineering judgement |
| X-44 | Traffic guess: how well the owner guessed traffic when stocking the shop | about 0.79 in the shop read | `world/catalog_habits.py (traffic_guess)` | Engineering judgement |
| X-45 | Price endings and whole-dollar steps | per shop (for example whole steps of $5) | `world/catalog_habits.py` | Engineering judgement |
| X-46 | Wait floor and adaptive buying: the owner plans for at least a weekly review and for the wait actually seen | on | `assembly.py (WorldOptions)` | Engineering judgement |
