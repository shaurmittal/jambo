# A coin for first markdowns (`markdown_coin`)

2 January 2027, independent checker. Off by default, and **not for the settings of a usual made-up shop**: it is an experiment and no habit of shops.

**Why.** An owner cuts a shoe because it has stopped selling. So "sales before and after a cut" mixes two things: what the cut does, and what the owner saw in the shoe. On today's version the first way says that a cut shoe sells 1.1 times as much, and a coin says 2.4 times (`docs/rebuild/readiness/READINESS.md`, 16 shops). A model that learns from usual runs would learn that markdowns hardly work.

**What it does.** On the evening on which a shoe would get its first markdown a coin is tossed, once in its life and for all its sizes.

| | |
| --- | --- |
| Half of the shoes | Cut as without the coin, the next morning |
| The other half | Keep their price for 13 weeks. After that the owner does as they like |

- The owner does not know of it. Orders, drops and clearing out go on as before. An owner who clears out to save the shop does cut a shoe that is waiting.
- The hidden table `markdown_coins` has one row for each coin: the shoe, the evening, the markdown that the owner had in mind, what the coin said, and when the shoe is free.
- A shoe has the same coin whatever else happens in the shop.

**How to read it.** Compare the shoes by what the coin said (`cut`), and never by what became of them later. Within one shop, because shops differ more than the cut does.

**What it does not say.**
- Which depth is best. The owner picks the depth, and 95 of 100 first cuts in the trial were 20 to 29%.
- What the shop as a whole gains. The pairs that a cheap shoe sells more are in part taken from the shop's other shoes, and a shoe that waits loses some to one that is cut. So the coin makes the effect look larger than it is for the shop. Two runs of the same shop, with and without markdowns, answer that.
- Anything about real shoppers. How much they mind a price is our assumption.

**Not checked:** whether shops that toss the coin close more or less often than others.
