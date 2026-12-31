# Coverage: what this audit read, how, and what it did not

**Agent 2, simulator reality audit, Dec 30, 2026.** A verdict is only as good as the reading behind it. This file says exactly how far the reading went, so nobody takes "absent" or "present" for more than it is.

## What was audited

| | |
| --- | --- |
| Folder | `ml/src/jambo_ml/simulate/` in the worktree `jambo-shaurya-sim` |
| Branch and commit | `shaurya/simulation`, `b289c9c` (Dec 30, 2026). No simulator code changed during the audit. |
| Settings | The list `EVERYTHING` in `simulate/audit/dice.py`, line 84 |
| Built, and off in that list | `one_back`, `credit_line`, `seasonal_sells_out`, a fixed `markdown_response_share` |

## What this audit did not do

- **Nothing was run.** No shop was simulated, no test was run, no model was trained. Every "from a run" number is quoted from the builders' papers and says so.
- **Nothing was changed** in the simulator, its tests, its settings or any dataset. Nothing was committed.
- **No real dataset was opened.** The Mendeley files and the others stay test-only.
- **No retailer was interviewed.** The fifteen viewpoints in file 01b are imagined and are labelled as such.
- **The inside of functions was not checked.** For most files I read what each part says it does and with which numbers. Whether the arithmetic does what the description says is Agent 1's reading and the builders' tests.

## Three levels of reading

| Level | Meaning | What it supports |
| --- | --- | --- |
| **Full** | Every line read | Statements about how the thing works |
| **Digest** | The file's description, every named number and its comment, every data shape, and every function's description. Function bodies not read. Made with a small script (`digest.py`). | Statements about what exists, what it is meant to do, and its ranges |
| **Search** | Searched for words, then read the lines around each hit | "This topic is absent", or "this paper mentions it" |

## The simulator's code

| Part | Files | Level |
| --- | --- | --- |
| The list of every setting and its explanation: `assembly.py`, class `WorldOptions` | about 500 of 2,161 lines | Full |
| The rest of `assembly.py`; `assembly_back_office.py` (3,292 lines) | | **Not read** beyond a search. These tie the parts together, so *how the parts interact* is the least-checked area of this audit. |
| The audited settings: `audit/dice.py` lines 1 to 125 | | Full |
| How a shop is drawn: `world/business.py` | | Full |
| Shoppers: `world/shopper.py` (the store's rule), `shopper_types.py` (lines 1 to 80), `product.py` and `choice.py` (the discount response), `markdown.py` (lines 18 to 52) | | Full for the parts named |
| The day loop: `core/store_run.py` | description and list of steps; 1,403 lines in all | Digest |
| The rest of `simulate/world/`: more than 70 of its 76 files | | Digest |
| `world/audit.py`, `world/menu_benchmark.py`, `world/promotion_audit.py` | | **Not read** |
| What a shop records and what stays hidden: `observations/observed.py`, `export.py` (top), `core/owner_view.py` | | Digest |
| `observations/hidden.py`, `observations/features.py`, `truth.py`, `measure.py`, `weekly.py`, `reconcile.py`, `inventory/`, `storage/`, `demand/`, `core/` other than the two files above | | **Not read** |
| Comparing buying methods: `decision_table.py` (lines 1 to 104), `assembly_buying_rules.py` (top) | | Full for the parts named |
| Record keeping and losses: `record_habits.py`, `troubles.py` | | Digest |
| The builders' own audit and realism code: `simulate/audit/` (other than `dice.py`), `simulate/realism/` | | **Not read.** They belong to another lane and are checks, not the world. |
| Tests | about 250 test files | **Not read, not run** |

## The builders' papers

| Paper | Level |
| --- | --- |
| `ml/docs/realism/WEAKNESSES.md`, `ml/docs/world/BESIDE-THE-ANSWERS.md`, `ml/docs/world/README.md` | Full |
| `ml/docs/realism/OWNER-ANSWERS.md` (every answer from the one owner and from a founder) | Full |
| `ml/docs/world/WHY-MISSED.md` (why shoppers miss their first choice) | Full |
| `ml/docs/realism/OWNER-QUESTIONS.md` (the 24 questions) | The question list in full |
| `ml/docs/realism/WHY-SHOPS-STRUGGLE.md` (the 26 reasons) | The first 60 lines, which hold both tables |
| `ml/docs/realism/GAP.md` | Headings, and the lines found by search |
| All 109 papers in `ml/docs/` and the 9 in `docs/` | Search, 35 topics |
| The data card (`ml/docs/data-card-synthetic-v1.md`, over 1,000 lines), `handoff-for-ishnoor.md`, `overnight-log.md`, the per-setting papers in `ml/docs/world/` | Search only |
| GitHub issue #1 | **Not read** |

## Agent 1's work

Agent 1 owns the assumption register and the as-built description. I read its progress note and its register's introduction, after my own save point. I did **not** read its register parts while writing files 02 and 03, so the two audits are independent. Agent 1 read function bodies and built the 128 audited shops in memory to count what each drew; on a question of how a rule works inside, or of how many shops have something, prefer its reading to mine.

**One cross-check, made after my files were written.** I searched Agent 1's first two register parts for six facts my main findings rest on. All six agree: seven whole sizes in three shapes, with half sizes, widths and separate men's, women's and children's runs listed there as impossible; weather changing how many people come and "never what they want"; deliveries on the shelf when the doors open; no customer known to the shop; the ordinary shopper never taking another shoe in about half of shops (58 of 128 by its count); and the ordinary shopper reacting to a discount in a minority of shops (51 of 128). Its count of shops with quieter weekends (53 of 128) is higher than the older figure I had used, and I corrected mine. Two audits arriving at the same gaps by different routes is some evidence the gaps are real. It also means findings N-4, N-6 and part of N-7 are not mine alone.

## How "absent" was checked

**In the code.** A script (`topics.py`) searched every code file under `simulate/`, leaving out the builders' audit and realism folders, for 56 topics. Each topic is a list of words a programmer would have to use: for example "commission, spiff, bonus" for seller pay, "queue, too busy, capacity, served" for service limits. For any topic with hits I then read the lines around them, because common words give false hits ("served", "width", "display").

Topics with no hit at all: individual sellers; commission or bonus; sales rep; trade show; gift card or store credit; layaway; return to supplier; haggling or staff discount; tax-refund season; a supplier failing or dropping a shop; early-payment discount; seasonal dating; weddings, proms or local events; tourism; type of location; customer age or income; card settlement delay; receiving delay; damaged or wrong deliveries; employee theft; product category; men's, women's or children's goods; socks, insoles or accessories.

Topics with hits that turned out, on reading, not to be the thing: a competitor as an entity; queues or service limits; display shoes; transfers between shops; brand price floors; the owner being ill or away; taxes (one comment); stockroom limits; an owner receiving or resisting advice; weather changing which products are wanted.

**In the papers.** A second script (`doc_topics.py`) counted mentions of 35 topics across the papers, and I read each hit that mattered. This is how the three groups in file 03 were decided (never raised; noticed but not followed; left out on purpose).

**One failure to report.** My first code search returned zero for every topic because of a shell quoting error. I caught it, discarded those results, and redid the search with the script. A second small search later failed the same way for multi-file lists and was also redone. No finding rests on either failed search.

**Limit of the method.** A word search cannot find a behaviour that is present under a name I did not think of. I reduced that risk by reading the description of nearly every world file. It is not zero.

## The scripts

Kept in `ml/data/_tools/reality-audit-agent-2/` (a folder git ignores): `digest.py`, `topics.py`, `doc_topics.py`, and `extract.py` (used only in the research stage to pull article text from downloaded web pages). All four only read.

## The research behind the real-shop picture

About 40 web searches and 12 page reads on Dec 30, 2026, before any simulator file was opened. 51 sources are listed at the end of file 01, each real-shop line there says whether it rests on a source, on trade knowledge, or on my reasoning. Twelve pages of one consultant's site were downloaded and read by script because the page reader could not read them; three had no article text and are cited only as search summaries. One page refused the request and one PDF could not be read; neither is used. File 01 also lists what I looked for and did not find, chiefly published numbers for *small* shops: return rates, loss rates, record accuracy and conversion all come from chains or from surveys of mixed retail.

## The brief's areas A to P, and where each is covered

| Area in the brief | In my files | Depth |
| --- | --- | --- |
| A. The shop | 01 §1; 02 §1 | Good |
| B. The owner | 01 §2; 02 §2; 03 N-1, N-2 | Good |
| C. Staff | 01 §3; 02 §3; 03 N-7 | Good on absence; nothing to audit inside |
| D. Daily operations | 01 §4; 02 §4; 03 N-7 | Good |
| E. Customers | 01 §5; 02 §5; 03 N-3, N-10 | Good |
| F. Demand | 01 §6; 02 §6; 03 N-4, N-6 | Good on structure; the demand formula itself is Agent 1's |
| G. The outside world | 01 §7; 02 §7 | Medium |
| H. Stock | 01 §8; 02 §8 | Good |
| I. Buying and suppliers | 01 §9; 02 §9; 03 N-5 | Good |
| J. Prices and markdowns | 01 §10; 02 §10 | Medium: the markdown response was traced in code, the rest is digest |
| K. Money | 01 §11; 02 §11; 03 N-11 | Medium |
| L. Records and data quality | 01 §12; 02 §12; 03 N-8 | Good on what exists; leak checks not examined |
| M. Feedback loops | 01 §13; 02 §13 | **Read, not traced.** I say which links exist. I did not follow one shop through a loop in a run. |
| N. Change over years | 01 §14; 02 §14 | Thin: nothing was run |
| O. What the AI can see and is tested on | 03 N-1, N-2, N-3, N-8 | Medium: I did not examine the export or the leak checks |
| P. Validation against reality | 02, "the five questions"; 03 N-9 | Medium |

## The brief's deliverables, and which are mine

Agent 2's assignment is the independent picture and the gap analysis. Of the brief's wider list:

| Deliverable | Status here |
| --- | --- |
| Independent picture of a real shop | Done: files 01 and 01b |
| Gap analysis with priorities | Done: file 02 |
| Unknown unknowns | Done: file 03 |
| Things that happen here and rarely in life | Done: the reverse list in file 03 |
| Questions for real retailers | Done: file 04 |
| What a retailer would recognise, dispute and say we forgot | Done as a hypothesis: end of file 03 |
| Coverage and limits | This file |
| Assumption register, as-built description | Agent 1's |
| Worked case studies of single shops, adversarial test runs | **Not done by me.** They need runs, and I ran nothing. |
| A single realism score | Not given, as the brief asks |

## What remains unaudited, in order of how much it matters

1. **How the parts interact** (`assembly.py`, `assembly_back_office.py`). Each rule may be reasonable and the combination still odd.
2. **A shop followed day by day through a loop** (cash squeeze, record spiral). File 02 says the links exist; nobody in this audit watched one run.
3. **The leak checks**: whether hidden truth can reach a model. I took the separation as described.
4. **Whether the code does what its descriptions say.**
5. **A second season.** No audited run is long enough.
6. **Every real-shop claim marked "Guess" or "Trade" in file 01.** Until a retailer confirms them, the gap analysis compares the simulator with my reconstruction, not with a shop.
