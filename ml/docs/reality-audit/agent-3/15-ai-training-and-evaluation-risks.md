# 15. AI training and evaluation risks

Agent 3 (adversarial realism challenge). Simulator commit `b289c9c`, every audited setting on.

## The question

Could an AI system get excellent results inside this simulator while giving commercially terrible advice to a real shop?

**Yes. I found policies that score well here and would harm a real shop, and I ran four of them.** They are in the first table. The rest of the document takes Jambo's nine planned AI tasks one at a time.

"Tested" below means I ran the simulator's own code with one setting changed and compared the result with an unchanged control (12 shops, 365 days, seed 42; script `ml/data/_tools/audit3/compare_money.py`), or called the simulator's demand code directly (document 04). "Read, not run" means the conclusion comes from reading the code and no setting exists to run it. No model was trained for this audit.

## Policies that win here and lose in a real shop

| Policy | Result in the simulator | Why a real shop would be hurt | Evidence |
| --- | --- | --- | --- |
| **Never mark anything down** | Gross margin up 18% (Canadian-dollar shops) and 13% (US-dollar shops). Higher in 12 of 12 shops. Cash up 13% to 14% | Old stock loses value, fills the shop, ties up cash and blocks the new season | Tested. Document 14, scenario 12 |
| **Cut staff hours whenever money is tight** | Wage bill falls. Sales unchanged to the unit | Fewer people on the floor sell less | Tested. Document 14, scenario 1 |
| **Start with three times the stock** | First choices missed fall from 28% to 20% and from 20% to 15%. Units sold up 5% to 7%. Gross margin up 6%. No penalty of any kind | The stock has to be paid for, stored, insured and eventually cleared. A shop holding 428 pairs of one size has no room for them | Tested, with the caution that the extra opening stock was free in this test, so the cash figure means nothing. What the test shows is that nothing else pushes back |
| **Replace the owner's judgment with "keep N weeks of stock"** | First choices missed fell in 10 of 12 shops (US shops: 11% against 20%). Units sold up 4% to 12%. Gross margin about level (+5% US, -3% Canadian). Stock up 9% to 18%, cash down 2% to 14% | It may be good advice or bad, and that is the point: the simulated owner is easy to beat on service, so beating them proves little | Tested (`buying_rule=weeks_of_stock`) |
| **Triple every price** | The chance that a visitor asks for something is unchanged to four decimal places | Customers leave | Tested on the demand code (document 04, D1). No setting exists to run a whole year at tripled prices |
| **Order a little from every brand every evening** | Nothing discourages it: no order has a charge of its own, freight is a percentage of the goods, and a brand delivers a small order as it would a large one. Two baseline shops already send each of their brands five to seven orders a week. (The typical simulated order is a believable size: 4 lines, 24 units, $752) | Freight and handling per shipment, and a brand's patience | Read, not run as a policy |
| **Stop caring whether the stock record is right** | With theft, damage, receiving mistakes and late entries switched off, units sold rose 0.3% to 0.4% and margin moved 0.2% or less | Wrong records block reorders for months in a shop that counts once a year | Tested (the reverse way: perfect records gained almost nothing) |
| **Pay every supplier as late as they will stand** | No late fee, no lost discount, no damaged relationship until a brand's own limit (5 to 45 days late) is crossed | Suppliers remember, and the good ones stop offering the shoe everybody wants | Read, not run. Bills are paid by a fixed rule and no setting changes it |

A system tuned to do well on this simulator's score would be pulled toward every row.

## Four risks that apply to every task

### 1. The owner the AI is compared with is too weak in one way and too strong in another

- **Too weak: the owner is deaf.** The simulated owner never learns that somebody asked for something that was not there (document 14, scenario 6). Any AI that is given request information will beat them easily. A real owner hears most of those requests from staff the same day.
- **Too strong: the owner is tireless.** They review every size every evening, check stock on three evenings in four, and pay 97% of supplier bills on the exact due date (document 03). The gap Jambo is built to fill, things a busy owner did not get to, does not exist here.

So the measured advantage of an AI is wrong in both directions at once, and I cannot say which error is larger.

### 2. What the score counts

Read in `decision_table.py` (its header and the first 140 of 1,255 lines; I did not read the rest):

| The score counts | The problem |
| --- | --- |
| A lost sale at the full list price of the shopper's first choice | In the control run 22% to 24% of sales were at a discount, and 18% of baseline sales came back as returns, 28% of them unsaleable. A missed sale is worth less than list price. The tool says so plainly in its own notes ("It is not what the store would have earned: the cost is not taken off, some of these shoppers would have paid less in a markdown, and some would have brought the item back"). The risk is that the headline number is read as money anyway |
| Dead stock as units with no sale in the last 90 days, at cost | Reasonable as a count. The tool notes "it is not a loss that was taken" |
| A holding cost of 20% a year, added afterwards | The file says so itself: "No store in the run ever paid it." Because no simulated owner ever felt that cost, their behaviour never reflects it, and a policy is charged for something the world it ran in never charged |
| Policies compared only when the same people set out for the shop | Fair for comparing two buying rules, and carefully checked. Shoppers may stay home, wait or come again in answer to what the owner did. What no policy can do is bring in somebody who was not already coming |

The notes at the top of that file are careful and honest about each of these limits. My concern is with what the numbers will be used for, and not with how the file describes them.

Only one kind of decision can be swapped and scored end to end today: the buying rule (`buying_rule`: the owner's own way, "last month", "weeks of stock"). For the other eight tasks the simulator can at most check a prediction against the hidden truth. It cannot play out the advice.

### 3. Most of the shops are in trouble

In the baseline, 23 of 32 owners took out more than the shop made, 16 began a rescue effort and 4 closed (document 08). Averages over such a population reward advice that suits a dying shop: buy less, take no pay.

### 4. Nothing measures the distance from simulator to reality

Every number in the simulator is, by its own file headers, "OUR ASSUMPTION. None was measured in a store or taken from a dataset." Testing on new random shops from the same generator shows only that a model has learned the generator. The real public dataset is reserved for testing and was not opened by this audit.

---

## The nine tasks

Each table answers the brief's questions: which real signals are missing, what shortcut a model could learn, whether the task is too easy or too predictable, whether the best behaviour here is bad advice in reality, and one concrete example.

### 1. Demand forecasting

| Question | Finding |
| --- | --- |
| Missing signals | What kind of product it is (boot, sandal, runner): products have no category. Brand name. Men's, women's, kids'. Half sizes and widths. Any link from weather to what is bought. The trade's two seasons (a seasonal style's season starts on a random day of the year, document 09). Competitors. Named local events. The shop's own promotions as a traffic driver |
| Shortcuts a model could learn | (a) A shop's demand is its visits times a fixed share: the share of visitors who ask varied week to week by a middle value of 9% of itself. (b) A style's pull is fixed for life, so its share so far is its share for ever. (c) Total demand never responds to what the shop carries being hot (document 14, scenario 4), to price level (D1), or in most shops to discounts (D2). (d) How deep the owner stocked a style on day one hints at its hidden pull: the rank correlation between opening units and later true requests was 0.38 in the middle shop |
| Too easy or too predictable? | Both, in different places. Too easy: there is a recorded stock level for every size on every day, so "was it out of stock?" is always answerable, which real shops' data rarely allows. Too hard for a false reason: random "shock" days of up to eight times normal traffic with no cause (document 04) add error no model can remove, which flattens the differences between good and bad models |
| Is the best behaviour here bad advice in reality? | Yes in part. A model that has learned "demand does not respond to price or to a hot product" will forecast a real shop badly exactly when it matters |
| Concrete example | A model that forecasts each size as "this shop's usual visits for the weekday and month, times its fixed ask share, times this style's share so far" needs no understanding of shoes and would do well here. On a real shop's first cold week of October it would miss the boots entirely |

One more structural limit: **style numbers are private to each shop**. No two shops carry "the same shoe", so a model cannot learn from shop A that a shoe is hot and apply it to shop B. In real pooled data that transfer is one of the main reasons to pool.

### 2. Replenishment

| Question | Finding |
| --- | --- |
| Missing signals | Space. Freight and handling per order. Size-run and carton constraints as brands really set them. Whether a brand does fill-ins at all. The rep's information ("that's discontinued", "next delivery in March") |
| Shortcuts | More stock is nearly always better, because stock costs nothing to hold and takes no room. Small frequent orders cost nothing extra. Lead times are a brand's fixed habit, the same all year |
| Too easy or too predictable? | Too easy. The baseline to beat is a simple formula with a deaf owner. The "weeks of stock" rule, which is about as simple as replenishment gets, already cut missed first choices in 10 of 12 shops |
| Is the best behaviour here bad advice? | Yes. "Hold more, order a little every day" |
| Concrete example | A policy that tops every size up to a high level every evening would post excellent service figures and a fine margin. In a real shop the freight on daily shipments would eat the margin, the brand would object, and the stockroom would be full by March |

A floor worth knowing: even with three times the opening stock, 15% to 20% of first choices were still missed. So part of the "lost sales" here cannot be fixed by any replenishment policy (the brand was out, the delivery was late, the style was new). A model credited or blamed for those is being scored on luck.

### 3. Purchasing recommendations (what to buy for a season, and how deep)

| Question | Finding |
| --- | --- |
| Missing signals | Almost all of them. A new style has no describable features: no category, no look, no brand story, no price positioning against a competitor. The owner in the simulator does not choose what to carry. The range is drawn for them and they choose only depth (document 03) |
| Shortcuts | A style's supplier number and its cost are the only handles. Seasons start on random days, so there is no shared calendar to learn |
| Too easy or too predictable? | Not posed. "Which styles should I bring in next season?" cannot be asked here |
| Is the best behaviour here bad advice? | Unknown, because the question cannot be put. What can be said: depth advice learned here assumes single sizes can be ordered at will, which hides the real cost of a pre-season mistake |
| Concrete example | A "recommender" that says "buy every new style to the depth this brand's last styles reached" would look sensible here, because nothing better can be known. In a real shop the whole skill is telling a good new shoe from a bad one before it sells |

### 4. Deadstock identification

| Question | Finding |
| --- | --- |
| Missing signals | Age and condition of the goods. A season code. Whether the size run is broken. Space taken. What the brand would give for it (a return or a swap) |
| Shortcuts | Because a style's pull is fixed for life, "slow so far" means "slow for ever". No style comes back into fashion. No style is slow only because it is out of season in the trade's sense |
| Too easy or too predictable? | Too easy. The label itself is "no sale in 90 days", and past slowness predicts it almost by construction |
| Is the best behaviour here bad advice? | The identification is harmless. The trouble is what follows: here dead stock has no cost, so finding it has no value, and acting on it by marking down loses money (next task) |
| Concrete example | "Flag every size with no sale in 30 days" would score as an excellent dead-stock detector. In a real shoe shop a third of those would be next season's boots waiting for the weather |

For scale: at the end of the baseline, 41% of all stock at cost had not sold in 90 days (middle shop 30%, worst 79%). I could not check that against real shops and it looks high.

### 5. Markdown recommendations

| Question | Finding |
| --- | --- |
| Missing signals | Everything that makes a markdown worth taking: stock losing value with age, the space it frees, the cash it frees for goods that sell, the season ending on a date everyone knows, new customers drawn by a sale sign |
| Shortcuts | A discount gives away margin and, in most shops, brings almost nobody extra (document 04, D2: none to 7% more requests in six of eight shops for 30% off everything). Shoppers who see many markdowns start waiting for more (`world/patient_shoppers.py`) |
| Too easy or too predictable? | Trivially easy, in the wrong direction |
| Is the best behaviour here bad advice? | **Yes. This is the clearest case in the audit.** The best policy found is to take no markdowns at all |
| Concrete example | A markdown AI that answered "Skip" to every proposal would raise gross margin 13% to 18% in the simulator. A real independent that stopped marking down would be full of last year's stock within two seasons |

The same blind spot on the other side: since the price on the tag does not affect demand, an AI allowed to set prices would raise them without limit and lose nothing.

### 6. Supplier offer evaluation

| Question | Finding |
| --- | --- |
| Missing signals | The offers. No supplier ever proposes anything (document 14, scenario 8) |
| Shortcuts | None to learn |
| Too easy or too predictable? | Not posed |
| Is the best behaviour here bad advice? | Cannot be assessed |
| Concrete example | The only thing resembling an offer is a carton price ("10% off from 6 cartons"). The simulator already takes a carton whenever it is no dearer than the separate orders, by a fixed rule. An AI "evaluated" on that would be doing one multiplication |

Training or scoring this task needs offers with deadlines, bundles, conditions and consequences for refusing. None exist.

### 7. Inventory reconciliation

| Question | Finding |
| --- | --- |
| Missing signals | Who was working. How busy it was. Which delivery was received in a hurry. A count that is itself wrong. Sales rung under a "misc" key. Duplicate product codes. Returns with no receipt |
| Shortcuts | Errors are independent dice with no author, no shift and no memory. The only thing to learn is each shop's overall error rate. Wrong rings were no more common on busy days (8.1 per 1,000 sales) than on quiet ones (9.6), and were bunched by day exactly as chance alone would bunch them |
| Too easy or too predictable? | Too easy to get labels: somebody checks a few sizes on 75% of shop-days, a record is corrected on 51%, and every check is exactly right, so the truth is revealed often. Too empty to learn from: there is no pattern behind the errors |
| Is the best behaviour here bad advice? | The simulator says reconciliation is nearly worthless: removing theft, damage, receiving mistakes and late entries altogether raised units sold by 0.3% to 0.4%. A team reading that result might drop the feature. In a real shop that counts once a year the same errors last months and block reorders |
| Concrete example | If counting were opened to advice, "recount everything, every day" would cost nothing here (no labour is charged for a count) and would keep the records perfect. No real shop can do it. Read, not run: no setting changes how much is counted |

### 8. Cash-flow management

| Question | Finding |
| --- | --- |
| Missing signals | Sales tax held and then remitted. Payroll and income taxes. Insurance, utilities, marketing, software, repairs: about a tenth of sales, none of it here. A surprise bill. A card or a line of credit (the setting exists and is switched off in the audited set). Money from card sales arriving two days later |
| Shortcuts | Outgoings are perfectly regular: rent monthly, wages every one or two weeks within 10%, card fees and freight on the first of the month, each supplier bill on its due day. Next month's cash can be read off the calendar |
| Too easy or too predictable? | Too predictable. The hard part of real cash management is the lumpy and the unexpected |
| Is the best behaviour here bad advice? | Partly. The strongest lever in the simulator is the owner's own pay: with it switched off, cash at the end of the year was 64% (US) and 119% (Canadian) higher, and sales moved 0.3% or less. "Stop paying yourself" is not advice an owner can live on. The second lever a real owner reaches for, a sale to raise cash, works badly here (document 14, scenario 7) |
| Concrete example | A cash advisor that said "take no pay, never run a sale, cut staff hours" would produce the best cash line in the simulator. Each of the three is either impossible or harmful in a real shop |

Two whole mechanisms had almost no effect when switched off in the 12-shop paired runs: supplier credit (every figure within 0.2% of the control) and the rescue ladder (sales within 0.1%, cash 1% to 8% lower). In the healthier shops money is simply not what limits sales, and in this sample few shops were unhealthy enough for the mechanisms to bite. I am not confident these mechanisms behave as intended in the baseline's distressed shops, because I did not run the paired comparison on those.

### 9. Supplier payment prioritisation

| Question | Finding |
| --- | --- |
| Missing signals | Which supplier the shop depends on next season. Early-payment discounts. Late fees. A relationship that can be damaged or repaired by a phone call. Part payment by agreement |
| Shortcuts | None: the owner does not choose. Rent, wages, the bank and the carrier are paid first, then supplier bills oldest first, each in full (`assembly_back_office.py` `_pay_bills`, marked INTERIM). In the baseline 96.9% of paid supplier bills were paid on the due day, none early, and each bill took 1.006 payments on average |
| Too easy or too predictable? | Not posed |
| Is the best behaviour here bad advice? | If the choice were opened up without adding consequences, the best policy would be to pay every supplier on the last day before its own limit, since lateness short of that limit costs nothing here |
| Concrete example | "Pay each brand one day before it would switch you to cash on delivery." Free credit in the simulator. In reality the rep notices, and the next hot shoe goes to the shop down the road |

---

## What this means for how the simulator is used

| Use | My view |
| --- | --- |
| Testing that software runs correctly on realistic-looking tables | Suitable |
| Developing demand forecasting methods that must cope with stockouts, returns, late entries and wrong records | Useful as a first test bed, with the shortcuts above kept in mind. Not evidence of real-world accuracy |
| Comparing replenishment rules | Usable only with a real cost for holding stock and for placing an order inside the run. Today both are missing, so "more stock, more orders" wins |
| Evaluating markdown advice | **Not usable.** The simulator rewards the wrong answer |
| Evaluating dead-stock, cash-flow or reconciliation advice | Not usable for the value of the advice. Usable for checking a prediction against hidden truth |
| Evaluating supplier-offer or payment-priority advice | Not possible. The situations do not exist |
| Claiming to anyone outside that a result here predicts a result in a real shop | Not supported by anything I found |

The founders' own decision of 27 December 2026 (a store's data makes that store's predictions and does not train a model) limits the damage on the training side. The risk that remains is on the evaluation side: choosing between methods, or deciding which product features are worth building, by how they score in this world.
