# Coverage register

This folder joins the three reality audits into one list, so that every finding can be followed from the audit that made it to the work that answers it. The files are written by a script. Do not edit the counts by hand.

## The files

- `source_entries.jsonl` has one line for each thing an audit says: 1407 lines. Each line names the audit file it comes from and the one issue it belongs to.
- `issues.jsonl` has one line for each separate issue, with duplicates merged: 237 lines. Each line lists every audit entry behind it in `sources`.
- `dispositions.jsonl` is **written by hand**: what became of each issue. The build script copies it into `issues.jsonl`. Change it here and nowhere else.
- `their_lines_without_an_entry.jsonl` has the 69 lines of the other register that name a sentence for which this one has no entry.

In `issues.jsonl` the title, statement, error direction and proposed mechanism were written for this register. `audit_evidence` is the audits' own text, with the entry id in brackets before each piece. `retailer_question` is an audit's question wherever one fits. `group` says what sort of line it is: `open` (a gap an audit names), `newly-found`, `verified-existing` or `usage-rule`.

## What became of each issue

| Disposition | P0 | P1 | P2 | P3 | Newly found | Working behaviour | Usage rules | All |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `verified existing` | 0 | 1 | 0 | 0 | 0 | 34 | 0 | 35 |
| `implemented and tested` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `experimental` | 12 | 19 | 13 | 5 | 18 | 0 | 0 | 67 |
| `deferred pending evidence` | 1 | 18 | 42 | 25 | 38 | 0 | 0 | 124 |
| `superseded` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `out of scope` | 0 | 0 | 0 | 1 | 1 | 0 | 9 | 11 |
| **All** | 13 | 38 | 55 | 31 | 57 | 34 | 9 | 237 |

The six words, and what each one takes:

- `verified existing`: the behaviour was there before the rebuild, and a pointer to it was opened.
- `implemented and tested`: a named setting or function was read on a named branch, and a named test file exercises it, and none of the reasons under `experimental` applies. It would mean "built, and its tests pass on its branch as reported".
- `experimental`: something is built, and at least one of these holds. Its tests are thin or missing. A known fault is listed against it. It exists twice with different rules and no paired run has compared them. It is not on the base branch `ishnoor/realism-rebuild`. It answers only a part of the issue.
- `deferred pending evidence`: nothing is built that answers it. `needs` says what evidence, or whose answer, would unblock it. Some need only a decision, and say so.
- `superseded`: another issue or rule took its place.
- `out of scope`: nobody means to build it. The usage rules are here too: they stay in force, and there is nothing to build.

**No issue is `implemented and tested`, and that is not a slip.** Every rule on the base branch has a fault listed against it, a second version on another branch, no test of its own, or answers only a part of its issue. Every rule on another branch is not on the base yet.

The fields that say so:

| Field | What is in it |
| --- | --- |
| `disposition`, `disposition_why` | One of the six words, and the reason |
| `needs` | For a deferred issue: what would unblock it |
| `where` | Branch, files and setting names. `register_check.py` fails if a file is not on that branch |
| `evidence_ids` | Claims in `../evidence/` (`R1-` to `R7-`) and in `docs/rebuild/evidence/` (`EC-`, `EM-`, `ES-`, `EV-`). Empty means that nothing was found or looked for |
| `assumptions_and_ranges` | The ranges in the code and what they rest on, as the code or its paper says |
| `test` | Branch and file of the tests |
| `result` | Only what a document on a branch reports as measured, and which document. Otherwise `not measured`: 202 of 237 |
| `checked_by_hand` | `true`: the code named was read, or the code of the gap was opened or searched for on the base branch, and the issue was held against every setting the rebuild branches add. `false`: only the last of these. 195 are `true`. The others are 25 P2, 16 P3, 1 no priority |
| `their_issue`, `their_proposal`, `their_proposal_share`, `their_notes`, `their_code` | What the other register (`docs/rebuild/register/`) says. The proposal is word for word the most common one, and the share says how common. `their_notes` holds each line it only partly agrees with, and why |

821 of its 890 lines name an entry of ours: 685 by the same id, 116 under another spelling, and 20 stand for a group of entries. A line for a group is used only where no other line speaks about the issue.

## Nothing is built for these

P0 and P1 gaps that no branch answers.

| Issue | Severity | Title | What it needs |
| --- | --- | --- | --- |
| RB-075 | P0 | Nobody has checked how good the simulated owner is | Real shops: a year of one owner's orders beside sales, or owners who play the same weeks the simulated owner played. Without either, the founders choose the skill and say so. |
| RB-044 | P1 | New styles are bought one size at a time, not as size runs | Two or three brands' order forms: which styles come only as a size run, and which fill in by the pair. A shop owner can show them. |
| RB-047 | P1 | Ordering a season early earns nothing | One brand's preseason terms sheet (discount, dating, freight). Practice sources give ranges. |
| RB-048 | P1 | Paying early or being a good account earns nothing | How many of a shop's brands offer a discount for paying early, from one owner's bills. |
| RB-049 | P1 | Suppliers never make an offer | Five real offers a shop received, with price, deadline and conditions. A shop owner has them in email. |
| RB-050 | P1 | Old stock has one way out: an anonymous buyer at a fraction of cost | An owner's answer: which brands took goods back or gave markdown money last year, and for how much. |
| RB-051 | P1 | No brand limits how far a shop may discount | Brand price policies are public for some brands. An owner says how many of their lines have one and what happens when it is broken. |
| RB-054 | P1 | A brand cannot drop the shop, and the shop cannot drop a brand | How often a small shop gains or loses a brand in a year, from two or three owners. |
| RB-057 | P1 | Bills are paid in full and in a fixed order, never by choice | An owner's answer: when money was short, who was paid first and who was called. |
| RB-062 | P1 | No customer is a person who comes back | The share of sales to people who bought before, from one shop with a loyalty list. The founders decide whether a hidden person id is worth its cost. |
| RB-063 | P1 | Serving people well brings nobody back | A shop's own count of new and returning customers over two years, or a founders' decision to assume a small effect and say so. |
| RB-065 | P1 | The shop never orders a pair in for a customer | How many pairs a week a shop orders in for one customer, from an owner. |
| RB-068 | P1 | Some days bring many times the usual crowd for no reason | Daily door or ticket counts from one real shop for a year. |
| RB-078 | P1 | Only the refill rule can be swapped for a model's | No evidence needed. A founders' decision on which of the nine decisions gets a policy next. |
| RB-084 | P1 | The owner never chooses which styles to buy | How many styles an owner is shown and how many they take, for one season and brand. |
| RB-095 | P1 | Rent and wages are tuned to a constant measured on the simulator itself | No evidence needed. A decision to work out the share per shop, or to check it again in every release. |
| RB-098 | P1 | Owners never learn, tire or have an off day | What an owner changed after a bad season, from interviews. |
| RB-123 | P1 | No competitor exists, on the street or online | Before and after figures of one shop whose street gained a rival. Large-store openings and closings nearby have been measured. |
| RB-134 | P1 | The one real shop behind many numbers has not been confirmed as North American | Whichever founder spoke to the shop: which country it is in. |

## What this register does not say

- **Built is not validated.** No word here means that a rule is true of real shops. Nearly every range is somebody's assumption, and a study of a chain is not a small shop.
- **Nothing was run for it.** No simulation and no test was run by whoever filled in these fields. `test` names a file that exists and was read or listed, not a pass that was seen here.
- **`result` repeats a document.** Most results rest on one seed and 4 to 12 shops, and several were set aside by the people who measured them.
- **Older money tables leave out card fees.** Every result from `scorecard.py` before `9bcb686` and `69bd13b` leaves out card fees, 1.0 to 3.3% of takings, and keeps a closed shop's stock at cost in three of its four results (NF-63, NF-64). None of those tables has been made again.
- **The branches move.** `where` was right for the branches as fetched on Dec 31, 2026.
- **It does not say how large a gap is.** `severity` is what the audits gave.

## How the ids work

- An audit entry keeps its own id with the audit in front: `A1:RUN-001`, `A2:R-005`, `A3:S-07`. A1, A2 and A3 are the audits by agents 1, 2 and 3. The same letters can mean different things in two audits, so always keep the prefix.
- Entries that had no id in the audit were given one from the place they stand in. `A3:LOOP-3` is the third row of Agent 3's table of loops, and `A1:CASE-NO-4` is the fourth line of Agent 1's list of things an owner would not recognise.
- The title of an `A2:R-` entry is what Agent 2 expected of a real shop. Its summary says what the simulator does.
- `RB-` is a gap. `VE-` is a group of working behaviour that no audit asks to change. `UR-` is a rule about how results are used or described.
- `NF-` is a gap that no audit names. The number is the one it has in `02-newly-found-issues.md`, which skips some, so there are 57 of them up to NF-76. They have no entry and no priority. Their title and statement follow that file. The mechanism was written here.
- The `RB-` numbers follow the order of `register_issues.py`. Add new gaps at the end of that file, or the numbers move, and the build stops because `dispositions.jsonl` no longer fits.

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

There are 137 gaps from the audits, 57 newly found ones, 34 groups of working behaviour and 9 usage rules. This table has the gaps from the audits.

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
python3 ml/scripts/realism_rebuild/register_readiness.py
python3 ml/scripts/realism_rebuild/register_check.py
```

The check looks into the branches with `git cat-file`, so it needs them fetched.

- `register_extract.py` reads the entries that stand in tables and lists.
- `register_hand.py` holds the findings read by hand from the case studies.
- `register_issues.py` holds the issues and says which entries belong to each. A retailer's viewpoint or question that is not named there follows the entry it cites.
- `register_theirs.py` joins the other register, and says which of its ids stand for which of ours.
- `register_readiness.py` writes `../04-readiness-by-task.md` from `issues.jsonl`.
