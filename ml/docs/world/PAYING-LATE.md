# What it costs a shop to let its largest brand wait

**A finding. No rule and no number was changed for it.** The checks lane asked on 2 January 2027 for 5.7 (whom to pay first): what does paying a brand late cost the first, the third and the sixth time?

**In this world: nothing that can be seen, not even the sixth time.** The brand reacts, and the shop does not feel it.

## How it was measured

21 shops (seeds 42, 7, 11 and 23), 420 days, `REBUILT` on `0169fd55`, computed once. Each shop is held against itself. In the second run its owner lets the bills of **the brand it plans to buy most from** lie on purpose. There are six stretches of a year for it, 50 days apart, and which of them come first is drawn for each shop, so the first time is not always January. Everything else is as it was. The other shops that I had planned did not finish. They were mostly the large ones, which take longest, so this is a table about small and middle shops.

"Worth" is the money in the bank less what is owed, and the stock at cost, on the last day. All numbers are for the middle shop, in points of a year's sales or per cent. In brackets: where the middle shop lands in 90 of 100 draws of shops.

| Late on purpose | Shops in which a bill was due then | Gross margin | Worth at the end | Pairs of that brand sold | Days on cash terms | Mornings on which it kept boxes back | Closed, with and without |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Six times, two weeks each | 21 | +0.1 (0.0 to +0.2) | 0.0 (0.0 to +0.2) | 0% (-0.1 to 0.0) | 0 | +2 | 4 / 4 |
| Once, for a month | 14 | 0.0 (-0.1 to +0.4) | 0.0 (-0.1 to +0.5) | +0.1% (0.0 to +0.6) | +67 | +5 | 1 / 2 |
| Three times, a month each | 21 | +0.2 (0.0 to +0.8) | +0.1 (-0.2 to +0.6) | 0% (-0.6 to +0.7) | +82 | +28 | 3 / 4 |
| Six times, a month each | 21 | +0.2 (-0.1 to +1.2) | +0.2 (-1.7 to +0.8) | +0.9% (-0.6 to +3.8) | +165 | +41 | 3 / 4 |

- **The brand does react.** After being paid a month late six times, it wants cash on delivery on 165 more days of 420, and on 41 more mornings boxes that were ready stay with it.
- **It costs no sales.** The boxes come as soon as the bill is paid, and a shop with weeks of stock does not miss them.
- **Single shops move by more than a point both ways** (7 lose and 6 gain when it is six times a month). One order that falls on another day changes what follows. That is chance and no price.

## Why it is free

The first three are read in the code. The fourth is what I think, and I did not test it.

1. **A lost credit costs only the wait for the money.** Who has the cash pays on delivery and goes on. Only a shop without it feels it, and such a shop is in trouble for other reasons.
2. **Nobody charges anything.** No brand asks for a late fee or for interest, and no discount is lost.
3. **Nothing is remembered.** After 30 to 180 days on time the brand is as before. The next year's allocation, the good sizes and the first boxes of a season are the same.
4. **There is too much stock.** A box that is kept back for two weeks is not missed by a shop with half a year of shoes. When stock is believable, the same table may look different.

**What `supplier_ends_it` does is not in here.** It begins after months, and nobody waited that long in these runs.

## What this means for 5.7

**A model that learns here whom to pay first learns to let everybody wait.** Nobody may take that as advice. 5.7 stays C.

What a brand really does to a shop that pays a month late, three times, is a question for the founders (38 asks for the small supplier, 43 for the large brand). I built nothing for it, for a price of our own choosing would be learned as if it were true.

## What this does not show

- One brand of a shop was late, and not all.
- Two weeks or a month, and not three months.
- It was late on purpose, with the money in the bank. A shop that cannot pay is another matter.
