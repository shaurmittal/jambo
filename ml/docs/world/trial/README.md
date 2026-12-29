# Trial code

`rescues-runtime.diff` is the changed copy of the runtime that the trial of [RESCUES.md](../RESCUES.md) used, made on commit `7ef7537`. Apply it from the top of the repository with `patch -p1`.

It is here to be read beside the list in that paper. Do not merge it: it switches things on through globals, has no tests, and does `ask for time` in a short form.

`order-days-runtime.diff` is the newest and has both others in it. It adds `order_days` (`OD`) and the money that stays for the shelves (`SH`, `_short`).

`owner-pay-runtime.diff` is the same for the trial of [OWNER-PAY.md](../OWNER-PAY.md), also on `7ef7537`. It has the first one in it, and `smallest_shop`, `largest_shop` and `nearest_box` in a short form.
