# Questions for shop owners

For Ishnoor and Shaurya, to ask two or three owners of independent shoe or clothing shops. About ten minutes. Rough answers are fine, and "I don't know" is an answer.

**Why we ask.** Many numbers in our made-up shops are our own guesses. We may not copy them from the real test data, because that data has to stay a fair test. What an owner says is the honest way to set them.

**Before you start:** say that you want rough numbers, not their files. Do not write down names of customers or staff. Note the kind of shop, its city and roughly how many people come in on a normal day.

## Short version, to paste into a message

28 Dec 2026, for a second and a third shop, best a small one with 50 to 150 styles. Shop A is large. The questions are the ones where our made-up shops are least sure today.

> Hi! We're building a tool for independent shoe and clothing shops and want to get the basics right. Could you answer these from memory? Rough guesses are perfect, and "don't know" is fine too. Please don't send any files or names.
>
> 1. About how many styles do you have in the shop, and how many people come in on a normal day?
> 2. When you buy a new style, how many do you get of a common size, and of a rare one?
> 3. Out of 10 styles, how many sell nearly every week?
> 4. What do you do with styles that don't sell? After how long, how much off, and how long until they're gone?
> 5. When new styles come in, do you drop about as many old ones, or does the range keep growing?
> 6. How often does money stop you from ordering what you'd like to?
> 7. How often do you place orders: daily, weekly, monthly?
> 8. A customer's size is missing. Out of 10, how many take another shoe, wait while you order it, or leave?
> 9. When a delivery is late, do you cancel it? After how long?
> 10. Out of 100 things sold, how many come back?

Questions 5, 6 and 7 are new here: they are about shelves that fill up, shops that run short of money, and owners who order seldom ([`WEAKNESSES.md`](WEAKNESSES.md), [`GATE.md`](GATE.md)).

## The five that matter most

1. **How many different styles do you have in the shop right now?** In how many colours does a usual style come?
2. **When a new style comes in, how many of each size do you buy?** Is it the same for the middle sizes and the end sizes?
3. **Out of ten styles, how many sell nearly every week, and how many hardly sell at all?**
4. **When you mark something down, what usually happens?** Does it sell faster, a little faster, or no differently? How far do you have to go before it moves?
5. **How many suppliers do you buy from in a year?** How many of them bring most of your goods?

## If there is time

6. **How many new styles come in each season, and when?** How long does a style stay before you stop buying it?
7. Do you buy single sizes, or boxes with a fixed mix of sizes? If boxes: how many pairs or pieces, and can you refill one size later?
8. How long do deliveries take, and how often are they late or incomplete?
9. How often is a bill wrong? What do you do then?
10. Is a weekend busier, quieter or the same as a weekday? Which day is best?
11. Which months are best and worst, and how large is the difference?
12. When your size is not there, what do shoppers do: take another one, let you order it, or leave?
13. Out of a hundred things sold, how many come back?
14. When you count the stock, how far off is the computer?

## Added in the night of 28 December

What the builders and the audit lane found in our made-up shops, and cannot judge. Ishnoor can answer many of these alone. One word is enough.

15. **How busy is the time before Christmas, and Black Friday?** Is the shop closed on 25 December? (Today we have no such season, and 25 December is among the five best days.)
16. **When a new style comes in, how often is a size sold out in the first month?** (Today about four in ten shoppers miss their first choice in that month, or more.)
17. **Do you buy more of a new style that you believe in?** How often are you right?
18. **Do some styles run small or large, so that other sizes sell?** (Today every style in a shop sells in the same mix of sizes.)
19. **Can two sizes of the same shoe have different prices on the same day?** (Today they can.)
20. **What is the latest a delivery ever came?** Do you cancel after some time? (Today it can be 157 days late. This becomes 120.)
21. **How long does something lie unsold before you mark it down?** (Our range is 20 to 180 days.)
22. **When you add more styles, do you sell more in all,** or the same number spread over more styles? (Today: the same number.)
23. **Is every weekday about the same, and is Saturday like Sunday?** (Today they are nearly the same.)
24. **Did your sales grow or shrink over the last two years, and by how much?** (Today no shop grows or shrinks.)

## Where each answer goes

| Question | What it sets in the made-up shops |
| --- | --- |
| 1, 3, 6 | How many items a shop carries, and how rarely they sell. Our largest gap |
| 2, 7 | Opening stock, pack sizes and mixed cartons |
| 4 | In how many shops a markdown sells more, and from how much off |
| 5, 8, 9 | How many suppliers there are, how late they are and how often a bill is wrong |
| 10, 11 | Weekends and seasons |
| 12, 13, 14 | Other sizes taken instead, returns, and mistakes in the stock count |
| 15, 23, 24 | `store_calendar`: the season, holidays, weekdays, and shops that grow or shrink |
| 16, 17, 19 | `catalog_habits`: first orders. Prices per size |
| 18, 22 | The mix of sizes per style, and whether a wide range brings more sales |
| 20, 21 | `supplier_habits` and `owner_habits`: the ends of the ranges |

**Two or three owners do not give an average.** Use the lowest and the highest answer to check that our range is wide enough to hold them, and make it wider than that. Write down who said what (shop A, B, C) in `docs/DECISIONS.md`, as an assumption with its source.
