# An owner who does not always take the advice

Without this a simple buying rule decides every refill of a shop, on every evening, to the unit. That is no owner with an assistant. It is the assistant alone in the shop, and what it earns is what perfect obedience earns. No product gets that (reality audit, Agent 2, N-2; register issue RB-077).

**The setting is `advice_adoption`, off by default.** The code is `world/adoption.py`, and `adopted` in `assembly_buying_rules.py`. It does nothing under the owner's own rule.

## How it works

- **The rule's refills are advice.** The owner still has a plan of their own for the same evening: what the world's own buying policy would have ordered of the same lines.
- **Not looked at.** On some evenings the owner does not open the advice, and orders by their own plan.
- **Followed.** A line of the advice is ordered as it stands.
- **Changed.** Or the owner moves it towards their own number. Some go all the way, which is ignoring the advice.
- **An answer stands for four weeks.** An owner who changed the advice for a size changes it the same way every evening of that spell, with that evening's numbers. Each size has spells of its own. As first written the dice were thrown again every evening, and since a rule repeats tomorrow what was not ordered today, an owner who "follows half the advice" had followed 98 lines of 100 within a week (independent audit, Dec 31, 2026). **Every result with this setting from before that day measured near-obedience.**
- **The owner remembers the stock each side wanted.** An owner who met the advice half way ordered 6 where it said 12. The next evening the rule advises the missing 6, half way to that is 3, and within days the owner had bought 11 of the 12. The other way round was as wrong: advised to buy less than they meant to, they bought the rest of their own number over the next evenings. Both come from reading an order as if it were a wish: an order says how much is missing up to the stock somebody wants, and says nothing once that is reached. So the owner keeps, for each size, the stock the advice last wanted and the stock they last wanted themselves, and orders up to a point between the two. A test shows it both ways: 14 in the shop without the memory, 9 with it.
- **The money is the same.** The best sellers come first, and a line that does not fit is put off.

No record says what was advised. The orders only come out differently.

## The numbers, and where each comes from

| What | Range | Class | Why this range |
| --- | --- | --- | --- |
| Advised lines taken as given (`FOLLOWS`) | 25 to 80 of 100, most often 50 | measured-adjacent | The country managers of a fashion chain took a pricing tool's advice as given in 61 of 100 decisions where the chain owned the stores and 46 of 100 where franchisees did, in the first season (R7-001). After one change to the screen the average was still under 70, which is one chain's figure and no ceiling (R7-004). Those are a chain's managers and prices, not owners and refills, so the range is wide |
| Evenings on which the owner looks (`LOOKS`) | 50 to 100 of 100 | our assumption | Nobody has measured how often an owner opens a daily list |
| How long an answer to one line stands (`STANDS_DAYS`) | 28 days | our assumption | Nothing was found on how soon an owner reconsiders a refill they turned down. Four weeks is the span the owner's own plan looks back |
| How far a changed line moves to the owner's number (`OWN_WEIGHT`) | 30 to 100 of 100 | our assumption | People order towards what they have seen before, by 20 to 79 of 100 of the way in ordering experiments (R7-046). That is a pull towards average demand and not towards an own plan |

## What it does not do

- **Trust does not move.** In experiments one visible error lowers reliance by 0.11 to 0.27 on a scale of 0 to 1 at once (R7-013). Here an owner follows as often in the last week as in the first.
- **A longer list is not worth less.** The evidence conflicts (R7-033, R7-003).
- **The season does not matter.** Managers changed advice more at the end of a season, and more often to cut deeper (R7-002).
- **Being allowed to change it does not raise use.** In experiments it does (R7-011).
- **Only refills.** First buys, counts and markdowns are the world's own under every rule, so no advice on those can be tested yet (register issue RB-078).
- **Under a simple rule every owner looks back 28 days**, also in the plan of their own that the advice is set against.

## What would settle the open numbers

The decision log of the product itself, once shops use it: every Approve, Edit and Skip with the advised and the final number. Until then the shares are ranges to sweep, and any result should be shown at perfect obedience, at the drawn shares and with a stubborn owner.
