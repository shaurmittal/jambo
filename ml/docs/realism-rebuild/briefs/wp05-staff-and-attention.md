# Brief for the wiring session (Safari): WP-05, staff and attention

Read `ml/docs/realism-rebuild/01-plan.md` first: it has the rules every package keeps. This brief is yours to plan and build. Post your plan on issue #1 before the first code, as usual.

- **Your branch:** `shaurya/rr-staff`, cut from `origin/shaurya/realism-rebuild`.
- **Do not edit:** `simulate/realism/`, `simulate/audit/`, anything under `ml/docs/realism-rebuild/` except your own files named below, or another package's new modules.
- **Your papers:** `ml/docs/realism-rebuild/packages/wp05-staff-and-attention.md` (what you built, the assumptions table, the paired runs) and the usual `ml/docs/world/` paper per new module.

## What is wrong today

Three audits measured the same thing (their documents are in `ml/docs/reality-audit/`; read Agent 3's `03`, `05`, `10`, `11` and `14`, and Agent 2's findings F-3, F-4, F-6 and F-7 in `agent-2/02-gap-analysis.md`):

1. **Staff are only a wage bill.** With `cuts_hours` off, sales were identical on 100% of days. One shop sells 54 pairs a day on 42 staff-hours a week. No person exists: nobody is new, good, off sick or gone.
2. **A busy Saturday converts exactly like a quiet Tuesday.** Nothing limits how many shoppers can be served in an hour.
3. **The owner never runs out of time.** The longest gap without an owner action is 1 to 5 days in all 32 shops. Every count, price change, order and bill check happens in full on the evening it is due. 97% of supplier bills are paid on the exact due day.
4. **Mistakes are a steady drizzle.** Each kind of error has one fixed rate per shop. Nothing gets worse on a busy day, with a new hire or in December.
5. **A delivery is on the shelf the instant it arrives**, before the first shopper of the day.

## What to build

Each as its own setting in `WorldOptions`, off by default. Split or merge the settings as the code suggests; the names are yours.

1. **People.** A small roster per shop that fits its wage bill and hours: who is on the floor each hour (the owner counts as one when they work the floor), each with a tenure and an ability. People are absent some days and some leave; a replacement takes weeks to find and starts slow. The roster is the shop's own record (a schedule table in the observed layer is reasonable: Jambo has a Schedule page) and ability is hidden.
2. **Capacity.** Each person can serve only so many shoppers in an hour. When more come than can be served, some wait, some leave unserved (they asked for nothing, so the till and any request log never see them), and those served get less help: fewer second items, fewer substitutes offered, fewer names taken. `cuts_hours` must now cost sales when it cuts into busy hours and cost nothing when it trims dead ones.
3. **Ability.** A better seller converts more of the same shoppers and saves more sales when the first choice is missing (finds the pair, offers the next size or another style). A new hire does less of both for a while.
4. **Workload and mistakes.** The existing error rates (wrong rings, wrong boxes, receiving errors, late entries) lean with how stretched the floor was that hour or day and with how new the person is. Keep each shop's yearly level near what it draws today, so that the change is in when errors happen, not in how many.
5. **Receiving takes time.** A delivery waits until somebody has the time to open, check and shelve it. On a stretched day it waits; the wait can run to days at peak. Until then it is in the building (truth), not sellable, and the records say whatever the shop's habit says (received when the box lands, or when it is entered).
6. **The owner's evening is finite.** A budget of attention per evening that shrinks after a long day on the floor and in peak weeks, and days when the owner is away (a trade show, an illness, a holiday). Each owner task (look at the stock list, reorder, re-price, check a bill, pay, count) costs some of it. What does not fit is left and carries forward, by the owner's own priority. Bills can now be late because nobody got to them, not only because there was no money. Looking at every size of every style every evening should stop being possible in a shop of any size.

## What must be true when you are done

Paired runs on the four development seeds (42, 7, 11, 23), the same shops with one thing changed, each reported per shop and split into shops with money and shops without:

| Test | Today | After |
| --- | --- | --- |
| `cuts_hours` off against on | Sales identical on every day | Sales differ. Cutting hours loses sales in shops whose busy hours were already tight, and loses close to nothing where the floor was idle |
| One more person on the busiest day against the quietest morning | No difference | More sales on the first, only more wages on the second. The size of both is reported, not chosen |
| A shop loses its best seller for six weeks | Cannot happen | Sales, saved sales and mistakes move for those weeks and recover with the replacement's learning |
| Longest gap without an owner action; share of bills paid on the due day | 1 to 5 days; 97% | A spread that depends on the owner and the season. Report what it is |
| Errors against how busy the day was | No relation | Errors bunch on stretched days. The yearly total stays near today's |
| Days from a box arriving to its first sale, December against February | Same day | Longer when the floor is stretched |
| Each new setting off | | Both reference fingerprints unchanged |

Also run the case that would embarrass the package: a rule such as "always add staff" or "always cut to the least hours" across all shops. If either wins everywhere, the package is not finished. Say what you found.

## Numbers

A research agent is gathering outside evidence on staffing and conversion, new-hire learning, turnover, the owner's hours and error drivers. It lands in `ml/docs/realism-rebuild/evidence/` on the integration branch (`R2-…`, `R7-…`, `R1-…`) within hours. Until then draw from wide ranges and mark each number "our assumption". When the evidence arrives, reconcile each number with it and say which class it has (plan, rule 4). Known starting points from the literature, to be checked against those files and not taken from this line: understaffed hours lose a measurable share of sales in store-traffic studies (Perdikaki, Kesavan and Swaminathan 2012; Mani, Kesavan and Swaminathan 2015), and record errors rise with sales volume, variety and staff turnover (DeHoratius and Raman 2008).

## What to hand back

The guide's handoff on issue #1: branch, commit, pushed or local, files, tests, interface changes, next dependency. Plus the package paper with the assumptions table and the paired-run tables, and a plain list of what you did not get to.
