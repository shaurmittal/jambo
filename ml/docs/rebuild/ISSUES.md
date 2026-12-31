# The canonical issue list

One row per real problem. Every entry of the three audits (and every new finding) points to one of these, or to `OK`
(existing behaviour, verified in code), or to `NEW-...` when none fits. The status of each issue is kept in `PROGRESS.md`.

| ID | Problem | Main sources | Risk |
| --- | --- | --- | --- |
| C01 | Marking down always loses: old stock keeps its full worth, leftovers cost nothing, discounts move few shoppers | A3 #1, sc.12, P0-4; A2 reverse list | P0 |
| C02 | Stock is free: no holding cost, no space limit, free opening stock in comparisons | A3 #2, P0-3 | P0 |
| C03 | Staff do not sell: no service capacity, cutting hours is free | A3 #3, sc.1, P1-5; A2 N-7 | P0 |
| C04 | The owner is deaf: hears nothing of missed requests | A3 #4, sc.6, P0-5; A2 N-1, N-3 | P0 |
| C05 | No partial request log exists for a model to read | A2 N-3 | P0 |
| C06 | The owner is tireless: no days away, no limit on attention, no slipped tasks | A3 #5, sc.2, P1-4; A2 N-7 | P0 |
| C07 | Wrong records barely matter: spot checks are too frequent, exact and free; errors have no pattern | A3 #6, sc.9; A2 N-7 | P0 |
| C08 | Good service and wanted products never bring anyone new; regulars do not exist | A3 #7, sc.4, P2-1, P2-2; A2 N-10 | P1 |
| C09 | The price on the tag has no effect on demand | A3 #8, P1-9 | P0 |
| C10 | Seasons start on random days; products have no kind (boot, sandal, all-year) | A3 #9, P1-1; A2 N-6 | P0 |
| C11 | Weather has no spells and does not change what is bought | A3 sc.11, P1-2; A2 N-6 | P1 |
| C12 | Shops that were never businesses; traits drawn independently of each other | A3 #10, P0-6; A1 SHOP-012 | P0 |
| C13 | Advice is carried out exactly and at once; no approve, edit, delay, skip or trust | A2 N-2 | P0 |
| C14 | The owner's skill is not calibrated; a plain weeks-of-stock rule beats them | A2 N-1; A3 #23 | P0 |
| C15 | Shoe sizes: no half sizes, widths, or men's/women's/kids' runs; flat size curves in a third of shops | A2 N-4; A3 P2-5 | P1 |
| C16 | Suppliers never offer anything (closeout, early booking, bundle, deadline, swap, return) | A2 N-5; A3 sc.8, P1-8, P2-11 | P1 |
| C17 | Bills: no early-pay discount, no choice of whom to pay, no part payment, no price for lateness | A2 N-5, S-10; A3 P1-7 | P1 |
| C18 | Missing outgoings: sales tax held then remitted, utilities, insurance, marketing, software, surprise bills | A2 N-11; A3 P1-7 | P1 |
| C19 | An order costs nothing to place; no freight or handling per shipment | A3 P1-3 | P0 |
| C20 | Receiving is instant; no back room, no waiting boxes | A3 P2-8; A2 N-7 | P1 |
| C21 | Records are wrong inside a perfect file: no misc key, duplicate codes, unlinked returns, migration, missing history | A3 P1-6; A2 N-8 | P1 |
| C22 | Return rates of up to 40%; worn goods refunded in full after months | A3 P1-11; A2 reverse list | P1 |
| C23 | Traffic shocks of up to eight times normal with no cause | A3 P1-10 | P1 |
| C24 | Shops in one place do not move together; no competitor; nothing good happens from outside | A3 sc.5, P2-3; A2 S-12 | P2 |
| C25 | How decisions are scored: missed sale at list price, holding cost added afterwards, averages over dying shops, no paired policies beyond buying | A3 doc 15; A2 N-1, S-9 | P0 |
| C26 | Runs too short to see two seasons; one first day; no "same week last year" | A2 S-7 | P1 |
| C27 | No markdown floors (MAP) or prices agreed at the counter | A2 N-5, N-12 | P2 |
| C28 | Stock in the shop that cannot be sold or cannot be found: holds, display pairs, misplaced pairs | A2 S-3; A1 RUN-015 | P1 |
| C29 | Shops that sell shoes and clothes, add-on goods, special orders, widths of trade missing | A2 S-4, S-5; A3 P2-6, P2-7 | P2 |
| C30 | The owner never learns: habits drawn once and kept | A3 P2-9; A2 reverse list | P2 |
| C31 | The same product does not exist in two shops; brands have no life | A2 S-2; A3 P2-4 | P3 |
| C32 | Canada is the US with another currency; no exchange rate, tax differences | A2 S-8 | P2 |
| C33 | The one real owner's answers may be from outside North America | A2 N-9 | P1, founders |
| C34 | Leaks and shortcuts: opening depth hints at hidden pull, perfect daily stock history, fixed appeal for life | A3 doc 15 | P0 |
| C35 | Customers: a share of shops where nobody takes a second choice; missions, budget, fit, group visits absent | A2 reverse list; A1 CUST | P2 |
| C36 | Weekly pattern: too many shops quieter at weekends; hours the same every day | A2 reverse list; A1 SHOP-004, 007 | P2, founder decided |
| C37 | Papers, names or settings that disagree with the code | A1 discrepancies | P2 |
| C38 | The store's end: closing stops the story, leftover stock has no price | A1 RUN-016 | P2 |
