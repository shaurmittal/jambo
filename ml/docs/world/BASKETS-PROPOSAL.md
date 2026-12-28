# Proposal: a shopper who buys two things

**Built since, with two changes: see [Baskets](BASKETS.md).** For the integrator, who owns the tables. Written 28 December 2026 by the world lane.

## What is missing

Every sale here is one unit to one person. In a real shop someone buys the shoes and then socks, or the same shirt
in two colours. Three things follow that no store of ours can show:

- **An empty shelf can cost two sales.** Someone who came for the shoes and does not find them does not
  buy the belt either.
- **Things sell together.** A best seller brings in sales of a slow item, and dropping it loses both.
- **Sales come in small clumps.** One busy shopper is not two shoppers.

## The proposal

**A basket is one visit with one or two requests.** The second is an ordinary request of its own.

1. The first request is drawn exactly as today, with the same dice.
2. In some visits there is a second wish, drawn with dice of its own. It is another item for the same
   person, so in the same size, and usually of another style. Now and then it is the same item once more.
3. **The second wish counts only if the first one was met,** by the first choice or by something else. In some
   visits it stands by itself, and that person buys it anyway.
4. Each of the two can be returned alone.

| What a store would draw | Today | Range | Why |
| --- | --- | --- | --- |
| Buyers with a second wish | None | 0 to 30% in shoe shops, 5% to 50% in clothing shops | Few people buy two pairs of shoes, and many buy two shirts |
| Of these, the same item again | | 0 to 30% | Socks and plain shirts, and never shoes in our shoe shops |
| Second wishes that stand by themselves | | 0 to 50% | From "it goes with the dress" to "I also need" |

These are assumptions, not numbers from a store. Three things or more are left out: they are rare, and they need
nothing new later.

## What we need from the runtime

1. **A second request of the same visit,** at the same minute, with the id of the visit and `/2` at the end.
   `Request` gets one new optional field: the request it depends on. `_serve` skips it when that one was not met.
2. **One new column in the observed `sales`:** a receipt number, the same for both lines of a basket. A real till
   has it. It must not count shoppers who left with nothing, so it is numbered the way the visible ids are.
   Without the column the two lines still share their minute, so it gives nothing away that is not seen already.
3. **The hidden outcomes:** a second wish that was never spoken, because the first was not met, is a lost sale of
   its own kind. It needs a mark of its own. Without one it is either counted as asked for or forgotten.
4. **Door counts stay.** Two requests are one visit.

**No line needs more than one unit.** Two of the same item are two lines on one receipt.

## What we have to agree on first

- **More sales, or the same?** We propose more: the second wish comes on top. Opening stock then has to grow with it,
  or every store opens short. The world does that part.
- **What is true demand for a wish that was never spoken?** We propose to leave it out of what a forecast is scored
  on, and to count it in the money that an empty shelf costs.

## Our advice

**Build it after breadth, or not at all before the first models.** It changes a visible table, the hidden table and
the scoring, and it moves every number. A forecast per item gains little from it. It matters once Jambo
advises on what to put together or what to drop.
