# Register part 09: what is switched off, what the code calls interim, and a map of the brief

This part has two jobs.

1. **Entries with the prefix OFF**: rules that are built but not at work in the audited world, and rules the code itself marks as stop-gaps.
2. **The map**: every item the audit brief lists under its areas A to P, with one line saying whether the simulator has it and which register entries describe it. Use it to look anything up.

How to read an entry is in `00-README.md`. File paths are under `ml/src/jambo_ml/simulate/`.

---

## The short version

- The world has **97 switches and dials**. The audited configuration, `EVERYTHING`, turns on 68 that are off by default and leaves the rest at defaults that are already "on". Only **three built rules are left off**: "one back" (OFF-002), a brand selling out of a seasonal hit (OFF-003) and a credit line (FIN-032). One dial is left "not chosen" (OFF-004).
- Running the simulator **without** naming a configuration gives a much simpler world than the one audited here (OFF-001).
- The code marks **36 places as "INTERIM"** and says **"OUR ASSUMPTION" in 53 of its files**. OFF-006 lists the interim rules that are at work.
- Of the 16 areas in the brief, one is **wholly absent: employees (area C)**. Daily operations as work (area D) are nearly absent: nothing in a shop takes time or labour. The strongest areas are suppliers (I), money (K) and stock records (H and L).

---

## Switched off, or only a dial

### OFF-001 · The audited world is one named setting of 97 switches, and the default is a different, simpler world

- **Assumes:** A "world" is a list of 97 options. Which list is used decides what kind of shops exist.
- **How it works:** The options live in one record. Most are on/off. The audit lane keeps a named list, `EVERYTHING`, which was used for the 128 shops the founders were asked to judge. Compared with a bare default, `EVERYTHING` switches on 68 options. The other 29 are the same in both: 22 are basic effects that default to on (seasons, trends, markdowns, offers, buying, returns, losses and so on) and 7 are covered below (three rules left off and four dials left at "none").
- **Numbers:** 97 options. 68 changed from default. 3 built rules off. With defaults alone there are no rent or wages, no owner's pay, no closing, no supplier habits, no wrong boxes, no stock-count habits, no shopper kinds, no new openings, and shops of 6 to 24 styles.
- **Variation:** None: one list for all 128 shops.
- **Over time:** Fixed for a run.
- **Basis:** Structural. Each option was added off by default so that older runs keep their results.
- **Where:** `assembly.py` · `WorldOptions`; `audit/dice.py` · `FOR_TRAINING`, `WITH_HABITS`, `WITH_SHOPS`, `EVERYTHING` (line 84).
- **Example:** Someone runs the simulator's ordinary command with no options and reads the result as "the simulator". They are looking at a world with no rent and no shop that can ever close.
- **May be unrealistic:** Not a realism matter. It is a risk of confusion: this register describes `EVERYTHING` at commit `b289c9c` and nothing else. No final dataset has been made, and the list used for one may differ.
- **Cannot represent:** Not applicable.
- **If wrong, affects:** Any statement about "what the simulator does" that does not name the configuration.
- **Validate:** Low.
- **Ask:** None. A point for the founders: write down which list a dataset is made from.
- **Status:** Active.

### OFF-002 · "One back": half of owners would reorder exactly one pair after a single sale

- **Assumes:** Some owners, on selling one pair of an item, buy one pair back and no more, where others buy for the weeks ahead as if sales would continue at that rate.
- **How it works:** When on, each owner draws once whether they are a "one back" owner. For such an owner a single sale leads to a reorder of one unit. It keeps the shelves of small shops level and leaves more customers without their size.
- **Numbers:** Half of owners.
- **Variation:** By owner.
- **Over time:** No.
- **Basis:** Engineering judgement. The builders' notes say Shaurya decided it should be built, and that it "stays off in the first dataset" because the cautious-refill rule (OWN-010) "does what Ishnoor described".
- **Where:** `world/level_shelves.py` · `ONE_BACK`, `puts_one_back`; `world/buying.py` · `Buyer.one_back`; `ml/docs/world/LEVEL-SHELVES.md`.
- **Example:** A shop sells its one pair of a sandal in 7. A "one back" owner orders one pair. Another owner orders three, expecting more to sell.
- **May be unrealistic:** As a habit of real small shops it is plausible, and in the audited world a near relative is active (nine owners in ten refill cautiously until an item proves itself, OWN-010).
- **Cannot represent:** Not applicable.
- **If wrong, affects:** Little while it is off.
- **Validate:** Low.
- **Ask:** "If you sell the one pair you had of a size, do you buy one back, or more?"
- **Status:** Built, off.

### OFF-003 · A brand running out of a seasonal hit in its season

- **Assumes:** When a seasonal shoe is a hit, the brand has often sold out of it too, the more so the more it is truly wanted.
- **How it works:** When on, a refill of a seasonal shoe in its season meets one answer for that shoe and season. For a shoe of ordinary appeal the brand has every size 60% of the time; for one twice as wanted, about 46%. Otherwise the shoe is gone in every size 40% of the time, and for the rest each middle size is still there 25% of the time and each end size 75%. First buys and orders placed ahead of the season are never refused.
- **Numbers:** As above (`FULL_RUN` 0.6, `WANTED_ELSEWHERE` 0.8, `ALL_GONE` 0.4, `CORE_LEFT` 0.25, `ENDS_LEFT` 0.75).
- **Variation:** By shoe and season.
- **Over time:** One answer per season.
- **Basis:** Founder: estimate for the idea ("of the first, 2 to 5 of 10 soon get a full run of the core sizes, and the others get scraps or nothing", 30 Dec 2026). Engineering judgement for every number. The builders' notes say it "stays off" until a shop owner answers how often a brand still has all sizes of a seasonal shoe that sells as planned, and that on their count 37 of 100 big hits got a full core run within four weeks without it.
- **Where:** `world/hits_again.py` · `brand_has`; `assembly.py` (the `wanted_truly` argument); `ml/docs/world/HITS-AGAIN.md`.
- **Example:** With the rule off, an owner who chases a runaway boot in November is refused only for the general reasons in SUP-022 and SUP-023, which have nothing to do with how popular the boot is.
- **May be unrealistic:** With it off, what a supplier has never depends on demand (SUP-024). The scarcity of exactly the shoe everyone wants, which is the usual experience of a hit, is missing from the audited world.
- **Cannot represent:** While off: allocation of a hot style, a brand favouring bigger accounts.
- **If wrong, affects:** How often chasing a hit pays (OWN-022), and so what a model learns about reordering winners.
- **Validate:** High.
- **Ask:** "When a seasonal style takes off, how often can you get a full size run again that season?"
- **Status:** Built, off.

### OFF-004 · The share of shops whose customers respond to a deep discount is left at the builders' default

- **Assumes:** A dial exists to set, for a whole run, the chance that a shop's ordinary customers react to a deep discount at all. Nobody has chosen a value.
- **How it works:** Left at "none", each shop draws with the built-in chance. CUST-007 describes the result: in most shops the ordinary customer does not respond to a discount.
- **Numbers:** Built-in chance 37.5% with shop-specific product rules on (as audited), 50% without. The code comment says "nobody has chosen a number yet".
- **Variation:** By shop.
- **Over time:** No.
- **Basis:** Placeholder.
- **Where:** `assembly.py` · `WorldOptions.markdown_response_share`; `world/markdown.py` · `markdown_profile`; `ml/docs/world/MARKDOWN-SHARE.md`.
- **Example:** Set to 1.0, every shop's customers would respond to deep markdowns. At the default, most do not.
- **May be unrealistic:** See CUST-007. This number decides how well markdowns work across the whole world, and it is an unchosen default.
- **Cannot represent:** Not applicable.
- **If wrong, affects:** Every markdown and clearance result, and any markdown advice tested here.
- **Validate:** High.
- **Ask:** "When you take 30% off a slow style, does it actually start to sell?"
- **Status:** Active at its default. The dial itself is unused.

### OFF-005 · Two simple reorder rules, and two test dials, exist for comparisons and are not used

- **Assumes:** For experiments, the owner's reorder rule can be swapped for a simple one, the opening stock can be scaled, and every shop can be given the same number of styles.
- **How it works:** "Last month": every 28 evenings, reorder what sold in the last 28 days. "Weeks of stock": every evening, top up to six weeks of recent sales. Under either, first buys, counts and markdowns stay with the world's owner. The stock multiplier scales opening units ("what if the same customers had met another stock?"). A fixed style count overrides each shop's own range.
- **Numbers:** `WEEKS_OF_STOCK` 6. Stock multiplier 1.0 (no change). Style count: not set. Reorder rule: "owner".
- **Variation:** None.
- **Over time:** No.
- **Basis:** Engineering judgement ("an assumption, chosen by us and not measured in any store").
- **Where:** `assembly_buying_rules.py` · `_last_month`, `_weeks_of_stock`; `assembly.py` · `WorldOptions.buying_rule`, `stock_multiplier`, `styles`.
- **Example:** To ask "would a simple six-weeks rule have done better than this owner?", the same shop with the same customers can be run under both.
- **May be unrealistic:** Not a realism matter. These are tools.
- **Cannot represent:** Not applicable.
- **If wrong, affects:** Nothing in the audited world.
- **Validate:** Low.
- **Ask:** None.
- **Status:** Built, off.

### OFF-006 · Rules the code itself marks as interim

- **Assumes:** Several rules of the owner's evening were written as stop-gaps "until the world generates them", and are still at work.
- **How it works:** Each run's private settings carry a note, "INTERIM: chosen by the runtime", and the list below. The word appears 36 times in five files. Some early interim numbers have since been replaced by drawn habits (how records are kept, REC-002 to REC-006; days to pay, SUP-025). The rules in the table have not.
- **Numbers:**

| Interim rule, in the code's words | Entry |
| --- | --- |
| "Rent and wages first, then the undisputed part in full, from the due day on, once cash covers it, oldest first." Bills are paid in full or not at all, the same evening | FIN-012 |
| "Every proposal is accepted": the owner takes every markdown the rule proposes, and a markdown ends "when the system says the last unit is gone" | OWN-025, OWN-028 |
| How often an owner thinks about an offer, and the first day they do | OWN-030 |
| "A bill that is too low is paid as it is, and nobody asks for the rest" | SUP-027 |
| A bill is compared with what was typed in; the item is counted the morning after | SUP-028 |
| "Every bill that is late is paid with a new loan on the evening it comes in" (when a rescue loan is granted) | FIN-022 |
| A carton is taken only when it costs no more than the single-size orders it replaces | SUP-007 |
| A count the rule asks for is made only if the item was not counted lately | REC-011 |
| A pair is put back "after each wish", though a customer with two wishes is still in the shop | REC-008 |
| Asking for time "is over in one evening" | FIN-028 |
| No shop opens with less money than two units of every size cost (now only a planning figure) | FIN-002 |

- **Variation:** Mostly none: these are rules, the same for every owner.
- **Over time:** No.
- **Basis:** Placeholder, by the code's own word.
- **Where:** `assembly_back_office.py` (18 marks) · `interim_settings` and the functions named in the entries; `troubles.py` (12, mostly superseded); `assembly.py` (3); `record_habits.py` (2); `core/store_run.py` (1).
- **Example:** No owner ever says "no, I'll keep that one at full price a bit longer" to a markdown their own rule proposes.
- **May be unrealistic:** Each is discussed in its own entry. Together they mean that the parts of the owner's evening least thought through are paying bills and accepting markdowns.
- **Cannot represent:** See each entry.
- **If wrong, affects:** See each entry.
- **Validate:** Medium (as a group).
- **Ask:** See each entry.
- **Status:** Active.

---

## The map: every item in the brief, and where it stands

Status words are those of `00-README.md`: **Active**, **Active in some shops**, **Partial**, **Built, off**, **Absent**. "Emerges" means no rule creates it, but it happens as a result of other rules. Every "Absent" here rests on an entry that says how it was checked.

### A. Store characteristics

| Item in the brief | Status | What the simulator has | Entries |
| --- | --- | --- | --- |
| Types of stores | Active | Two: footwear (78 of the 128) or apparel (50). No mixed shop | SHOP-001 |
| Store size and physical capacity | Partial | Size is footfall and number of styles. No floor area, no stockroom, no limit on stock | SHOP-005, SHOP-009, SHOP-010, CAT-001, RUN-015 |
| Location and neighbourhood | Absent | A time zone and a currency only | SHOP-002, SHOP-013, ENV-017 |
| Urban, suburban, rural, tourist | Absent | | SHOP-013 |
| Customer demographics | Absent | Only a mix of sizes worn | SHOP-008, CUST-001, CUST-030 |
| Local purchasing power | Absent | | ENV-016, CUST-008 |
| Store age and maturity | Partial | "Existing" or "new opening" (31 of 128); a new shop builds footfall over 3 to 18 months. No age otherwise | SHOP-011, ENV-015 |
| Independent versus multi-location | Absent | One business is one shop | RUN-002 |
| Number of products and variants | Active | | CAT-001 to CAT-004 |
| Positioning and price segment | Partial | Cheap, middling or dear, but the level changes nothing for customers | PRC-001, CUST-008 |
| Physical layout and storage | Absent | | RUN-015, SHOP-013 |
| Competition and neighbours | Absent | | SHOP-013, TRAF-006 |
| Successful versus struggling stores | Emerges | From the owner's eye for stock, a misjudged footfall, costs and luck. No trait called quality | CAT-006, CAT-008, DEM-014, FIN-004, FIN-006 |
| Openings, closures, survival | Active | New openings; closing for unpaid rent or wages, or on purpose. Builders' count: 26 of 128 close | SHOP-011, FIN-015, FIN-031, RUN-016 |

### B. Store owner behaviour

| Item in the brief | Status | What the simulator has | Entries |
| --- | --- | --- | --- |
| Different types of owners | Active | A "careful" score that bends about fifteen habits; three kinds of pay; four tempers in trouble | OWN-005, FIN-016, FIN-019 |
| Experience and competence | Partial | Fixed skills: an eye for what sells, a partly wrong idea of sizes and of footfall, a view of the seasons. No years of experience | CAT-006 to CAT-008, OWN-018, OWN-024 |
| Risk appetite | Partial | A safety margin, cautious refills, ordering against sales not yet made | OWN-006, OWN-010, SUP-029 |
| Financial discipline | Active | Money kept back for rent and payday; pay taken or not | FIN-013, FIN-016 to FIN-018 |
| Purchasing habits | Active | | OWN-006 to OWN-015 |
| Decision-making processes | Active | Fixed rules, one person | OWN-001 |
| Frequency of reviewing inventory | Active | Every 1 to 21 days, some skipped; counts | OWN-008, REC-010, REC-011 |
| Intuition versus records | Partial | Records only, plus changes "by hand" to a round number or a pack more or less. No outside information | OWN-002, OWN-012, RUN-020 |
| Emotional attachment to products | Absent | Nearest: a quarter of items are never marked down, by a die | OWN-026 |
| Overconfidence and optimism | Partial | Footfall and sizes misjudged at opening; a new shop signs a lease for hoped-for sales | CAT-006, CAT-007, FIN-004 |
| Fear of running out | Partial | The safety margin; keeping one pair of any size that has sold | OWN-006, OWN-011 |
| Reluctance to admit mistakes | Partial | Waiting before a markdown; noticing trouble late | OWN-025, FIN-019 |
| Supplier relationships and loyalty | Absent | Only a supplier's trust after late payment | SUP-030, SUP-031 |
| Negotiation | Absent | Except asking for time and for lower rent, each a throw of dice | FIN-028, FIN-030 |
| Resistance to markdowns | Active | | OWN-025 to OWN-029 |
| Personal withdrawals | Active | | FIN-016 to FIN-018, FIN-021 |
| Forgetfulness and procrastination | Partial | Some reviews are skipped. Nothing is ever forgotten | OWN-008, RUN-007 |
| Fatigue and decision overload | Absent | | RUN-007 |
| Learning from mistakes | Partial | Learns each supplier's real wait, how a seasonal item sold last season, and when a "seasonal" style is really core. Habits never change | OWN-007, OWN-020, OWN-021 |
| Behaviour under financial pressure | Active | | FIN-008, FIN-019 to FIN-031 |
| Changes in behaviour over time | Absent | Every trait is fixed for the run | OWN-005, REC-016 |
| Absence, illness, holidays | Absent | | RUN-007 |
| Delegation and trust in employees | Absent | | OWN-001, FIN-007 |

The brief's four questions. **Persistent personalities?** Yes: every owner trait is drawn once and kept. **Can the same owner be inconsistent?** Only by dice: a skipped review, an order changed by hand, a markdown drawn per item. There is no mood, tiredness or bad week. **Can a competent owner make a terrible decision?** There is no rule for a blunder. Bad outcomes come from fixed wrong beliefs (CAT-006 to CAT-008) and from luck. **Can two owners in identical circumstances differ?** Yes, by every trait in part 05. The ranges there say by how much.

### C. Employees and human operations

**No employee exists in the simulator.** Staff are one wage bill (FIN-006, FIN-007). Every item below is Absent unless the table says otherwise. The search that showed this is in FIN-007.

| Item in the brief | Status | What stands in for it | Entries |
| --- | --- | --- | --- |
| Number of employees, identities, skill, schedules, attendance, breaks, turnover, hiring, training, productivity, fatigue, incentives, selling ability, product knowledge, service quality, conflicts, handovers, behaviour when the owner is away | Absent | Nothing | FIN-007 |
| Ability to locate stock | Absent | Every pair is found at once, unless it is in the wrong box | RUN-015, REC-008 |
| Mistakes in billing and data entry | Partial | Fixed rates per shop for wrong rings and mistyped deliveries, tied to no person | REC-004, REC-007, REC-016 |
| Failure to record transactions | Partial | Sales keyed in a day late. None is ever lost | REC-006, REC-017 |
| Theft and dishonest behaviour | Partial | Units vanish at a per-shop rate. Nobody is the thief | REC-002, REC-003 |
| Informal discounts | Absent | | RUN-011 |
| Handling several customers at once; capacity when busy | Absent | Every customer is served at once | RUN-010 |
| Cost of staff | Active | Wages as a share of usual sales; hours cut in a bad patch at no cost in sales | FIN-006, FIN-008 |

The brief asks whether employees are simulated as individuals or approximated. Neither, mostly: they are a cost. Their mistakes are approximated by shop-wide rates. Their effect on sales, service and stock handling is not represented at all.

### D. Daily store operations

| Item in the brief | Status | What the simulator has | Entries |
| --- | --- | --- | --- |
| Opening and closing hours | Active | One opening and one closing hour per shop | SHOP-004 |
| Differences by day of week | Partial | Footfall differs by weekday; hours do not. One shop in five shuts one weekday | ENV-005, ENV-011, SHOP-007 |
| Early closing and late opening | Absent | | SHOP-004 |
| Holidays and unexpected closures | Active | | ENV-003, ENV-006 |
| Morning preparation, cleaning, merchandising | Absent | "Morning" is one instant | RUN-005, RUN-006 |
| Receiving and unpacking | Absent as work | A box is shelved and booked the instant the doors open | REC-005 |
| Locating products; moving between shelf and storage | Absent | | RUN-015 |
| Serving customers | Partial | Instant, unlimited | RUN-009, RUN-010 |
| Queues and checkout delays | Absent | | RUN-010 |
| Returns and exchanges | Active | | RUN-012, CUST-023 to CUST-027 |
| End-of-day reconciliation; cash counting | Absent | Takings are in the bank at once; the till is never counted | FIN-001 |
| Administrative work | Absent as work | Bills are checked perfectly, in no time | SUP-028 |
| Ordering and supplier communication | Partial | Ordering is detailed. Communication is one message, when a supplier has none left | OWN-006 to OWN-015, OWN-034, SUP-020 |
| Stock counting | Active | Takes no time and is never wrong | REC-010 to REC-013 |
| Tasks delayed because the shop is busy | Absent | | REC-016 |
| Quiet days versus chaotic days | Partial | Footfall varies a great deal. Nothing else about the day does | TRAF-003, ENV-007 |

The brief asks whether time, labour and capacity constrain what a shop can do. **They do not.** Money is the only constraint in this world.

### E. Customer behaviour

| Item in the brief | Status | What the simulator has | Entries |
| --- | --- | --- | --- |
| How customers are generated | Active | A daily number of visits, each independent | TRAF-001, CUST-001, CUST-002, CUST-028 |
| Why they visit this store | Absent | | TRAF-006 |
| Demographics and preferences | Partial | A size, a first choice, and up to five "kinds" | CUST-003, CUST-004, CUST-010 to CUST-014 |
| Repeat customers and loyalty | Absent | Except coming back once for a size that was gone | CUST-001, CUST-022 |
| Browsing versus intent | Active | A share of visitors want to buy; some only try on | CUST-002, CUST-015 |
| Individual budgets | Absent | | CUST-008, CUST-030 |
| Price sensitivity | Partial | Response to discounts, by shop and by kind. The price level itself has no effect | CUST-007, CUST-008, CUST-011 |
| Brand preferences | Absent | A customer wants an item, not a brand | DEM-001, CUST-012 |
| Style, colour and size preferences | Active | | CUST-004, DEM-002 to DEM-004, SHOP-008 |
| Impulse purchases | Absent | | CUST-029 |
| Group and family shopping | Absent | | CUST-003 |
| Buying several items | Active in some shops | A second wish in the same visit | CUST-016 |
| Cross-selling, complementary products | Absent | The second wish is unrelated to the first | CUST-016, DEM-004 |
| Trying before buying | Partial | Try-on-only visitors; styles that run small or large | CUST-015, CUST-018 |
| Patience | Partial | Waiting for a markdown; coming back for a size. No waiting to be served | CUST-021, CUST-022, RUN-010 |
| Bargaining | Absent | | RUN-011 |
| Substitution | Active | | CUST-006, CUST-017 |
| Response to an unavailable size | Active | Substitute, next size, leave, stop asking, or come back | CUST-006, CUST-017, CUST-019, CUST-022 |
| Response to poor service | Absent | | FIN-007 |
| Leaving without buying | Active | Hidden from the shop | OBS-010 |
| Going to a competitor | Absent | They simply leave | CUST-030, SHOP-013 |
| Returning another day | Active in some shops | | CUST-022 |
| Returns and exchanges | Active | | CUST-023 to CUST-027 |
| Dissatisfaction, word of mouth, reputation after stock-outs | Active in some shops | One rule: sending people away keeps others at home for a while | CUST-020 |

The brief asks whether customers have identities, memories and changing preferences. **No.** A customer is one anonymous visit (CUST-001). The only memories are the shop's "name" for letting people down (CUST-020), a list of people who will come back for a size (CUST-022), and a pool who wait for a markdown (CUST-021).

### F. Demand generation

| Item in the brief | Status | What the simulator has | Entries |
| --- | --- | --- | --- |
| How demand originates; baseline | Active | Visits × share who want to buy × choice of item by its appeal | SHOP-005, CUST-002, CUST-004, DEM-002 |
| Product popularity | Active | A fixed appeal per style and colour, more or less unequal by shop | DEM-002, DEM-003 |
| Demand variability | Active | | TRAF-001, TRAF-003, ENV-007, ENV-012 |
| Seasonality | Active | A yearly wave per shop, five trading seasons, seasonal items | TRAF-002, ENV-008 to ENV-010, DEM-009, DEM-012 |
| Trends and fashion cycles | Active in some shops | Short trends in half the shops; a regional price mood | DEM-010, DEM-011 |
| Product launches | Active | Collections on fixed dates; wanted from the first minute | CAT-009, DEM-017 |
| New-product uncertainty | Partial | Appeal is hidden from the owner, who has an "eye" of varying quality | CAT-008, OWN-016, OWN-017 |
| Product ageing | Active | Four life stories | DEM-005 to DEM-008, DEM-021 |
| Cannibalisation | Partial | A wider range lifts buyers with diminishing returns, so new styles share them | DEM-013 |
| Relationships between products | Absent | Even two colours of a style are strangers. Trend groups are the exception | DEM-004, DEM-011 |
| Relationships between sizes and colours | Partial | Sizes through who wears what, and the next-size rule. Colours: none | SHOP-008, DEM-015, CUST-017, DEM-004 |
| Unpredictable spikes | Partial | In footfall, and in trend groups. No single product goes viral | ENV-007, DEM-011 |
| Structural changes | Active | Slow growth or fading; a lasting loss in three shops in ten; a new shop's ramp. None has a cause | ENV-012, ENV-014, ENV-015 |
| Temporary versus permanent changes | Active | Both kinds exist | ENV-007, ENV-014 |
| Preferences changing over time | Partial | Price mood and trends | DEM-010, DEM-011 |
| Viral and social-media trends | Absent | | DEM-011 |
| Demand lost to missing stock | Active | | CUST-006, RUN-019 |
| Demand never observed | Active | | OBS-010 |
| True demand versus recorded sales | Active | | OBS-014, REC-007 |

The brief asks how predictable demand is and what the owner knows. The owner knows only the shop's records (OWN-002). Demand for an item is its fixed appeal, shaped by a life story, a season and now and then a trend, times footfall. Each of those is smooth and repeats, so over a few weeks an established item is fairly predictable from its own sales. What is not predictable from the records: a new item's appeal, a trend's start, a one-day shock, and anything a stock-out hid.

### G. External environment

| Item in the brief | Status | What the simulator has | Entries |
| --- | --- | --- | --- |
| Weather | Partial | One good-or-bad number per time zone per three days, which moves footfall | ENV-001, ENV-002 |
| Temperature, rain, snow, extreme weather, regional climate | Absent | | ENV-001 |
| Weather changing what is wanted | Absent | | DEM-019 |
| Local festivals, weddings, tourism, sport, concerts | Absent | | ENV-017 |
| School openings | Partial | A back-to-school season in footfall | ENV-008 |
| School holidays | Absent | | ENV-017 |
| Public holidays | Active | Seven | ENV-003, ENV-004 |
| Black Friday and holiday shopping | Active | | ENV-008 to ENV-010, ENV-013 |
| Payday cycles, local economy, inflation, consumer confidence | Absent | Brands' price rises and the yearly rent rise are the only inflation | ENV-016, PRC-006, FIN-005 |
| Road works, parking | Absent | Unnamed one-day shocks and unnamed lasting losses stand in | ENV-017, ENV-007, ENV-014 |
| Competitors opening, closing, promoting; online shopping | Absent | | SHOP-013, CUST-030, TRAF-006 |
| Supply chain disruptions | Partial | A supplier's bad fortnights. Nothing market-wide | SUP-017, SUP-031 |
| Unexpected local events | Partial | Unnamed shocks and unplanned closed days | ENV-006, ENV-007 |

The brief's two questions. **Do events hit shops differently?** Each shop has its own sensitivity to weather and one shop in five does not feel a given season (ENV-009). Nothing depends on what the shop sells or who its customers are. **Are shops in one market hit together?** Shops share only: weather within a time zone (ENV-002), a regional price mood and the timing of trends (DEM-010, DEM-011), and a supplier's bad fortnights (SUP-017). There is no "market": no two shops share customers, a street or a competitor (RUN-001).

### H. Inventory and product behaviour

| Item in the brief | Status | What the simulator has | Entries |
| --- | --- | --- | --- |
| Product hierarchy | Partial | Style, colour, size. No department, category, gender or brand as an attribute | DEM-001, OBS-005 |
| Styles, colours, sizes | Active | | CAT-001 to CAT-004 |
| Size distributions | Active | | SHOP-008, CAT-007, DEM-015 |
| Broken size runs | Emerges | From selling, from sizes not stocked and from suppliers' gaps | CAT-004, SUP-022, OWN-011 |
| Core versus seasonal | Active | | DEM-012, OWN-018 to OWN-020 |
| Product lifecycles | Active | | DEM-005 to DEM-009 |
| Initial inventory and its quality | Active | The owner's guess, with their own errors; part of it already old | CAT-005 to CAT-008, DEM-018 |
| Replenishment | Active | | OWN-006 to OWN-015 |
| Overstock, understock, deadstock, slow stock | Emerges | Handled by markdowns, range drops and a jobber | OWN-025, OWN-031, OWN-032 |
| Inventory ageing | Partial | Wanting fades with an item's life story. Stock itself never deteriorates and costs nothing to hold | DEM-005 to DEM-008, FIN-033 |
| Damaged merchandise | Partial | A label on unrecorded losses; returns that cannot be resold | REC-003, CUST-025 |
| Missing inventory, theft, shrinkage | Active in some shops | | REC-002 |
| Misplaced products | Partial | Only a pair in the wrong box, which costs no sale | REC-008, RUN-015 |
| Incorrect records; physical versus system | Active | | RUN-013, REC-001 to REC-009, REC-014 |
| Present but not for sale; on display | Absent | | RUN-013, REC-017 |
| Counts and corrections | Active | | REC-010 to REC-013 |
| Discontinued by suppliers | Active | | SUP-023, DEM-016 |
| Transfers between locations | Absent | | RUN-002 |
| Clearance and liquidation | Active | | OWN-032, FIN-027, FIN-031 |
| Storage capacity and carrying costs | Absent | | RUN-015, FIN-033 |

### I. Purchasing and suppliers

| Item in the brief | Status | What the simulator has | Entries |
| --- | --- | --- | --- |
| Number of suppliers | Active | 1 to 60 per shop | PRC-004, SUP-001 |
| Supplier selection | Absent | Each style has one supplier for good | PRC-004 |
| Reliability | Active | By kind of brand | SUP-002, SUP-014 to SUP-019 |
| Relationships; sales representatives | Absent | | SUP-031 |
| Purchasing frequency and quantities | Active | | OWN-006, OWN-008, OWN-009, OWN-015, OWN-017 |
| Minimum order quantities | Active | | SUP-008 to SUP-010 |
| Pack sizes, compulsory size mixes | Partial | Single-size packs, mostly cut to single pairs. Mixed cartons exist and are almost never taken | SUP-005, SUP-007 |
| Discounts and incentives | Absent | Except a carton price break | SUP-006, SUP-007 |
| Pressure to buy unwanted stock | Partial | Only filling an order up to the minimum | SUP-010 |
| Bulk purchasing | Partial | Cartons | SUP-007 |
| Pre-booking seasonal collections | Active | | SUP-011, OWN-023 |
| Reordering popular products | Active | | OWN-006, OWN-022 |
| Lead times and their variability | Active | | SUP-004, SUP-014 to SUP-016, SUP-021, OWN-007 |
| Partial and late deliveries | Active | | SUP-014, SUP-015, SUP-018 |
| Incorrect or damaged deliveries | Absent | | SUP-031 |
| Supplier cancellations and stock-outs | Active | Not linked to demand. A brand running out of a hit is built and off | SUP-019, SUP-022 to SUP-024, OFF-003 |
| Owner cancellations | Active | | OWN-033 |
| Returns to suppliers | Absent | | SUP-031 |
| Credit notes | Active | | SUP-027 |
| Payment terms; credit limits | Active | | SUP-025, SUP-029, SUP-030 |
| Changes in wholesale prices | Active | Upward only | PRC-006 |
| Supplier bankruptcy, relationship breakdown | Partial | A supplier paid late stops sending. No supplier fails or leaves | SUP-030, SUP-003 |
| Unexpected purchasing opportunities | Absent | | SUP-031 |

### J. Pricing, discounts and markdowns

| Item in the brief | Status | What the simulator has | Entries |
| --- | --- | --- | --- |
| How prices are set; margin | Active | Cost times a markup per style | PRC-001 to PRC-003, PRC-005 |
| Price differences between stores | Partial | Each shop has its own level. No two shops sell the same product, so prices cannot be compared | PRC-001, DEM-020 |
| Price changes over time | Active | Brand rises, markdowns, offers | PRC-006, OWN-025 to OWN-030 |
| Bargaining; staff discounts | Absent | | RUN-011 |
| Promotional campaigns | Active | Short offers on a random item or the whole shop | OWN-030 |
| Seasonal sales | Partial | No end-of-season sale tied to the calendar. A markdown follows days without a sale; a shop-wide sale is a rescue step | OWN-025, FIN-023 |
| Competitor pricing | Absent | | SHOP-013, CUST-030 |
| Markdown timing and depth | Active | | OWN-025 to OWN-027 |
| Reluctance to sell at a loss | Partial | A quarter of items are never marked down. Nothing stops a markdown going below cost | OWN-026, OWN-027 |
| Clearance decisions | Active | | OWN-031, OWN-032, FIN-027 |
| Demand response to discounts | Partial | In most shops the ordinary customer does not respond; bargain hunters do. No discount brings anyone in | CUST-005, CUST-007, CUST-011, OFF-004 |
| Customers waiting for sales | Active in some shops | | CUST-021 |
| Unsold even after discounts | Emerges | Then sold to a jobber | OWN-032 |
| Effect of promotions on later demand | Partial | Only through customers who learn to wait | CUST-021 |

### K. Finance and cash flow

| Item in the brief | Status | What the simulator has | Entries |
| --- | --- | --- | --- |
| Opening capital; cash; working capital | Active | | FIN-001 to FIN-003, FIN-013, OWN-014 |
| Daily revenue; gross profit | Active | | FIN-001, PRC-002 |
| Rent; salaries | Active | | FIN-004 to FIN-006 |
| Other operating expenses | Partial | Card fees, freight, an old loan. Nothing else | FIN-009 to FIN-011, FIN-033 |
| Utilities; taxes | Absent | | FIN-001, FIN-033 |
| Payment processing fees | Active | | FIN-009 |
| Cash versus card; settlement delays | Absent | | FIN-001 |
| Customer credit | Absent | No store credit, gift cards, deposits or lay-bys | CUST-030, FIN-001, OBS-016 |
| Supplier credit; outstanding invoices | Active | | SUP-025, SUP-029, FIN-012 |
| Partial payments | Absent | A bill is paid in full or not at all | FIN-012 |
| Late payments | Active | Rare for suppliers in the runs | FIN-012, FIN-028, SUP-030 |
| Credit notes | Active | | SUP-027 |
| Owner withdrawals | Active | | FIN-016 to FIN-018 |
| Business loans; interest | Active | An old loan; a rescue loan at a flat charge. A credit line is built and off | FIN-011, FIN-022, FIN-032 |
| Cash shortages; distress | Active | | FIN-019 to FIN-031 |
| Emergency expenses | Absent | | FIN-033 |
| Capital injections | Partial | The owner's own money for a missed rent or payday | FIN-014 |
| Insolvency and closure | Active | | FIN-015, FIN-031 |

The brief asks whether money genuinely constrains decisions. **Purchasing: yes**, every evening (OWN-014, FIN-013, FIN-024 to FIN-026). **Staffing: only as a bill** that can be cut (FIN-008). **Operations: no**, because there are none.

### L. Data quality and record keeping

| Item in the brief | Status | What the simulator has | Entries |
| --- | --- | --- | --- |
| POS data | Active | Fifteen clean tables | OBS-001 to OBS-009 |
| Manual record keeping | Partial | Sales "written on paper" on a late day | REC-006 |
| Missing or duplicate transactions | Absent | | REC-017, OBS-015 |
| Incorrect quantities | Partial | On deliveries only | REC-004 |
| Incorrect prices | Absent | | RUN-011, REC-017 |
| Incorrect product identification | Partial | Another size or colour of the same style | REC-007 |
| Inventory discrepancies | Active | | REC-009, REC-014 |
| Unrecorded returns or discounts | Absent | | REC-017, RUN-011 |
| Spreadsheet errors | Absent | | OBS-001 |
| Delayed data entry | Partial | Sales, by one day, in some shops. Deliveries never | REC-006, REC-005 |
| Inconsistent product naming | Absent | | OBS-005 |
| Supplier invoice errors | Active | | SUP-026, SUP-027 |
| Physical versus digital reality | Active | | RUN-013, REC-014 |
| Information across several systems | Absent | Everything is in one place | OBS-001, OBS-007 |
| Decisions on incomplete information | Active | | OWN-002, RUN-020 |
| Record quality differing between stores | Active | | REC-001 to REC-016 |
| Record quality changing in busy periods | Absent | | REC-016 |

The brief asks whether errors are independent random events or arise from causes. **They are independent random events at a fixed rate per shop** (REC-016). Two have a mechanical driver: box mix-ups follow the number of requests, and losses follow the amount of stock. None follows staffing, workload, a person or a product.

### M. Interactions and feedback loops

The brief's own chain, link by link:

| Link | Status | Evidence | Entries |
| --- | --- | --- | --- |
| Bad weather reduces footfall | Active | Visits are multiplied by the weather number | ENV-001 |
| Lower sales create cash pressure | Active | One bank balance; bills fall due whatever is sold | FIN-001, FIN-012 |
| Cash pressure delays supplier payments | Active, rare | Rent and wages are paid first. But the owner stops ordering before bills go unpaid: 153 of 23,973 supplier bills were late or overdue in nine shops run | FIN-012, FIN-013, OWN-014 |
| Late payment reduces supplier credit | Active, rare | Cash on delivery, then no more boxes: reached in four and two of nine shops | SUP-030 |
| Reduced credit prevents replenishment | Active | | SUP-029, SUP-030 |
| Missing sizes make customers leave | Active | | CUST-006 |
| Lost customers reduce future demand | Active in some shops | Two shops in three, and it wears off | CUST-020 |
| Falling revenue adds to financial pressure | Active | Ends in rescue steps or closing | FIN-015, FIN-019 |

So the whole chain exists. Its middle (unpaid suppliers) is seldom reached, because an owner short of money first orders less. The commoner path in this world is: less money, smaller orders, emptier shelves, fewer sales.

Other loops:

| Loop | Status | Entries |
| --- | --- | --- |
| The till shows stock that is gone, so nothing is reordered, so nothing sells, so the till still shows stock | Active. Broken when a customer asks and staff report it, or at a count | REC-012, REC-014 |
| A stock-out hides demand, so the owner's idea of the pace falls, so less is ordered | Partial. The owner allows for days out of stock, up to a point | OWN-003, OWN-004 |
| Markdowns teach customers to wait, so fewer buy at full price | Active in some shops | CUST-021 |
| A slow supplier is learned, so orders go in earlier | Active | OWN-007 |
| A late order is cancelled by the owner | Active in some shops | OWN-033 |
| Trouble leads to a sale, a freeze on buying or a narrower range, which changes sales | Active | FIN-020 to FIN-027 |
| The owner takes out the surplus, so the cushion for the next bad patch is thin | Active | FIN-018 |
| A wider range brings more buyers | Active, one way only: a range that shrinks loses none | DEM-013 |
| Fewer staff hours lead to worse service, lost sales or worse records | Absent | FIN-008, REC-016 |
| Discounts or marketing bring people in | Absent, except one rescue step | CUST-005, FIN-029 |
| What is on the shelf shapes what people want | Absent, except that a shoe gone in every size is mostly not asked for | RUN-019, CUST-019 |
| Good availability builds a following | Absent. Reputation only goes down and recovers | CUST-020 |
| A shop's price level changes how much it sells | Absent | CUST-008 |
| Success leads to growth | Absent. Growth and decline have no cause | ENV-012 |
| A supplier's stock depends on what shops order | Absent | SUP-024 |
| Anything one shop does affects another | Absent | RUN-001 |

### N. Time and business evolution

| Item in the brief | Status | What the simulator has | Entries |
| --- | --- | --- | --- |
| Change over several years | Partial | A run is 480 days. Slow growth or fading of footfall is the only long change | ENV-012 |
| Owners learn | Partial | Three narrow things (see B) | OWN-007, OWN-020, OWN-021 |
| Customers develop loyalty | Absent | | CUST-001 |
| Suppliers change relationships | Partial | Trust after late payment only | SUP-003, SUP-030 |
| Products become obsolete | Active | | DEM-005 to DEM-008, DEM-016, SUP-023 |
| Financial problems accumulate | Active | Unpaid bills, loans, closing | FIN-012, FIN-015, FIN-022 |
| Mistakes have lasting consequences | Active | Bad buys sit on the shelf; wrong records persist | OWN-032, REC-014 |
| Successful businesses expand | Absent | The owner takes the surplus home | RUN-002, FIN-018 |
| Unsuccessful businesses shrink | Partial | Fewer hours, lighter buying, narrower range, then closing | FIN-008, FIN-025, FIN-026 |
| Behaviour patterns evolve | Absent | | OWN-005 |
| Anything resets artificially | Partial | The first 90 days are not scored; counts and seasons recur on the same dates each year; most shops recount within eight weeks of day one | RUN-018, REC-010, ENV-010 |
| Past decisions shape the future | Active | Through stock, money, supplier trust and the shop's name | OWN-014, SUP-030, CUST-020 |

### O. Randomness and variation

| Item in the brief | What the simulator does | Entries |
| --- | --- | --- |
| What is fixed | Almost every trait of a shop, an owner and a supplier, for the whole run | SHOP-012, OWN-005, SUP-003, REC-016 |
| What is randomly generated | Everything, from one starting number per run | RUN-017 |
| What changes over time | Footfall, an item's pull, prices, money, stock, records. Not traits | ENV-012, DEM-005 |
| Distributions | Mostly "evenly between two limits" or "by ratio between two limits" (half as much is as likely as twice as much), plus fixed shares for kinds | each entry's Numbers line |
| Minimum, maximum, typical | Given entry by entry, with what the 128 shops actually drew | parts 01 to 08 |
| Rare and extreme outcomes | Limits are hard: nothing falls outside a range. The long tails are in lateness and in one-day shocks. No disaster exists | SUP-015, SUP-021, ENV-007 |
| Correlations between traits | Few. Owner habits lean together; a brand's kind ties its faults; rent and wages follow sales; range follows footfall | OWN-005, SUP-002, FIN-004, CAT-001 |
| Independent or conditional | Mostly independent | SHOP-012, CAT-010, REC-016 |
| Do shops feel different? | In numbers, strongly. In kind, less: all run by the same rules | SHOP-012 |
| Unrealistic combinations possible | Yes. A dear shop full of bargain hunters; a spotless till in a chaotic shop; a range unrelated to its region | SHOP-012, CAT-010, REC-016, CUST-008 |
| Plausible combinations impossible | A shop selling both shoes and clothes; two shops under one owner; a shop that sells the same product as another | SHOP-001, RUN-002, DEM-020 |

### P. Other assumptions the brief did not name

| Assumption | Entries |
| --- | --- |
| When things happen at the same instant a fixed order decides, and everything the owner arranged happens as the doors open | RUN-004, RUN-005 |
| US and Canadian dollars are not converted | SHOP-003 |
| A customer arrives with one exact item in mind | RUN-009 |
| What customers want ignores what is on the shelf | RUN-019 |
| A wider range lifts buyers and a narrower one never lowers them | DEM-013 |
| No two shops sell the same product | DEM-020 |
| A supplier is the same brand for every shop, but shops do not affect each other through it | SUP-001, SUP-024 |
| A quarter of promised delivery days fall on days the supplier does not deliver | SUP-013 |
| A full stock history, purchase orders and the shop's books are in the data | OBS-003, OBS-006, OBS-007 |
| The shop never records an unmet request | OBS-010 |
| The numbers always add up | OBS-015 |
| The world depends on which of 97 switches are on | OFF-001 |
