# Coverage register

This folder joins the three reality audits into one list, so that every finding can be followed from the audit that made it to the work that answers it. The files are written by a script. Do not edit the counts by hand.

## The two files

- `source_entries.jsonl` has one line for each thing an audit says: 1407 lines. Each line names the audit file it comes from and the one issue it belongs to.
- `issues.jsonl` has one line for each separate issue, with duplicates merged: 180 lines. Each line lists every audit entry behind it in `sources`.

In `issues.jsonl` the title, statement, error direction and proposed mechanism were written for this register. `audit_evidence` is the audits' own text, with the entry id in brackets before each piece. `retailer_question` is an audit's question wherever one fits. The four last fields (`evidence_ids`, `assumptions_and_ranges`, `test`, `result`) are empty and belong to the people doing the work. The build script keeps what they write.

## How the ids work

- An audit entry keeps its own id with the audit in front: `A1:RUN-001`, `A2:R-005`, `A3:S-07`. A1, A2 and A3 are the audits by agents 1, 2 and 3. The same letters can mean different things in two audits, so always keep the prefix.
- Entries that had no id in the audit were given one from the place they stand in. `A3:LOOP-3` is the third row of Agent 3's table of loops, and `A1:CASE-NO-4` is the fourth line of Agent 1's list of things an owner would not recognise.
- The title of an `A2:R-` entry is what Agent 2 expected of a real shop. Its summary says what the simulator does.
- `RB-` is a gap. `VE-` is a group of working behaviour that no audit asks to change. `UR-` is a rule about how results are used or described.
- The `RB-` numbers follow the order of `register_issues.py`. Add new gaps at the end of that file, or the numbers move.

## What is in the source file

| Kind | Agent 1 | Agent 2 | Agent 3 | All |
| --- | --- | --- | --- | --- |
| ai-risk |  |  | 32 | 32 |
| assumption | 262 |  | 175 | 437 |
| case-study | 43 |  | 19 | 62 |
| discrepancy | 8 |  | 11 | 19 |
| finding |  | 175 | 90 | 265 |
| gap |  | 197 | 163 | 360 |
| question | 8 | 80 | 85 | 173 |
| roadmap |  |  | 46 | 46 |
| scenario |  |  | 13 | 13 |
| **All** | 321 | 452 | 634 | 1407 |

The counts match the audits' own totals:

- Agent 1 says 262 register entries. All 262 are here.
- Agent 2 says 156 rows in its gap tables. They are here as 172 entries, because some rows carry several ids and each id is kept: 170 numbered ones, and the two rows with no number, `A2:R-new` and `A2:R-run-length`. `R-246` stands in two rows and is counted once.
- Agent 3 says 129 full entries and 46 short ones. All 175 are here. Its short ones are the `A3:X-` ids.

1138 entries map to a gap, 236 to working behaviour and 33 to a usage rule. In the field `disposition_hint` the 173 questions are marked `question`, wherever they map.

## The issues

There are 137 gaps, 34 groups of working behaviour and 9 usage rules.

| Work package | Name | P0 | P1 | P2 | P3 | All |
| --- | --- | --- | --- | --- | --- | --- |
| WP-00 | Baseline |  |  |  |  | 0 |
| WP-01 | Stock costs and space | 2 | 1 | 1 |  | 4 |
| WP-02 | Ageing and markdowns | 2 | 1 | 4 | 2 | 9 |
| WP-03 | What the owner hears | 2 |  |  | 1 | 3 |
| WP-04 | Shops that could exist | 1 | 1 | 4 | 1 | 7 |
| WP-05 | Staff and attention |  | 5 | 3 | 2 | 10 |
| WP-06 | Product kinds, trade seasons and weather | 1 | 4 | 2 | 1 | 8 |
| WP-07 | Sizes | 2 |  |  |  | 2 |
| WP-08 | Suppliers who offer |  | 9 | 1 | 1 | 11 |
| WP-09 | Cash like a person |  | 2 | 2 | 3 | 7 |
| WP-10 | Customers who come back |  | 5 | 2 | 1 | 8 |
| WP-11 | Messy records | 1 | 2 | 2 |  | 5 |
| WP-12 | Evaluation | 2 | 1 | 2 | 4 | 9 |
| none | No work package |  | 7 | 32 | 15 | 54 |
| **All** |  | 13 | 38 | 55 | 31 | 137 |

WP-00 has no gap of its own. It repeats Agent 3's paired runs on more seeds, which serves `UR-007`.

Severity is the highest level any audit gives. The audits use two scales. Agent 2 and Agent 3's roadmap use P0 to P3. Agent 1's register and Agent 3's register say High, Medium or Low, meaning how much the point needs checking with retailers. Where an issue has only the second kind, High is written as P2 and the rest as P3. `notes` says where each level came from, and says so when it was set by hand.

## Gaps that no work package covers

These matter most for planning, because nothing in the plan would close them. They are in order of severity and then of how many audit entries stand behind them.

| Issue | Severity | Title | Entries |
| --- | --- | --- | --- |
| RB-123 | P1 | No competitor exists, on the street or online | 20 |
| RB-098 | P1 | Owners never learn, tire or have an off day | 17 |
| RB-096 | P1 | A pair that is in the shop is always found | 9 |
| RB-084 | P1 | The owner never chooses which styles to buy | 5 |
| RB-095 | P1 | Rent and wages are tuned to a constant measured on the simulator itself | 2 |
| RB-131 | P1 | Goods that arrive before their on-sale day are missing from the daily stock table | 1 |
| RB-134 | P1 | The one real shop behind many numbers has not been confirmed as North American | 1 |
| RB-130 | P2 | Theft is a small even drizzle over every item | 17 |
| RB-125 | P2 | Shops share no economy and almost no luck | 13 |
| RB-102 | P2 | Every item follows one of four smooth life stories, and no model is ever replaced by its next version | 11 |
| RB-106 | P2 | There is no sales rep and no trade show | 11 |
| RB-091 | P2 | A shop sells only shoes or only clothes, with no socks, insoles or bags | 10 |
| RB-093 | P2 | In four shops in ten the weekend is quieter than midweek | 10 |
| RB-099 | P2 | Several dates of the trade's year are missing | 9 |
| RB-107 | P2 | A supplier's size has nothing to do with its minimums, terms or lead times | 9 |
| RB-129 | P2 | The price paid is always the price on the tag | 9 |
| RB-114 | P2 | Rescues start in shops with plenty of money and do not match the problem | 8 |
| RB-118 | P2 | The owner's view of profit is exact and up to date | 8 |
| RB-126 | P2 | A street can lose its trade for good with no cause, and nothing good ever comes from outside | 8 |
| RB-087 | P2 | Short offers land on random items and random weeks | 7 |
| RB-089 | P2 | Cost and price are spread evenly, with a markup drawn for each style | 7 |
| RB-120 | P2 | Nobody shops with a family or a friend | 7 |
| RB-128 | P2 | An owner has exactly one shop | 7 |
| RB-132 | P2 | How wrong the records are does not match the founders' figure or the builders' paper | 7 |
| RB-086 | P2 | A sale brings nobody in off the street | 6 |
| RB-097 | P2 | Everything in the building is for sale | 6 |
| RB-104 | P2 | What people want ignores what is on the shelf | 6 |
| RB-127 | P2 | The same shoe is never sold in two shops | 6 |
| RB-090 | P2 | A shop has no past on day one | 5 |
| RB-101 | P2 | How wanted a style is has nothing to do with its brand, price or colour | 5 |
| RB-109 | P2 | A brand never sends the wrong or faulty goods | 5 |
| RB-121 | P2 | Every shopper arrives with one exact item in mind | 4 |
| RB-133 | P2 | Troubles never share a cause | 4 |
| RB-103 | P2 | Fashion trends last a few weeks and exist in half the shops | 3 |
| RB-112 | P2 | Nothing ever holds up many brands at once | 3 |
| RB-124 | P2 | The shop has no website or other way of selling | 3 |
| RB-085 | P2 | There is no buying budget or plan for the season | 2 |
| RB-110 | P2 | Suppliers stop making shoes at random and tell nobody | 2 |
| RB-115 | P2 | Once or twice a year the owner takes home everything above a cushion | 1 |
| RB-136 | P3 | Details the audits advise against building | 12 |
| RB-113 | P3 | The list of brands never changes and every shoe has one source | 9 |
| RB-116 | P3 | A shop closes on a fixed day set by one unpaid bill, and the story stops | 9 |
| RB-135 | P3 | Papers and comments disagree with the code | 9 |
| RB-108 | P3 | A late supplier says nothing and the owner's only answer is a fixed cancelling clock | 8 |
| RB-092 | P3 | Opening hours are the same every day of the year | 7 |
| RB-094 | P3 | Closed days and holidays are dice | 6 |
| RB-119 | P3 | Canada is the United States with another currency | 6 |
| RB-117 | P3 | No owner winds down or retires | 5 |
| RB-105 | P3 | Which sizes a shop leaves out is random, and an end size is never allowed to run out | 4 |
| RB-111 | P3 | Boxes are promised for and arrive on days the shop is shut | 3 |
| RB-088 | P3 | In some shops a sale price is the normal price | 2 |
| RB-100 | P3 | Some shops never get a new style | 2 |
| RB-122 | P3 | The shop cannot advertise, except in trouble | 2 |
| RB-137 | P3 | Tariffs do not depend on where goods are made | 1 |

## Gaps that a package should cover, though its row in the plan does not say so

These were placed by subject. Whoever takes the package should decide on each one, or it will be missed.

| Issue | Work package | Severity | Title |
| --- | --- | --- | --- |
| RB-004 | WP-01 | P2 | Stock piles up to levels no owner described |
| RB-007 | WP-02 | P2 | Carrying stock over to next year is automatic, never a decision |
| RB-011 | WP-02 | P3 | A markdown goes deeper without asking what the item cost, and marked-down goods are still reordered |
| RB-012 | WP-02 | P3 | A marked-down shoe can go back to full price |
| RB-013 | WP-02 | P2 | The owner accepts every markdown the rule proposes, on core lines too |
| RB-016 | WP-03 | P3 | A wrong idea of which styles are core or seasonal is never corrected by what people ask for |
| RB-021 | WP-04 | P2 | Shops range up to $5 million a year, far beyond an owner-run store |
| RB-023 | WP-04 | P3 | Opening loans can be impossible for the shop |
| RB-038 | WP-06 | P3 | Each shop's year peaks on a random day |
| RB-041 | WP-06 | P1 | The run is too short to see any season twice in full |
| RB-060 | WP-09 | P3 | There are no gift cards or store credit |
| RB-061 | WP-09 | P3 | Supplier credit limits almost never bite |
| RB-067 | WP-10 | P2 | The shop has no return policy and gives a full refund for anything |
| RB-069 | WP-10 | P3 | No local event exists or can be known ahead |
| RB-074 | WP-11 | P2 | Every record has the right time, is never edited and always adds up |
| RB-076 | WP-12 | P2 | The owner's ordering rule uses facts a real owner does not have |
| RB-078 | WP-12 | P1 | Only the refill rule can be swapped for a model's |
| RB-079 | WP-12 | P2 | A lost sale is valued at the full list price of the first choice |
| RB-080 | WP-12 | P3 | Dead stock means any item with no sale in 90 days |
| RB-081 | WP-12 | P3 | Policies can be compared only when the same people set out for the shop |
| RB-083 | WP-12 | P3 | Shops that close under one policy may be left out of the score |

## Entries with no issue

None. `register_check.py` fails if one appears.

## Where the audits disagree

The `notes` field records each case. The main ones:

- Agent 3 corrected five of its own first findings: how often stock is counted, how many numbers a founder gave, what `patient_shoppers` means, how often late orders are cancelled, and "hundreds of tiny orders", which was the layout of the record.
- Agent 2 marks as wrong some of the predictions it made before reading the code. They are kept, with the outcome in `status_in_audit`.
- Agent 2 marks size packs and supplier credit as present. Agents 1 and 3 found that packs are almost never bought, and Agent 3 that credit has no measurable effect.
- Limited space is P2 for Agent 2 and part of a P0 for Agent 3. Half sizes are the other way round.
- How wrong a shop's records are after a year has three answers: 33 in 100 measured, 56 in the builders' paper, 35 to 65 from the founders.

## How to rebuild and check it

```bash
python3 ml/scripts/realism_rebuild/register_build.py
python3 ml/scripts/realism_rebuild/register_check.py
```

- `register_extract.py` reads the entries that stand in tables and lists.
- `register_hand.py` holds the findings read by hand from the case studies.
- `register_issues.py` holds the issues and says which entries belong to each. A retailer's viewpoint or question that is not named there follows the entry it cites.
