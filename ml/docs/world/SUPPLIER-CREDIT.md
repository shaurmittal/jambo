# Buying on credit

With `supplier_credit` an owner orders before the money is in, and a supplier who is paid late stops
trusting the store. Off by default. The code is `world/supplier_credit.py`. Ishnoor asked for both parts on
28 December 2026.

**Every number is our assumption.** None was measured in a store, and none comes from a dataset.

## Why

A store had 30 days to pay and never used them. Its owner only ordered what the cash covered after
everything that was owed and on order. **In 128 stores and 480 days, 31 of 563,983 suppliers' bills were
paid late, and none by ten days** (counted once). So a supplier's patience did not matter, and a busy
store with little cash could not grow into its sales.

## What is drawn

| What | Range | Drawn | Why this range |
| --- | --- | --- | --- |
| Owners who never spend ahead | 20% of stores | | Some pay for everything from the till |
| Weeks of coming sales the others count on (`weeks_ahead`) | 1 to 8 | Evenly, per store | From a careful owner to one who fills the shop on hope |
| A supplier's limit (`limit_weeks`) | 4 to 16 weeks of what the store was expected to buy there | By ratio, per supplier | From a first small account to an old friend |
| Days late until it wants cash on delivery (`cash_after`) | 5 to 45 | By ratio, per supplier | From a strict firm to one that lets it go |
| Days on top until it sends nothing (`stop_after`) | 10 to 60 | By ratio, per supplier | Few cut a customer off in the first week |
| Days without such a late bill until there is credit again (`trust_days`) | 30 to 180 | By ratio, per supplier | Trust comes back slowly |

## How it works

1. **What the owner may spend** is the cash, and on top of it some weeks of what the store took lately
   (sales less refunds of the last 28 days). Never more on top than the limits of all suppliers that give
   credit now. It is one sum, because a bill that can wait frees the cash for another supplier.
2. **Nothing else about ordering changes.** What is owed and on order still comes off first, and so do the
   next rent and payday.
3. **A bill too late:** new orders from that supplier are due on the day they come, and its limit is gone.
4. **Later still:** it takes no orders. What is on its way still comes. The rest of the shop goes on.
5. **Once it is paid** it wants cash for a while, and then gives credit again.

## What it leaves out

- **No interest and no fees** for paying late.
- **An owner who has no cash on delivery day still gets the box.** The bill is then late, and the supplier
  stops soon after.
- **A supplier that is new after the opening** raises no limit.
- **No other loans.** They belong to the money that leaks away.

## What is hidden

The draws are in the manifest under `resolved`, and never in the store's records. The records show what
follows: when a bill was due, when it was paid, and that the orders stopped. So how a supplier treats a store
on any day can be worked out from its bills and the manifest. The test does that.
