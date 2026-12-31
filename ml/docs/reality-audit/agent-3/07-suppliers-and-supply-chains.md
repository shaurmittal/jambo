# 07. Suppliers and supply chains

Agent 3 (adversarial realism challenge). Simulator commit `b289c9c`, every audited setting on. "Baseline" means the run made for this audit: seed 42, 32 shops, 480 days, 92,766 order lines.

## The short answer

A simulated supplier is a **delivery machine with a payment rule**. It has a promised lead time, a chance of being late, of shipping in two parts, of cancelling, of billing wrongly, and a credit policy that tightens when the shop pays late. Each supplier keeps the same habits for every shop it serves, which is a good design choice: a slow brand is slow for everyone.

What is missing is everything that makes a supplier a **business partner with its own interests**: a rep, a catalogue, a price negotiation, a deal, an allocation of a hot shoe, a decision to open an account across the street, a decision to drop a small account, a closeout list in February. A supplier in the simulator never makes an offer. So one of the nine jobs Jambo wants AI to do, **evaluating supplier offers, has almost nothing to practise on** (only a carton-quantity discount).

## Category by category (brief section I, second half)

| Topic | Status | What the simulator does | What it cannot represent | Evidence |
| --- | --- | --- | --- | --- |
| Who the suppliers are | Active | A pool of 400 brands. A shop buys from 1 to 60 of them. Baseline: 1 to 36 brands per shop, median 6 | Brand names and what they stand for. The two or three brands that are half the shop's business | the `many_suppliers` setting, run manifest |
| Supplier kinds | Active | Established, small, badly run, with different on-time shares | Vertical brands that also sell direct, distributors, agents, local makers | `world/supplier_kinds.py` |
| Lead times | Active | Promised 3 to 45 days, months for season orders | Lead times that grow in peak season for every brand at once | `world/supplier_habits.py` |
| Supplier delays | Active | Late with chance 5% to 50% by brand, 3 to 25 days on average. "Trouble" fortnights when a brand is worse. Baseline: 73% of received lines came on time or early, 9.7% more than a week late, 1.1% more than 30 days late | A delay that hits a whole season's delivery (a late container). Delays shared by many brands (port strike) | `world/supplier_habits.py` |
| Partial shipments | Active | Split with chance 2% to 50% by brand, the rest 2 to 25 days later, sometimes never. Baseline: 4.5% of received lines came in parts, 3.3% came short | Substituted colours or styles | `world/supplier_habits.py`, `world/shipments.py` |
| Cancelled orders | Active | Cancel chance 0% to 15% by brand. Baseline: 13% of lines had units cancelled, 17.8% of lines had nothing received by the end of the run (this includes orders still on their way) | A brand cancelling a whole style after orders were taken | `world/supplier_habits.py` |
| Out of stock at the supplier | Active | Production runs every 42 to 182 days, some sell out. A brand stops 0% to 40% of its styles a year. The supplier answers "none until" a date within 1 to 5 days. Baseline: 5,880 such answers | Allocation: the brand has some and gives it to bigger accounts | `world/supplier_stock.py` |
| Wrong items shipped | Absent | A delivery can be short or over in number, never wrong in kind | Wrong size run, wrong colour, wrong style, mismated pairs | Concept search |
| Defective goods | Absent | - | A bad batch, glue failure, returns that trace to one factory run | Concept search |
| Supplier credit | Active | Net 0 to 60 days. A limit of 4 to 16 weeks of expected buying. Cash on delivery after 5 to 45 days late, stops sending after 10 to 60 more, trust returns after 30 to 180 clean days | Personal guarantees, credit insurers, factoring, a brand that holds the next season until the last is paid | `world/supplier_credit.py` |
| Payment terms | Active | Fixed per brand | Dating (delivery in February, pay in June), which is how season orders are usually financed. Early-pay discounts | `world/supplier_habits.py` |
| Supplier discounts | Partial | Carton tiers at some brands | Show specials, volume rebates, closeouts, pre-book discounts | `world/cartons.py` |
| Price changes | Active | Once or twice a year, 3% to 7% on a fifth to two fifths of styles, more in a "tariff year" | Negotiated prices. Price by account size | `world/price_rises.py` |
| Billing errors | Active | 0% to 12% of lines by brand, credited 40% to 100% of the time after up to 45 days | - | `world/supplier_habits.py` |
| Freight | Partial | 1% to 8% of the cost of goods at 70% of shops, nothing at 30% | Freight minimums ("free freight over $1,500"), which drive order sizes in real shops | `world/other_costs.py` |
| Supplier reliability changes over time | Partial | Trouble fortnights. Otherwise fixed | A brand that gets worse after being bought out. A brand that goes bankrupt | `world/supplier_habits.py` |
| Supplier relationships | Partial | Payment history only | Years of trust. The rep who warns you. The brand that looks after you when a hot shoe is short | `world/supplier_credit.py` |
| The supplier's view of the shop | Absent | Every shop is the same to a brand apart from its payment record | Minimum yearly spend to keep the account. Territory protection. Being dropped | Concept search |
| Returns to vendor | Absent | - | Defectives sent back for credit, swap deals, markdown allowances | Concept search |

## What the baseline shows that a retailer would question

**Deliveries on any day of the week.** Receipts by weekday in the baseline: Monday 26%, Tuesday 16%, Wednesday 15%, Thursday 13%, Friday 19%, Saturday 8%, Sunday 3%. Most brands are set not to deliver on weekend days, and the shares show it, but 10% of delivery lines still land on a weekend.

**A small order is free.** Tiny orders are rare: 4% of orders to a brand were for two units or fewer, and 4% were worth under $100. Where a minimum order value exists the order is held back until it is large enough. But no order carries a handling or freight charge of its own (freight is a percentage of the goods), so nothing discourages ordering a little and often. Two baseline shops sent each of their brands five to seven orders a week.

**Every brand keeps supplying a shop that is dying.** As long as bills are paid, nothing about the shop's size or prospects changes a brand's behaviour.

**No supplier ever calls.** All contact starts from the shop. In real independent retail much of the buying is started by the rep's visit and the trade-show calendar.

## Why the missing offers matter

Jambo's plan lists "supplier offer evaluation" as an AI task. A real offer has a shape like: "take 36 pairs of these four slow colours at 40% off, net 60, by Friday, no returns." Judging it needs: how fast those colours sell at this shop at what price, how much cash and space the shop has, what else that money could buy, and what the brand will think if the shop says no.

The simulator holds the first two partly (sales and cash), and none of the rest. It has no closeouts, no deadlines, no bundles, no "take it or lose your allocation". An AI evaluated here on offer handling would be evaluated on the carton-tier discount alone. That is a quantity-break sum, not offer evaluation.

## What a retailer would recognise, dispute and say is missing

| Recognise | Dispute | Missing |
| --- | --- | --- |
| "Some brands are always late" | "Small orders cost me freight. Here they are free" | The rep |
| "Pay late and they put you on cash" | "My terms are dating, not net 30 from delivery" | Trade shows and order deadlines shared across brands |
| "They short-ship and the rest never comes" | "The good brands tell me what I'm allowed to have" | Allocation and exclusivity |
| "Prices go up every January" | "They send the wrong thing more often than the wrong count" | Closeouts, off-price, swaps |
| "Minimums are a pain" | "Big brands treat me differently from small ones, in both directions" | Being dropped, or the brand opening its own shop |
