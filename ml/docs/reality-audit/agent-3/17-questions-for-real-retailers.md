# 17. Questions for real retailers

Agent 3 (adversarial realism challenge). Simulator commit `b289c9c`.

## How to use this

These questions come out of the audit, not out of any interview. No retailer has been asked anything. Each question is tied to an assumption in the register (document 02) and says what answer would change the simulator.

Three pieces of advice on asking:

1. **Ask for the last time, not the usual time.** "Walk me through your last three reorders" gets facts. "How do you reorder?" gets a tidy story.
2. **Ask to see it.** A screenshot of an inventory report, last month's payables list, a purchase order, the returns log. One export answers ten questions and shows how messy the data really is.
3. **Ask for a number and a spread.** "Out of ten deliveries, how many are on time?" Then "and the worst brand?"

The first block is the fifteen questions I would ask if I had one hour with one experienced independent shoe retailer. The rest are grouped by topic.

## If you only get one hour: fifteen questions

| # | Question | Why it matters | Register | What answer would force a change |
| --- | --- | --- | --- | --- |
| 1 | If you raised every price 10% tomorrow, what would happen? | The simulator says: nothing | D-12 | Any answer other than "nothing" |
| 2 | When you have the shoe everyone wants, do more people come in? | The simulator says no new visitors, ever | D-10 | "Yes, that's why I fight for allocation" |
| 3 | Out of 100 pairs sold, how many come back? By type of shoe? | Simulated shops range 0% to 36% | D-25 | A typical in-store figure well under 15% |
| 4 | When do your seasons start and end, and how much of the floor changes? | Simulated seasons start on random dates | D-30, I-07 | "Twice a year, everyone, same months" |
| 5 | Can you reorder a single size from your main brands in season? How long does it take? | The simulated owner orders single sizes from each brand about weekly, for new styles as well as fill-ins | I-08, U-03 | "No, I buy cases" or "most brands have no fill-in" |
| 6 | How much do your sales depend on who is working? | There are no staff | O-18, O-20, S-08 | Any answer |
| 7 | How many pairs can you physically hold? What happens when you are over? | Stock takes no space | I-01 | A number |
| 8 | When you cannot pay everyone, who gets paid first, and why? | Simulated bills are paid in a fixed order, on the due day | M-04 | Any deliberate order |
| 9 | When customers keep asking for something you are out of, how do you hear, and what do you do? | The simulated owner never hears a request | O-02 | "My staff tell me and I call the rep" |
| 10 | How often do you count stock, and how wrong is the file between counts? | In the simulator somebody checks a few sizes on three days in four, and a record is corrected on every second day | I-11, R-05 | "Once a year" |
| 11 | What does a cold snap or a heat wave do to what you sell? | Weather changes only how many come | D-07 | "It changes what I sell" |
| 12 | What was the last deal a rep offered you? How did you decide? | Suppliers never make offers | U-12 | Any example |
| 13 | List everything you pay monthly besides stock, rent and wages. | Nothing else is charged | M-03 | The list |
| 14 | What share of sales comes from customers you know by name? | Nobody is a regular | D-16 | More than a few percent |
| 15 | What do you do with shoes that will not sell at any markdown? | They are sold to an anonymous buyer for 5% to 50% of cost | I-05, I-02 | Pack-away, return to vendor, donation |

## The shop

| Question | Register |
| --- | --- |
| What do a small, a typical and a large independent shoe shop sell in a year? | S-07 |
| How many people walk in on a normal weekday and a normal Saturday? Do you count? | S-06 |
| Out of 100 who walk in, how many buy? What moves that number? | S-08 |
| What share of your sales is not your main category (socks, insoles, care, bags)? | S-01 |
| How many distinct sizes does a typical style come in, counting half sizes and widths? | S-10 |
| Do men's, women's and kids' sell in different size patterns? Do you run them as separate businesses? | S-09 |
| What is your average selling price and typical cost? Who sets the price, you or the brand? | S-14, S-15 |
| How do your hours change by weekday and season? | S-04 |

## Customers and demand

| Question | Register |
| --- | --- |
| On two ordinary Tuesdays in the same month, how different can the day be? | D-02 |
| What causes your biggest unexpected days? Did you know they were coming? | D-08 |
| Which weeks of the year matter most, in order? | D-06 |
| What does 20% off do to a slow style? 40%? Does a sale bring new people or sell more to the same ones? | D-13, D-14 |
| When you are out of a size, how often does the customer leave with something else? Who makes that happen? | D-18, D-19 |
| How often does a customer go up or down half a size? | D-20 |
| How often do you take a special order or put something on hold? Does the customer come back? | D-21 |
| What does a typical basket look like? | D-23 |
| How long does a style sell for? What does a fad look like? | D-29 |
| If you were out of what people want for a month, what would happen to footfall afterwards? | D-17 |

## The owner's own behaviour

| Question | Register |
| --- | --- |
| Walk me through your last three reorders. What triggered each? | O-01, O-04 |
| How often do you actually sit down and look at what needs ordering? How much do you get through? | O-01 |
| What makes you mark something down: time, the season, cash, the brand's rules? | O-07, O-08 |
| How many sales events a year, and why then? | O-09 |
| How has the way you buy changed in five years? | O-10 |
| When you are away for two weeks, who orders? What goes wrong? | O-16 |
| How do you decide what to pay yourself? What happens to it in a bad quarter? | O-17 |
| Tell me about your tightest month. What did you do, in what order? | O-15 |

## Staff and daily operations

| Question | Register |
| --- | --- |
| How many customers can one person serve in an hour on a busy Saturday? | O-20 |
| When you cut hours, what happens to sales? | O-19 |
| How long between a box arriving and its shoes being sellable? In December? | I-03 |
| How long does it take to re-tag a markdown? Who does it? | Document 05 |
| When does your stock file go wrong: evenly, or in bursts? Tied to particular people? | R-05 |

## Suppliers

| Question | Register |
| --- | --- |
| How many brands do you buy from? How many make half your sales? Did the list change last year? | U-01 |
| For your top five brands: lead time, minimum, terms, can you fill in? | U-03, U-07, U-08 |
| Out of ten deliveries, how many are on time, complete and correct? | U-04, U-05 |
| What happened the last time you paid a brand late? | U-09 |
| Do brands treat you differently from bigger accounts? Have you been refused a product? | U-02, U-06 |
| How does freight work? Does it change how much you order? | U-13 |
| Do you get dating on season orders? Early-pay discounts? | U-08 |

## Money

| Question | Register |
| --- | --- |
| Rent and staff as a share of sales? | M-01, M-02 |
| How many months of bills are usually in the bank? | M-06 |
| If you needed $30,000 in two weeks, where would it come from, and at what cost? | M-08 |
| How long would your landlord wait? Your staff? | M-05 |
| (Canada) How much of what you buy is priced off the US dollar? | M-11 |
| What does it cost you to sit on a pair for a year? | I-02 |

## Data and systems (ask to see an export)

| Question | Register |
| --- | --- |
| How many of your products exist under more than one code? Do codes get reused? | R-06 |
| What share of returns come without a receipt? How are they entered? | R-07 |
| Can you export the stock level of a size on a given day last year? | R-08, O-03 |
| Where do your purchase orders live? | R-09 |
| Do you use a "miscellaneous" key? For what? | Document 10 |
| Have you changed systems? What happened to the history? | Document 10 |

## The outside world

| Question | Register |
| --- | --- |
| Who do you lose sales to, and how do you know? | E-01 |
| Has your street ever changed suddenly? | E-02 |
| What did the last downturn do to you? | E-03 |
| Which local dates do you plan around? | E-04 |
| Describe your worst week. What went wrong together? | T-03 |

## Questions the founders can answer without a retailer

| Question | Why |
| --- | --- |
| Is the product for shops of $300k to $1.5M a year, or for the whole range up to $5M? | The simulated population is spread evenly across a much wider band than the likely customer (S-06, S-07) |
| Will Jambo see a daily stock history, or only current stock and a transaction log? | The simulated owner and any model get a perfect daily history (R-08) |
| Will Jambo see purchase orders at all in a typical pilot shop? | The simulator assumes they are all in the system (R-09) |
| Is "true demand" for training meant to include demand for products the shop does not carry? | The simulator cannot produce it (V-01) |
| Which of the nine AI jobs are meant to be evaluated in the simulator at all? | Several have nothing to act on (document 15) |
| What holding cost should be used, and should the world charge it? | 20% is a founders' assumption applied after the fact (I-02) |
