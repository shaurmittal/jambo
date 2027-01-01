# Owners who stop although the shop could go on

**The setting is `owner_leaves`, off by default, and in `REBUILT` since 2 January 2027** (read and judged by the independent checker). It needs `fixed_costs`, `rescues`, which knows how a shop closes on purpose, and `costs_of_sales`, which says which shop is new. The code is `world/owner_leaves.py`, and the patch that connects it is `trial/closings-runtime.diff` (cut for `9aaab91c`, and joined by the Mac on `57720e25`).

## Why

Every shop in our world that closes does so because the money is gone. In real retail that is the smaller part. Of US retail firms with staff that closed in 2017, 28 of 100 named too little cash or sales. 34 had sold the shop, 22 retired, and 5 or 6 named illness or death (R4-068, several answers allowed).

It matters for question 5.6, "will this shop close?". If the bank balance is the only reason, a model that looks at the bank seems nearly perfect. In a real street it cannot know that somebody is 67 and tired.

## What happens

| | Retires | Falls ill or dies |
| --- | --- | --- |
| How often, of 100 older shops in a year | 1.3 to 2.2 | 0.3 to 0.6 |
| From the decision to the last evening | 42 to 120 days | 0 to 28 days |
| Last sale | 20 to 50% off everything | None |
| Orders after the decision | None | None |

Each run draws its own two chances. Every day is as likely as any other. The shop's own books never say why, and the bank can be full. The reason is in the hidden table `rescue_steps` (`retires` or `illness` instead of `close`).

## Where the numbers come from

- **How often:** 6 to 10 of 100 shoe and clothing firms that exist for some years close in a year (R4-037, R4-038, US Census). 22 of 100 of that is 1.3 to 2.2, and 5.5 of 100 is 0.3 to 0.6. **The multiplication is ours.** It takes for granted that shoe shops close for the same reasons as all retail, and some owners gave more than one reason.
- **How long and how deep the last sale is:** our assumption. What would settle it is two or three shops that really held one: the first day, the last day and the signs in the window.

## For question 5.6, "will this shop close?"

The independent checker read this rule and added two things.

- **Score a forecast only up to the evening of the decision** (`tells`), not up to the last day. After it the shop orders nothing, so anybody can see the closing coming.
- **Two owners in 100 a year are too few to measure in 60 shops.** Such a run cannot show whether a forecast of this works.

## Simple on purpose

- **No shop is sold to somebody else.** It is the most common reason of all, and it is hard to do well: the shop goes on, with another owner's habits and often with other records. Left for later.
- **Age does not count.** 53 of 100 retail owners are 55 or older (R4-070). Here every older shop has the same chance.
- **No season.** Many may wait for the lease to end, or for Christmas to be over. We have no number for that.
- **The last sale sells little.** In the one shop that was looked at, prices fell by a third and as many pairs were sold as without the sale, since no new boxes came. A real closing sale is meant to empty the shop. How strongly people answer to a last sale is the same rule as for any other sale, and was not touched.

## What to expect

About 2 more closings in 100 older shops a year, so 1 in 60 shops in one year. That is far too few to measure in a run of 60. It is there for the truth of the reasons, and it does not mend the second year, in which too many shops close for want of money.
