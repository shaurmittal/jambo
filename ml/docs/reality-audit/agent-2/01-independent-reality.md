# How a small independent US shoe and clothing shop really runs

**Agent 2, simulator reality audit. Written Dec 30, 2026, before opening any simulator code, design document or other agent's findings.**

This is the yardstick the simulator is measured against in the later files. It was built from public sources and from reasoning about how a shop works, nothing else. Part 2 of this picture (the fifteen points of view, and the guesses about what a simulator would get wrong) is in `01b-fifteen-viewpoints-and-predictions.md`.

## How to read the "Basis" column

Every line below is a claim about real shops. Each one says how well it is supported:

| Mark | Meaning |
| --- | --- |
| **Source** | Checked this session against a public source. The source number points to the list at the end. |
| **Trade** | Widely described in the shoe and clothing trade, and I hold it as general knowledge, but I did not check it against a source this session. Treat as probably true. |
| **Guess** | My own reasoning. A real retailer has to confirm it. |

A source being listed does not make a number right for *your* shops. Most hard numbers in retail research come from large chains, because they are the ones that publish. Where a number comes from big retailers, the line says so.

Each line has an ID (R-001 and so on) so the gap analysis can point back to it.

---

## 1. The shop itself

| ID | What is true in a real shop | Why it matters to Jambo | Basis |
| --- | --- | --- | --- |
| R-001 | "Independent shoe store" is several different businesses that behave differently: the sit-and-fit comfort store (older customers, measured feet, widths, staff fetch every pair), the running store, the family and kids' store (back-to-school is the year), the sneaker and streetwear boutique (limited releases, resale), the work-boot and western store, the fashion boutique that also sells clothes, and the small-town general shoe store. | One set of rules cannot describe all of them. Seasons, margin, how often the same customer comes back and which brands hold power all differ by type. | Trade; the sit-and-fit type is named by an owner in Source 14 |
| R-002 | The typical independent in the trade association's survey runs more than one shop: an average of 2.5 stores, about 6.6 workers per store, and stock worth $250,000 or more. | "Single shop" is common but not the norm among established independents. Two or three shops share stock, staff and one owner's attention. | Source 1 (a summary of the trade survey, not the survey itself) |
| R-003 | Shoes need a lot of stock for each sale. One veteran's rule: one shoe on display needs 5 to 18 pairs behind it, more with widths. A single colour of an athletic shoe in ten sizes and two widths is 20 pairs before any size has a second pair. | This is why shoe shops are short of cash while full of stock. Any model of a shoe shop has to hold far more stock than it sells in a week. | Source 2 |
| R-004 | Stock turns slowly: around 2 to 3 times a year in comparable specialty shops (golf shops 2.65, outdoor specialty footwear 2.0). | A pair bought today is, on average, sold four to six months later. Mistakes take a season to show and a season to fix. | Source 3 (other specialty trades; no shoe-store figure found) |
| R-005 | The stockroom is a hard limit. A city shop with little storage refills more often in small amounts instead of placing big orders. Others rented shipping containers when they stocked up. | Storage, not only cash, caps how much an owner can buy. | Source 4 |
| R-006 | Where the shop sits changes almost everything: downtown main street, strip centre, enclosed mall, tourist town, college town, small town with no competitor for 40 miles. In an older trade survey, shops in enclosed malls averaged no profit at all while the average independent made 3.5%. | Rent, hours (malls set them), footfall and customer type all follow from location. | Source 5 (1999 survey, old); Trade |
| R-007 | Most new businesses do not last. Across all industries about 80% survive one year and about 35% survive ten. | A population of shops should include young ones that fail and old ones that have survived 30 years. They are different animals. | Source 6 (all industries, not retail alone) |
| R-008 | Most long-lived shoe shops close because the owner retires with nobody to take over, not because they go bust. Other stated reasons: online shopping, losing money, being unable to pay for the shoes already ordered. | "Failure" in the data is mostly a planned wind-down with a closing sale, months long. | Source 14 |
| R-009 | A closing shop runs a going-out-of-business sale, with everything 20% to 60% off, and stops buying. | The last months of a shop's data look nothing like a normal year. | Source 14 |
| R-010 | Many shops have a second way of selling: a website, a marketplace listing, a truck that visits factories (work boots), a medical or orthotics side, shoe repair, a stall at local races. | Stock leaves the building in ways the till may not record as a normal sale. | Source 7 (a veteran recommending e-commerce and medical footwear as "profit centres"); Trade |
| R-011 | Nearby shops matter in both directions. A neighbouring anchor brings people in; a chain or a brand's own outlet opening nearby takes them away. | A shop's footfall depends on things it does not control and does not record. | Guess |

## 2. The owner

| ID | What is true in a real shop | Why it matters to Jambo | Basis |
| --- | --- | --- | --- |
| R-020 | The owner is on the shop floor selling. In a single shop the owner is "almost always on the floor with staff". | The person Jambo wants decisions from is serving customers most of the day. Decisions get made after closing, tired, or not at all. | Source 8 |
| R-021 | Owners work long weeks: about 52 hours on average, six in ten work 50 or more. | Little time for analysis. | Source 9 (all small businesses, 2005) |
| R-022 | Many owners rarely leave. Only about 57% take holidays in one survey; three in four who do still work while away. | Owner absence is rare, and when it happens (illness, a death in the family, a trade show) the shop runs on whoever is there. | Source 9 |
| R-023 | Two in three small-business owners were not paying themselves in an inflation year. | The owner's own pay is the first thing cut. Cash trouble is hidden by the owner going without. | Source 7 (citing a 2023 business news survey) |
| R-024 | Owners buy with the gut and with habit. Veterans describe open-to-buy planning (a monthly budget for buying) as the cure, which tells you most shops do not do it. One veteran calls physically counting stock a "lost art". | The baseline Jambo competes with is an owner who re-orders what sold last year and what the rep suggests. | Source 2, Source 7; the "most do not" is my inference |
| R-025 | Owners buy too much when credit is easy. A veteran lists over-stocking as the first risk of supplier credit. | Over-buying is caused by terms and optimism, not by a forecasting error alone. | Source 10 |
| R-026 | Owners resist markdowns. The same veteran has to argue that "markdowns are not a failure". He warns that small markdowns that do not work "turn into large markdowns". | Late, timid markdowns are the normal human pattern. | Source 11, Source 12 |
| R-027 | Owners price in round dollars and by feel. The veteran prefers dollar-off signs to percentages because, in his words, customers cannot work out percentages. | Price points cluster ($99.95, $129.95). Markdown steps are a few fixed levels, not a smooth curve. | Source 12 |
| R-028 | Owners are loyal to brands and reps for years, and also carry grudges. One past chair of the trade association dropped more than 40 brands in one year after late and cancelled deliveries. | Supplier choice is personal and sticky, then changes suddenly. | Source 13 |
| R-029 | Owners differ in skill by a wide margin. In the trade survey it was expense control, not sales volume or markup, that separated high-profit shops from low-profit ones. | Two shops with the same sales can have opposite fortunes. | Source 5 |
| R-030 | Owners have favourites: a style they love and keep buying though it does not sell, a brand they refuse to carry, a category ("we are not a sneaker store") they will not touch. | Assortment is shaped by identity, not only by sales. | Guess |
| R-031 | Owners fear running out of the sizes regulars ask for more than they fear leftovers, so core sizes are over-covered and odd sizes are thin. | The pattern of what is in stock is not neutral. | Guess |
| R-032 | The same owner is inconsistent: careful in January after a bad Christmas, loose in August at a trade show with a rep and a show discount in front of them. | Mood, place and timing change the decision as much as the numbers. | Guess, supported in part by Source 15 (retailers "should write orders at the show") |
| R-033 | Decisions cluster on a calendar that the trade sets: trade shows, rep visits, pre-book deadlines. Outside those windows the owner mostly fills in. | Big buying decisions happen two to four times a year, not daily. | Source 13, Source 15, Source 16 |
| R-034 | Many owners are near retirement, and the business is also their pension. They may run the shop down on purpose: buying less, not replacing staff. | A shrinking shop is not always a failing one. | Guess, consistent with Source 14 |
| R-035 | The owner's family is in the business: a spouse does the books, children work Saturdays, a relative is paid more than the job is worth or not paid at all. | Payroll and hours on paper do not match the work done. | Guess |
| R-036 | The owner knows many customers by name and knows their size. Some stock is bought for particular people. | A "strange" purchase of two pairs of a 14 extra-wide can be correct. | Guess |

## 3. Staff

| ID | What is true in a real shop | Why it matters to Jambo | Basis |
| --- | --- | --- | --- |
| R-040 | A shop has a handful of people: one or two full-time, the rest part-time, often students. Around 6 to 7 per store in the trade survey. | Each individual matters. One good seller leaving is a visible drop in sales. | Source 1 |
| R-041 | Staff leave often: around 60% a year for frontline retail in one report; the government's count of all separations in retail was 3.8% a month in 2025, which is about 45% a year. Part-timers mostly leave within a year. | A small shop replaces about half its floor staff every year. There is always someone new who does not know the stockroom. | Source 17 |
| R-042 | Staff pay has risen as a share of sales, from 22% to 26% of revenue in one veteran's telling. | Staffing is the cost under most pressure. | Source 7 |
| R-043 | Pay schemes vary and change behaviour. Some shops pay commission (a department store paid 7% in one account). One owner pays no commission but pays a bonus for each pair after the first and on clearance shoes. One suggests an "old dogs" shelf where staff earn 8% on anything sold from it and may discount freely. | Which shoe gets recommended depends on what staff are paid to push. Old stock moves when someone is paid to move it. | Source 8, Source 18 |
| R-044 | Suppliers pay staff directly to push their product (the trade calls it a spiff). | Sales of a brand can jump for a month for reasons the till cannot see. | Source 18 |
| R-045 | In a sit-and-fit shop the seller is the bottleneck: measure, fetch three pairs, fetch two more, fit. One seller serves one or two customers at a time. | On a busy Saturday people wait and some leave. Sales are capped by sellers, not by stock. | Trade; the measured fall in the share of visitors who buy as footfall rises is Source 19 |
| R-046 | The share of visitors who buy falls as the shop gets busier. | Twice the footfall is not twice the sales. | Source 19 (a study of a store chain) |
| R-047 | A good seller sells the second item (socks, insoles, a care kit, a second pair). Shops track items per sale and pay bonuses on it. | Basket size is a property of the seller on shift as much as of the customer. | Source 8, Source 20 |
| R-048 | New staff cannot find stock, mis-ring sizes and colours, and put boxes back in the wrong place. | Errors cluster around new hires and busy days. | Source 21 (more product variety causes more staff confusion and more record errors); Guess for the new-hire part |
| R-049 | Staff steal, and staff give away: the unrung sale for a friend, the unearned discount, the fake refund. Internal theft is about 29% of stock loss at large retailers; the average case found was about $2,200. | Loss is not a smooth trickle. It comes in episodes tied to a person, and stops when they leave. | Source 22 (large retailers) |
| R-050 | Staff have discount rights by custom: a staff discount for themselves and family, and room to "take ten off" to close a sale. | The price paid differs from the ticket price for reasons no report captures. | Guess |
| R-051 | Scheduling is thin. One person calling in sick on a Saturday means the owner covers, the shop opens late, or the stockroom work does not get done. | Tasks slip when people are short. | Guess |
| R-052 | Staff learn the stock over months. An experienced seller knows that brand A runs small, and which other shoe to bring when the 9 is out. | Whether a missing size becomes a lost sale depends on who is serving. | Guess, consistent with Source 23 (a quarter of unmet demand moves to the next size) |

## 4. A day and a week in the shop

| ID | What is true in a real shop | Why it matters to Jambo | Basis |
| --- | --- | --- | --- |
| R-060 | Hours follow the location: malls dictate them; main-street shops often close Sundays and early on weekdays; many keep shorter winter hours. | Days with zero sales are often closed days, not dead days. | Trade |
| R-061 | Saturday is the big day. Weekday mornings are quiet. | The quiet hours are when receiving, pricing, counting and ordering happen, if they happen. | Trade |
| R-062 | Deliveries arrive in cartons, on the carrier's schedule, often in the middle of trading. Someone has to open them, check them against the packing slip, tag them, enter them in the system, and shelve them. | Stock that has arrived is not for sale until this is done. It can sit a day in a quiet week and a week in December. | Trade; Source 21 notes staff often do not scan every item received |
| R-063 | Receiving is where records first go wrong: cartons signed for unopened, a short shipment not noticed, a colour swapped, a whole carton entered as the wrong style. | The stock record can be wrong from the first minute. | Source 21 |
| R-064 | One shoe of each style is on display. It is one size (often a small sample size), it fades and scuffs, and it is the last pair of that size to sell. If the display shoe goes missing the style stops selling. | Display pairs are stock that is half-unavailable and loses value. | Source 24 (a vendor article and news reports); Trade |
| R-065 | Pairs get mixed: a left 9 and a right 9.5 in one box. The trade calls these mis-mates. One mis-mate spoils two pairs. | Units that exist and cannot be sold. | Source 12 (a veteran says to reduce mis-mates in clearance displays); Source 24 |
| R-066 | The stockroom's tidiness predicts loss: "the worse the backroom looks, the higher the shrink". | Disorder, lost stock and theft go together. | Source 24 (a loss-prevention specialist quoted in the press) |
| R-067 | End of day: count the cash drawer, run the card batch, note the over or short, make the bank deposit (often next morning, often by the owner). | Cash differences are a daily fact. Small ones are ignored. | Trade |
| R-068 | Counting stock is rare. Many shops do one full count a year for the tax return. Good shops count their best sellers weekly ("count and fill"); most do not. | Between counts the record drifts. After a count there is a sudden jump in the numbers. | Source 25 (describes the good practice), Source 7 ("lost art"), Trade |
| R-069 | Returns and exchanges happen at the till in the middle of everything else. The returned pair may go back on the shelf, to a "defective" pile for the supplier, or to the clearance rack. | A return is not simply stock coming back. | Trade |
| R-070 | Special orders, holds and layaways: a pair put aside with a name on it for a customer who may never come back; a pair ordered in for one person, sometimes with a deposit. | Stock that is in the building, counted as available, and not for sale. | Source 26 (stores ask for a card or deposit for a special order); Trade |
| R-071 | Admin is squeezed into gaps: invoices in a pile, statements unopened, supplier portals to log into one by one. | Bills are paid late by accident as well as by design. | Guess |
| R-072 | The week has a shape set by the outside: the rep comes Tuesday, the carrier comes late morning, the bookkeeper comes Thursday, the local paper's ad deadline is Wednesday. | Things happen on fixed days, not at random. | Guess |

## 5. Customers

| ID | What is true in a real shop | Why it matters to Jambo | Basis |
| --- | --- | --- | --- |
| R-080 | Many visitors do not buy. No reliable published average for shoe shops was found. A vendor page calls above 50% strong for premium footwear. A sit-and-fit shop converts far more than a mall shop. | The number of people who wanted something is unknown to most shops, because few count visitors. | Source 20 (unsourced vendor figure); Trade |
| R-081 | Regulars come back. A comfort or running shop lives on people who buy the same model again every six to twelve months. | A good share of demand is repeat demand for a known style and size, and it ends when the brand changes the model. | Trade; retention is one of a veteran's eight key measures, Source 20 |
| R-082 | The customer needs their size. If it is missing, about a quarter of that demand moves to a neighbouring size (half a size up or down); the rest is lost or goes elsewhere. | Sales of size 9.5 include people who wanted a 9. Recorded sales by size are not demand by size. | Source 23 |
| R-083 | In a 2026 industry survey 65% of shoppers said they had abandoned a shoe purchase because their size was out. In an older survey 46% who met an empty shelf left for a competitor. | A missing size loses the sale more often than not. | Source 27 (surveys, self-reported) |
| R-084 | The shop can save the sale by ordering the size in. Fill-in orders used to arrive in 5 to 10 days and now take 2 to 3 weeks for some brands, while the brand ships direct to the customer in 3 to 5. Some reps give the shop a coupon code to buy the pair from the brand's own website at 30% to 50% off retail so the customer is kept. | A lost sale can become a late sale at a thin margin, recorded days later, through a channel that is not a normal purchase order. | Source 28 |
| R-085 | Customers try on in the shop and buy online, and check the brand's website price on their phone while standing there. Brand sites often show 30% to 40% off. | The shop's price is held down by a price it does not set. | Source 28 |
| R-086 | People shop in groups: a parent with three children before school, a couple, a bride with bridesmaids. One visit is several pairs, or none. | Sales arrive in lumps. | Guess; back-to-school concentration is Source 29 |
| R-087 | Customers ask for a discount in an independent shop more than in a chain, and regulars expect something. | See R-050. | Guess |
| R-088 | Some customers wait for the sale. They know the shop marks boots down in January. | Full-price demand late in the season is thinner than a model without waiting would predict. | Guess; a veteran warns discounts "train customers to expect markdowns", Source 30 |
| R-089 | Returns are frequent: about 16% of all retail sales by value in 2025, 19% online. In-store shoe returns are lower than that but no figure was found. About 9% of returns are judged fraudulent. | Returned goods come back worn, in the wrong box, or without a receipt. | Source 31 (all retail, large retailers) |
| R-090 | Shoes are returned after being worn: "they hurt after a week". Comfort shops take them back to keep the customer, and try to pass the pair to the supplier as defective. | A returned pair is often not resaleable at full price. | Guess |
| R-091 | Word of mouth and referrals drive the specialist shop: the podiatrist who sends patients, the running club, the school that names the uniform shoe. | Demand comes in through channels that can be won or lost in one event. | Guess |
| R-092 | A customer let down twice stops coming and does not say why. | The cost of missing sizes shows up months later as fewer visits, not as a recorded lost sale. | Guess |
| R-093 | Payment is mostly card. Cash was 16% of in-person payments in 2025; cards 78%. | Cash is a small but real share. Cash sales are the ones that can go unrecorded. | Source 32 |

## 6. Where demand comes from

| ID | What is true in a real shop | Why it matters to Jambo | Basis |
| --- | --- | --- | --- |
| R-100 | Demand is lumpy at the level that matters. A shop sells a few pairs of a given style in a week, and zero of most sizes on most days. | Forecasting a single size of a single style by day is mostly forecasting zeros. | Follows from R-003 and R-004; Guess for the exact shape |
| R-101 | Sizes follow a bell shape around the middle (men's 9 to 11, women's 6.5 to 8.5), and suppliers ship pre-set size mixes. | The size mix a shop receives is the supplier's guess, not the shop's demand. | Source 33 (mixed-quality sources), Source 16 |
| R-102 | The shop's own customers shift the bell: a comfort shop sells more wide and large sizes; a college-town shop sells smaller women's sizes. | A national size curve is wrong for most individual shops. | Guess |
| R-103 | The year has strong seasons. For children's trainers, July and August are about 20% of the year, peaking in early August just before local schools start, and 60% of parents buy close to the start date. | The peak moves with the local school calendar, which differs by state and district by up to a month. | Source 29 |
| R-104 | Tax refunds are a season. Chains serving lower-income shoppers call February and March a "second back-to-school". When refunds were delayed or smaller, traffic fell by about 10% and February sales fell by double digits. | A national policy date moves demand, and only for some shops. | Source 34 |
| R-105 | Weather moves seasonal goods. In a warm December women's boot sales fell 13% in a week nationally; one chain said cold-weather goods were almost a quarter of its October sales. | Boots, coats and sandals depend on when the weather turns, which nobody knows when the order is placed six months earlier. | Source 35 (chains) |
| R-106 | Styles change every season. Brands replace a model with the next version (the 14 becomes the 15) and the old one is marked down everywhere at once. | A product's history ends and a near-identical one starts with no history. The old one's price is set by the market's clearance. | Trade |
| R-107 | A few styles and brands carry the shop. A hot brand can be a large share of sales, and the brand can ration how many pairs each shop gets. | Sales of a hot style show what the supplier allowed, not what customers wanted. | Source 13 (independents short of in-season stock; brands holding back product for their own sites, Source 28) |
| R-108 | Trends come from outside and fast: a brand goes from unknown to the most-asked-for in a year, and fades as fast. | The owner hears "do you have…" at the counter months before sales data can show it, and that demand is recorded nowhere. | Guess; consistent with Source 28 |
| R-109 | Local events move sales: prom, weddings (2.6 million US weddings in 2022, 24% above the usual), a local race, the start of a sports season, hunting season, a factory hiring (work boots). | Local demand spikes that repeat yearly on dates the shop knows and the data does not label. | Source 13 for weddings; Guess for the rest |
| R-110 | What a shop sold is not what people wanted. Sales are capped by stock, by the sizes on hand, by how many sellers were on shift and by the hours the shop was open. | The record the owner holds understates demand most for the best sellers. | Source 23, Source 19, Source 36 |
| R-111 | Poor stock records alone cost shops an estimated 4% to 8% of sales. | Some lost sales come from stock that is in the building and cannot be found. | Source 36 (an industry group's estimate, quoted by a vendor) |
| R-112 | Demand for one style depends on what else is on the wall. A new colour takes sales from the old one. A clearance rack takes sales from full-price stock. | Products are not independent. | Guess |

## 7. The world outside

| ID | What is true in a real shop | Why it matters to Jambo | Basis |
| --- | --- | --- | --- |
| R-120 | Weather affects both footfall (nobody shops in a storm) and what sells (see R-105). The two effects are separate. | A snowy week can cut visits and lift boot sales at once. | Source 35; Guess for the split |
| R-121 | Shops in one town share the same weather, school dates, paydays, local employer and road works. | Their good and bad weeks line up. Treating shops as independent overstates how much can be learned from many of them. | Guess |
| R-122 | State sales-tax holidays in late July and August pull back-to-school buying into one weekend in the states that have them. | A sharp spike that exists in some states and not others. | Trade (not checked this session) |
| R-123 | Import tariffs in 2025 raised wholesale prices: one wholesaler by 5% to 10%, one sports brand by about $5 a pair. Nearly all firms surveyed said they would pass costs on. | Cost prices jump on a date. Old stock bought at the old cost sits beside new stock at the new cost. | Source 37 |
| R-124 | Supply shocks hit small shops hardest. In 2021 orders were "pushed back every day". Large chains chartered ships and flew goods in; independents could not. | In a shortage the small shop is last in line. | Source 4 |
| R-125 | Brands compete with their own stockists by selling direct, sometimes cheaper. One large brand cut off many small independents around 2017 to 2021, then began rebuilding wholesale in 2025. | A shop can lose its best brand overnight by the brand's decision, and may get it back years later. | Source 38, Source 28 |
| R-126 | The economy reaches shops unevenly. In 2026 one sporting-goods chain saw lower-income shoppers fall away while higher-income ones grew. | The same year is good for one shop and bad for another by neighbourhood. | Source 34 |
| R-127 | Online sellers are the standing competitor for every shop, everywhere. | Unlike a local competitor, this one never closes and always has the size. | Source 14, Source 28 |
| R-128 | One-off local shocks: the street is dug up for three months, the car park closes, the anchor shop next door shuts, a flood. | Long dips with no cause in the shop's own data. | Guess |
| R-129 | Paydays shape the week and month for shops with wage-earning customers (the 1st and 15th, Fridays). | A within-month rhythm in some shops and not others. | Guess |

## 8. Stock

| ID | What is true in a real shop | Why it matters to Jambo | Basis |
| --- | --- | --- | --- |
| R-140 | The item hierarchy is brand, then style, then colour, then width, then size. Half sizes and widths multiply everything. | The number of separate items is in the thousands for a shop that sells a few dozen pairs a day. | Source 2 |
| R-141 | A broken size run is the normal state of a style after a few weeks: the 9s and 10s gone, 6s and 13s left. | A style with 14 pairs in stock can be unable to serve most customers. Counting pairs overstates what is sellable. | Source 2 ("sizes sell unevenly"), Source 25 |
| R-142 | Leftovers are end sizes and odd colours. They are what goes to clearance. | Dead stock is not a random sample of what was bought. | Source 2, Source 12 |
| R-143 | The stock record is wrong for a large share of items. In the best-known study two thirds of records did not match the shelf. Other studies range from 20% to 70%. | A system that trusts the record will order too late for items it thinks it has, and too early for items it thinks it lacks. | Source 21 (one large chain) |
| R-144 | Record errors are caused, not random: more variety, fuller shelves, more deliveries and less auditing all raise them. | Errors are worst exactly where the shop is busiest and most complex. | Source 21 |
| R-145 | Loss runs at about 1.4% to 1.6% of sales at large retailers: about 36% outside theft, 29% staff theft, 27% paperwork and process errors. | Small shops likely differ (owner present, fewer staff) but no small-shop figure was found. | Source 22 (large retailers; the survey's method is disputed) |
| R-146 | Theft in shoe shops has its own patterns: display shoes taken, tags cut off, a customer walking out in new shoes leaving the old pair in the box. Some owners keep left and right shoes in different places to defeat break-ins. | Loss comes as single shoes and box swaps, which also wreck the record. | Source 24 |
| R-147 | Stock goes stale: display fading, yellowing soles, glue failing after years in a hot stockroom, boxes crushed, fashion moving on. | Old stock is worth less for physical reasons, not only because the season ended. | Trade |
| R-148 | Shops with two or three branches move stock between them by car to complete a size for a customer. | Transfers are informal and often unrecorded. | Guess; multi-shop average is Source 1 |
| R-149 | There are several ways out for old stock, each at a different price: mark down on the rack, a tent or sidewalk sale, sell the lot to a closeout buyer for a small fraction of cost, return to the supplier if allowed, give to charity. Wait too long and it has "little or no value" even to closeout buyers. | The value of old stock falls with time, and the exit route is a decision. | Source 39 |
| R-150 | Shops also buy other people's leftovers on purpose (closeouts from the brand) to sell as bargains. A veteran says to work out the markdown you will need before you buy them. | Some "new" stock arrives already old and cheap. | Source 12 |
| R-151 | Core items (the black work shoe, the white nurse's clog) sell all year and can be re-ordered for years. Seasonal and fashion items are bought once. | Two different stock problems in one shop. | Trade |
| R-152 | Holding stock costs money beyond the cash tied up: insurance, storage, handling. | Rarely worked out by the owner. | Source 40 |

## 9. Buying and suppliers

| ID | What is true in a real shop | Why it matters to Jambo | Basis |
| --- | --- | --- | --- |
| R-160 | Most seasonal stock is ordered about six months before it arrives, and up to nine or ten months for some. The trade calls these futures or pre-books. | The biggest decisions are made with no sales data for the new styles at all. | Source 4, Source 13, Source 16 |
| R-161 | Pre-booking earns a better price, delayed payment or free freight. Buying in-season loses "terms, discounts and freight". | The shop is paid to commit early and pays to stay flexible. | Source 16, Source 41 |
| R-162 | Shops that pre-book are served first. Shops that buy in-season get what is left, later. | Being cautious last season makes you short this season. | Source 41, Source 13 |
| R-163 | In-season re-orders depend on the supplier still having the size. "When the vendors are sold out, they're sold out." Owners check supplier websites constantly. | The re-order that a system recommends may be impossible to fill. | Source 4 |
| R-164 | Suppliers deliver late, short and not at all. In 2022 delivery dates were moved by three to six months and products cancelled. One shop said very few of its orders from a major brand were being filled. | Boots that arrive in December instead of September miss the full-price weeks and tie up cash. | Source 13 |
| R-165 | Orders carry a ship window with a cancel date. After it, the shop may refuse the goods. Small shops often accept late goods anyway to keep the relationship. | An order is not one arrival date. It is a window, and a choice at the end of it. | Source 42; the "accept anyway" part is a Guess |
| R-166 | Suppliers set minimums: an opening order and a yearly minimum (one boot company: $2,500 each). Some large brands drop accounts they consider too small. | A shop cannot carry "a little" of a brand. | Source 43, Source 38 |
| R-167 | Shoes often ship in pre-set packs covering the size run, so buying one more 9 means buying a 6 and a 13 too. | Re-ordering the size that sold can create more of the sizes that do not. | Source 16 (prepack ordering); Trade |
| R-168 | Payment terms are 30, 60 or 90 days from invoice, with 1% or 2% off for paying in 10 days, and "dating" that pushes the due date into the selling season (autumn goods due in January). | When a bill is due is negotiated, varies by supplier, and is tied to the season. | Source 10, Source 30, Source 44 |
| R-169 | Each supplier sets a credit limit, and a supplier holds or cancels orders when a shop is past due. Late payment brings fees, a worse relationship and a smaller limit. | Paying one supplier late stops the next delivery from that supplier. | Source 10, Source 43 |
| R-170 | The rep is a person with a quota. The rep suggests the order, pushes new styles, can arrange swaps and extra discounts for good accounts, and visits with samples. | Much of what a shop buys is what the rep put on the order form. | Source 10 ("flexibility on exchanges" for committed accounts, Source 41); Guess for the quota |
| R-171 | Suppliers set a floor on advertised prices and police it. Break it and the account is suspended or closed. Shops complain that brands break their own floor online. | The shop cannot mark down current stock from some brands in public, even when it wants to. | Source 43, Source 28 |
| R-172 | Brands hold back the best colours for their own websites and give independents plain ones, or the reverse: special versions only independents can buy. | The same style is not the same product across channels. | Source 28 |
| R-173 | A shop deals with dozens of suppliers. One dropped more than 40 brands in a year and still traded. | Every supplier has its own terms, minimums, portal and rep. | Source 13 |
| R-174 | Small and fashion shops also buy through wholesale marketplaces that give 60 days to pay and free returns on a first order from a new brand. | Trying a new brand has become cheap, which changes how boutiques take risks. | Source 45 |
| R-175 | Defective pairs go back to the supplier for credit, after a form, a wait and sometimes an argument. The credit is used against the next invoice. | A stream of small credits that the shop must track or lose. | Trade |
| R-176 | Shops plan buying by category of shelf space, not by brand, to be less exposed to one supplier's shortage. | A sign of how unreliable supply is. | Source 13 |
| R-177 | Suppliers raise prices between seasons and on re-orders. | The cost on last season's invoice is not the cost of the next pair. | Source 37 |

## 10. Prices and markdowns

| ID | What is true in a real shop | Why it matters to Jambo | Basis |
| --- | --- | --- | --- |
| R-190 | The starting price is the brand's suggested price for branded goods. The shop does not choose it. The starting margin is roughly half the price. | Price is mostly fixed until markdown time. | Trade; a consultant puts margin after markdowns at 45% to 50%, Source 46 |
| R-191 | Only around half to three quarters of fashion goods sell at full price. The old target was 70% to 75%; many are now near 50%. | Markdowns are a normal, large part of the business, not an exception. | Source 47 (weak sources, fashion in general) |
| R-192 | Markdowns come in steps on a calendar: end of season, January and July, a sidewalk sale, tax-free weekend. | Prices change on dates and by fixed steps. | Source 12; Trade |
| R-193 | The veteran's test for a clearance price: the highest price that will sell it in a reasonable time. Timid first markdowns end as deep ones. | Depth and timing interact. | Source 12 |
| R-194 | Shops promote without changing the ticket: a coupon in the local paper, a loyalty card, buy one get one half off, "tax on us". | The recorded price and the price paid differ. | Source 20; Trade |
| R-195 | Brands' in-season online discounts force the shop to match or lose the sale. | Markdowns the shop did not plan. | Source 28 |
| R-196 | Some stock does not sell at any price in that shop (a 15 narrow). It needs a different exit. | Discounting has a floor of usefulness. | Source 39 |
| R-197 | Markdowns teach customers to wait. | A deeper sale this January lowers full-price sales next December. | Source 30 |
| R-198 | Private-label or imported shoes carry a much higher starting margin and a higher markdown rate. | Margin by product varies widely inside one shop. | Source 7 |

## 11. Money

| ID | What is true in a real shop | Why it matters to Jambo | Basis |
| --- | --- | --- | --- |
| R-210 | The shape of the accounts, from a shoe-retail consultant: margin after markdowns 45% to 50% of sales, running costs 40% to 45%, leaving 3% to 7% before interest, tax and the owner's return. An old trade survey found 3.5% net. | A few points of markdown or loss is the whole profit. | Source 46, Source 5 |
| R-211 | Staff are the biggest running cost (22% to 26% of sales), then the premises. | See R-042. | Source 7 |
| R-212 | Rent is base rent plus the shop's share of the building's taxes, insurance and upkeep, sometimes plus a percentage of sales above a threshold. Leases run for years. | Rent does not fall when sales do, and may rise when they rise. | Source 48 |
| R-213 | Cash runs opposite to stock. Autumn goods are paid for before they are sold. The shop is poorest just before its best season. | Cash trouble peaks at predictable times of year. | Source 2, Source 10 |
| R-214 | Typical small businesses hold under a month of cash. | Little room for a bad month. | Source 49 (a business column citing a general figure) |
| R-215 | Shops bridge the gap with a bank credit line, credit cards, supplier terms, and at the bad end, advances repaid as a cut of daily card sales. | Borrowing costs vary enormously by route. | Source 49 (lender material); Trade |
| R-216 | When cash is short the owner chooses who to pay. Rent, payroll and sales tax come first because the consequences are immediate. Suppliers wait, and the most-needed supplier is paid before the least-needed. | Late payment is a ranking decision, not a single event. | Guess; one closed shop "struggling to pay for the shoes coming in", Source 14 |
| R-217 | Paying early earns 2%; missing that is described by a veteran as a margin leak. | Cash-rich shops earn a better margin on the same goods. | Source 10, Source 30 |
| R-218 | Sales tax collected is not the shop's money, but it sits in the same account until the filing date. | A cash cliff every month or quarter. Owners in trouble spend it. | Trade |
| R-219 | Card sales arrive a day or two later, net of a fee of two to three percent. Disputed charges are clawed back weeks later. | Daily takings and daily cash are not the same number. | Trade |
| R-220 | Gift cards and store credit are cash taken now for stock given later. | Sales in December that are not sales; January "sales" with no cash. | Trade |
| R-221 | The owner takes money out irregularly, pays personal bills from the business and puts personal money in when it is short. | The business's cash is not separate from the household's. | Source 7 (owners not paying themselves); Guess for the rest |
| R-222 | Big one-off costs arrive without warning: the air conditioning fails, a window is broken, the till system raises its fee. | Lumpy costs on top of thin margins. | Guess |
| R-223 | The lease and the bank loan are usually guaranteed by the owner personally, so the owner keeps a failing shop going longer than the numbers justify. | Shops do not close at the moment a model says they are insolvent. | Trade (not checked) |
| R-224 | The books are done monthly or yearly by an outside bookkeeper, so the owner learns the margin weeks after the fact. | The owner steers by the bank balance, not by profit. | Guess; a veteran lists "streamlining financial reporting" as a topic, Source 50 |

## 12. Records

| ID | What is true in a real shop | Why it matters to Jambo | Basis |
| --- | --- | --- | --- |
| R-240 | Many small businesses do not track stock in a system at all. In one supplier-run survey about a fifth used pen and paper, a fifth spreadsheets and 8% nothing. | Among Jambo's target shops, clean stock data is the exception. | Source 51 (vendor surveys, all small businesses) |
| R-241 | Where there is a till system, items are often rung under the wrong size or colour, or under a catch-all "miscellaneous shoe" button when the tag will not scan. | Sales exist with no item attached, and stock records move the wrong way. | Trade; consistent with Source 21 |
| R-242 | The same item has different names in the supplier's catalogue, on the invoice, in the till and on the shelf tag. Suppliers change style numbers between seasons. | Matching records across systems is manual work. | Guess |
| R-243 | Returns without receipts, exchanges rung as a return plus a sale, or as nothing at all when it is an even swap of size. | An even swap changes two stock levels and is often not recorded. | Guess |
| R-244 | Supplier invoices contain errors: wrong price, goods not received, an agreed discount missing. | Unchecked invoices leak margin. | Source 22 (paperwork errors and supplier error are a named share of loss) |
| R-245 | Information is spread over the till, the accounting software, the bank, each supplier's website, email, a paper diary and the owner's head. | No single place holds the truth. | Guess |
| R-246 | Record quality differs by shop by a wide margin, and within a shop it is worst in the busiest weeks. | The data is least reliable when sales are highest. | Source 21 |
| R-247 | A physical count resets the record. The size of the correction is itself information about how the shop is run. | See R-068. | Source 21 (auditing reduces inaccuracy) |
| R-248 | Promotions and manual price overrides are keyed in by hand, so the reason for a low price is lost. | A discount, a staff sale and a damaged pair look the same. | Guess |

## 13. How the parts feed each other

These are the loops I expect in a real shop. Each is a chain of the lines above.

| ID | The loop | Basis |
| --- | --- | --- |
| R-260 | **The cash squeeze.** A slow season leaves stock unsold, so cash is short when the next season's bills fall due, so some suppliers are paid late, so those suppliers hold the next shipment, so the shop is short of new stock, so sales fall again. | Each link has a source (R-164, R-169, R-213); the full chain is a Guess |
| R-261 | **The broken-size spiral.** Best sizes sell first, the style is left with end sizes, customers stop finding their size, sales of the style stall, the owner sees stock on hand and does not re-order, and the style is marked down while the popular sizes were never replaced. | Source 2, Source 23; chain is a Guess |
| R-262 | **The record spiral.** A wrong record says there are two pairs when there are none, so no re-order is made, so the size stays empty for weeks, and the sales history then shows "no demand" for that size. | Source 21 describes the first steps; the last is a Guess |
| R-263 | **The cautious-buyer trap.** After a bad season the owner pre-books less, so the supplier makes less, so in-season fill-ins are not available, so the shop is short in a good season. | Source 13, Source 41 |
| R-264 | **The markdown habit.** Deep sales bring a crowd, the crowd learns to wait, full-price sales fall, margins fall, the owner needs the next sale more. | Source 30; chain is a Guess |
| R-265 | **The staffing loop.** Low profit means fewer hours on the rota, so customers wait and leave, stockroom work slips, records worsen and sales fall. | Guess |
| R-266 | **The good loop.** Paying early earns discounts and the rep's goodwill, which earns first call on hot stock and swaps of slow stock, which lifts margin, which keeps cash ahead. | Source 10, Source 41 |
| R-267 | **The reputation loop.** Having the size brings the customer back and brings their friends. Missing it twice loses them silently. | Guess |

## 14. Over several years

| ID | What is true in a real shop | Basis |
| --- | --- | --- |
| R-280 | A shop's brand list turns over: brands dropped, brands lost, new ones tried. | Source 13 |
| R-281 | The customer base ages with the owner in a comfort shop. | Guess |
| R-282 | Rent steps up at each lease renewal, and a renewal is the usual moment a shop closes or moves. | Guess |
| R-283 | Owners learn, slowly, from visible pain (a season of unsold boots) more than from invisible loss (sizes that were missing). | Guess |
| R-284 | Problems carry over: last year's unsold boots are in this year's stockroom, taking space and cash from this year's buy. | Source 2 |
| R-285 | Successful independents grow by opening or buying a second and third shop. | Source 7, Source 1 |
| R-286 | The owner's energy fades. The last five years before retirement look different from the first five. | Guess |

---

## Sources

Checked on Dec 30, 2026. "Vendor" means the source sells something related, so its numbers lean its way.

1. VerticalIQ industry profile, "Shoe Stores", summarising the National Shoe Retailers Association survey. https://verticaliq.com/product/shoe-stores
2. Alan Miklofsky (a shoe retailer of 40 years, now a consultant), "Managing the Cash Intensity of the Shoe Business", Oct 2024. https://sites.google.com/view/alanmiklofskypersonalwebsite/shoe-store-processes/inventory-management
3. Golf-shop and outdoor-specialty cost-of-doing-business summaries. https://www.repspark.com/blog/what-a-golf-shops-numbers-actually-look-like and https://sgbonline.com/?p=7280
4. Footwear News via Yahoo, "The Shipping Crisis Is Pummeling the Footwear Industry, But Independent Shoe Stores Might Be Hurting the Most", Aug 2021. https://www.yahoo.com/now/shipping-crisis-pummeling-footwear-industry-203418416.html
5. Michigan Retailers Association, "Defining a good profit margin" (reports the 1999 shoe retailers' survey). https://www.retailers.com/news/2015/01/defining-good-profit-margin
6. US Bureau of Labor Statistics, survival of business establishments. https://www.bls.gov/opub/ted/2024/34-7-percent-of-business-establishments-born-in-2013-were-still-operating-in-2023.htm and https://www.bls.gov/opub/ted/2018/18-percent-of-businesses-opening-in-march-1994-remained-open-as-of-march-2017.htm
7. Alan Miklofsky, "Know Your Numbers", Footwear Insight, Jul 2023. https://www.formula4media.com/articles/know-your-numbers
8. Footwear Insight, "Should You Pay Your Shoe Sales Staff Commissions?". https://www.formula4media.com/articles/should-you-pay-your-shoe-sales-staff-commissions
9. Gallup (2005) and SCORE summaries of small-business owner hours and holidays. https://news.gallup.com/poll/18088/Work-Labor-Love-SmallBusiness-Owners.aspx and https://www.score.org/blog/how-hard-small-business-owners-work
10. Alan Miklofsky, "Vendor Credit Lines for Retail Shoe Store Businesses", Oct 2024. https://sites.google.com/view/alanmiklofskypersonalwebsite/shoe-store-finances/vendor-credit-lines
11. Alan Miklofsky, "Markdown Strategies" (read as a search summary only; the page body did not load). https://sites.google.com/view/alanmiklofskypersonalwebsite/shoe-store-merchandising/markdown-strategies
12. Alan Miklofsky, "Proper Clearance Sale Strategy & Tactics", Footwear Insight, Mar 2023. https://www.formula4media.com/articles/proper-clearance-sale-strategy-tactics
13. Footwear Insight, "The Balancing Act Continues", Mar 2022. https://www.formula4media.com/articles/the-balancing-act-continues
14. Local news reports of long-running shoe shops closing, including https://www.10tv.com/article/news/local/upper-arlington-shoe-browns-shoes-store-lacing-up-after-6-decades-of-business/530-823bde3e-2494-4691-aae4-70c3e9e3c564 , https://news.yahoo.com/longtime-newport-news-shop-adams-173600655.html , https://lostcoastoutpost.com/2023/may/26/plaza-shoe , https://www.timesfreepress.com/news/2021/apr/06/sears-shoe-store-closing-after-55-years/
15. Footwear News via Yahoo, retailers at the Atlanta Shoe Market, 2024. https://www.yahoo.com/lifestyle/retail-execs-sound-off-economy-133000344.html
16. Trade reports on pre-booked and in-season buying. https://sgbonline.com/?p=25674 , https://retailwire.com/?p=8707 (search summary only; the page refused the reader) and https://www.repspark.com/mastering-footwear-pre-books-sizing-prepacks (vendor)
17. Retail staff turnover. https://www.fountain.com/posts/employee-retention-in-retail (vendor) and https://yoobic.com/blog/employee-retention-in-retail/ (vendor, quoting the government's separations figures)
18. Research and trade pieces on supplier-paid staff bonuses. https://www.business.uconn.edu/wp-content/uploads/sites/969/2016/01/SPIFF-Paper-Gu-and-Liu-2018.pdf and https://towson.edu/news/2021/marketing-sales-research.html
19. Perdikaki, Kesavan and Swaminathan, "Effect of Traffic on Sales and Conversion Rates of Retail Stores". https://pubsonline.informs.org/doi/fpi/10.1287/msom.1110.0356
20. Alan Miklofsky, "Key Sales Metrics to Track and Why They Matter", Oct 2024. https://sites.google.com/view/alanmiklofskypersonalwebsite/shoe-store-sales/key-sales-metrics ; conversion claim from https://financialmodelslab.com/products/shoe-store-kpi-metrics (vendor, unsourced)
21. DeHoratius and Raman, "Inventory Record Inaccuracy: An Empirical Analysis", Management Science 2008. https://ideas.repec.org/a/inm/ormnsc/v54y2008i4p627-641.html ; summary at https://www.chicagobooth.edu/review/first-measure-then-manage
22. National Retail Federation, National Retail Security Survey 2023. https://nrf.com/research/national-retail-security-survey-2023 ; breakdown reported at https://www.nbcdfw.com/news/business/money-report/retail-theft-isnt-actually-increasing-much-major-industry-study-finds/3346565/ ; internal theft case size at https://www.asisonline.org/security-management-magazine/articles/2023/12/retail-theft/internal-theft-sours-retail-relationships/
23. UCLA Anderson Review on size substitution in footwear. https://anderson-review.ucla.edu/if-shoe-shoppers-will-accept-a-half-size-difference-how-should-merchants-adjust-inventory ; and https://discovery.ucl.ac.uk/id/eprint/10220174/1/Akchen_Caro_On-Size-Substitution.pdf
24. Shoe theft and stockroom reports. https://www.cbsnews.com/newyork/news/city-store-owners-combat-thieves-making-off-with-display-shoes/ , https://www.theblaze.com/news/texas-shoe-store-robbery-single-shoes , https://www.yahoo.com/news/articles/biggest-culprit-shrink-store-probably-122400089.html , https://www.zebra.com/ap/en/blog/posts/2026/the-32m-size-9-the-hidden-cost-of-inaccurate-inventory.html (vendor)
25. Alan Miklofsky, "Count and Fill: Optimizing Shoe Store Inventory Management", Oct 2024. https://sites.google.com/view/alanmiklofskypersonalwebsite/shoe-store-processes/count-and-fill
26. Running-store special-order policies. https://www.fleetfeet.com/s/hoboken/faq/do-you-do-special-orders
27. Surveys on missing sizes. https://www.mondaq.com/unitedstates/consumer-law/1780046/stockouts-surge-as-major-cause-of-abandoned-footwear-purchases-with-65-of-consumers-unable-to-find-their-size and https://www.supplychainbrain.com/articles/12319-report-out-of-stocks-met-many-in-store-shoppers-this-holiday-season-drove-them-to-competitors
28. Footwear Insight, "Retailers Weigh in on How Brands Can Reduce DTC Friction", Oct 2024. https://www.formula4media.com/new-articles/retailers-weigh-in-on-how-brands-can-reduce-dtc-friction
29. Circana on back-to-school footwear. https://www.circana.com/post/stepping-into-back-to-school-2024-expectations-for-the-footwear-industry and https://chainstoreage.com/circana-what-retailers-can-expect-back-school-footwear-sales
30. Alan Miklofsky, "Discounts vs. Dating", Oct 2024. https://sites.google.com/view/alanmiklofskypersonalwebsite/shoe-store-finances/discounts-vs-dating
31. National Retail Federation, 2025 returns. https://nrf.com/media-center/press-releases/consumers-expected-to-return-nearly-850-billion-in-merchandise-in-2025
32. Federal Reserve payment diary and Pew's reading of it. https://www.frbservices.org/news/fed360/issues/060325/cash-2025-findings-diary-consumer-payment-choice and https://www.pewresearch.org/short-reads/2026/09/30/from-cash-to-credit-how-americans-payment-methods-have-changed-in-the-past-decade/
33. Shoe-size distribution pieces. https://pmc.ncbi.nlm.nih.gov/articles/PMC7168744/figure/fig0003 and https://climbtheladder.com/what-size-shoe-sells-the-most-market-demand-analysis/
34. Tax-refund season and income split. https://sgbonline.com/how-bad-was-the-tax-refund-delays/ , https://finance.yahoo.com/news/shoe-carnival-ceo-upbeat-shoe-193221372.html , https://www.aol.com/finance/academy-sports-aso-q4-2025-153915168.html
35. Weather and cold-weather goods. https://fortune.com/2015/12/16/retail-warm-weather/ , https://www.businessinsider.nl/warmer-than-expected-fall-weather-is-hurting-retailers-that-sell-coats-and-boots , https://www.retaildive.com/news/dsw-footwear-sales-stumble-consumers-drag-feet-Q3/876673/
36. The 4% to 8% lost-sales estimate from the ECR industry group, as quoted in the Zebra article in Source 24.
37. Tariffs in 2025. https://www.pymnts.com/?p=3035425 and https://www.spglobal.com/market-intelligence/en/news-insights/research/2025/08/tariff-marathon-sports-shoes-adapt
38. A large brand cutting and then rebuilding wholesale accounts. https://retailwire.com/?p=126413 , https://frontofficesports.com/nike-cuts-ties-with-retailers/ , https://www.retailtouchpoints.com/news/nike-ramps-up-embrace-of-wholesale-channel/152901/
39. Closeout buyers. https://merchandiseusa.com/faq.php and https://thecloseoutbuyer.com/?p=6538 (both vendors)
40. Alan Miklofsky, "Inventory Turn", Oct 2024. https://sites.google.com/view/alanmiklofskypersonalwebsite/shoe-store-merchandising/inventory-turn
41. Alan Miklofsky, "The Strategic Advantage of Future Orders for Independent Shoe Retailers", Mar 2026. https://sites.google.com/view/alanmiklofskypersonalwebsite/shoe-store-merchandising/the-strategic-advantage-of-future-orders-for-independent-shoe-retailers
42. Ship windows and cancel dates. https://www.spscommerce.com/community/articles/a-fashion-supply-chain-glossary-for-retail-compliance-and-apparel-terminology and https://racklify.com/encyclopedia/what-is-a-cancel-date-on-a-retail-purchase-order/
43. Rocky Brands authorised dealer packet (minimums, past-due holds, price floor). https://www.rockybrands.com/docs/marketing-resources/doing-business-with-rocky-brands/Business-Documents/rocky-brands-authorized-dealer-packet.pdf
44. Payment terms explained. https://www.repspark.com/wholesale-payment-terms-explained-net-30-net-60-more (vendor) and https://www.shopify.com/blog/early-payment-discount
45. Faire's terms for retailers. https://www.faire.com/support/retailers and https://faire.com/how-faire-works
46. A shoe-retail consultant's expense page, read as a search summary only (the page body did not load). https://sites.google.com/view/alanmiklofskypersonalwebsite/shoe-store-finances/shoe-store-expense-control
47. Full-price selling in fashion. https://eightx.co/blog/apparel-markdown-strategy and https://www.theindustry.fashion/why-markdown-management-has-become-fashion-retails-most-urgent-conversation/ (both weak: advisory blogs)
48. Retail lease structures. https://www.crexi.com/insights/what-leasing-a-retail-space-actually-costs and https://www.loopnet.com/cre-explained/finance/percentage-lease/
49. Small-business cash. https://www.entrepreneur.com/money-finance/your-business-idea-isnt-failing-your-cash-flow-strategy/504410 and https://www.crestmontcapital.com/blog/seasonal-business-cash-flow-survey-2026 (lender)
50. The topic list of the consultant's site in Source 2 (titles only).
51. Small-business stock tracking surveys. https://www.supplychaindive.com/news/small-business-supply-chain-inventory-management/434772/ and https://www.capterra.com/resources/inventory-management-excel/ (vendors)

### What I looked for and did not find

- The shoe retailers' trade association's own current figures for margin, stock turn and sales per square foot. They are in a paid report.
- Any measured share of visitors who buy in an independent shoe shop.
- Any measure of stock loss, record accuracy or returns in *small* shops. Every hard number is from large chains.
- The government's survival figures for retail alone (the table exists; the search did not return its numbers).
- Typical rent as a share of sales for a shoe shop.

These gaps are themselves a finding: the numbers a simulator most needs for small shops are the ones nobody publishes. They have to come from real retailers.
