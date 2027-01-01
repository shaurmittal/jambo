# First versions of the other pages

Written Jan 2, 2027 by Claude, for Shaurya and Ishnoor to change. Shaurya asked on Jan 2 for every page in the sidebar to be built now, on demo data, with changes to follow. Until then `docs/04-phase-1.md` kept these six pages as "coming soon" until their own phases in `docs/05-roadmap.md`.

## What these pages are, and are not

- They show the demo store's seeded data, from real tables, under the "Demo data" chip. No store is connected.
- They read. Nothing is ordered, sent, paid or priced from them. Where an owner would expect that, the page says what Jambo cannot do yet.
- Two small things write: logging a request on Missed demand, and the decisions that already exist (Approve, Edit, Skip).
- No language model and no forecast of ours is behind any of them.
- Owners and managers only. Staff see one sentence that says so.

A later phase replaces the demo rows with a store's own files. The pages read the same tables then.

## Shared shape

Title and one plain sentence on the left, the page's one control on the right. Then three or four small cards with the numbers that matter, then the list or chart. Everything that can be filtered keeps its choice in the address, so a reload and a shared link work. Every page has a loading, an empty and an error state, works at 390px, and can be used with the keyboard alone.

## Stock and sizes (`/stock`)

Answers: what do I have, in which sizes, and what is stuck?

- Cards: pairs in stock, money tied up (at cost), styles with a size out, money in slow stock.
- Search by name, filters All / Sizes out / Slow / Overstocked, and a category.
- One row per style: illustration tile, name, supplier, pairs, weeks of stock at the recent pace, a size run with the count in each box (zero is red with words), and a status chip.
- A style opens in a side sheet: sizes with stock and what sold in 28 days, 12 weeks of sales, cost, price and margin, open orders for it, requests for it, and a link to Jambo's suggestion if one is pending.
- Rules (pure functions): "slow" is no sale in 28 days and stock on hand. "Overstocked" is over 26 weeks of stock at the pace of the last 28 days. A style sold out is never "slow". Both limits are ours and are marked as such in the code.

## Missed demand (`/missed-demand`)

Answers: what did people ask for that I could not sell?

- Period 7 / 30 days. Cards: requests, value asked for, left without buying, bought something else.
- Ranked styles with the sizes asked for, and what people took instead.
- The list of requests, newest first.
- **Log a request**: style or free text, size, what happened, what they took instead. It is saved and appears at once.
- The dollars are the price of what was asked for. The page says that not all of it would have been sold.

## Purchasing (`/purchasing`)

Answers: what is on its way, and what should I order?

- Reorders Jambo suggests (pending) and reorders you approved. An approved one says "Not sent. No supplier is connected yet." and offers **Copy order** as plain text, so the owner can send it.
- Orders on their way, with the expected day, "3 days late" where it is, and what has come so far. Received orders below.
- Cards: open orders, money on order, arriving in 14 days, late.

## Suppliers (`/suppliers`)

Answers: who is reliable, and who do I owe?

- One card per supplier: open orders, usual lead time, delivered on time ("4 of 5"), pairs that arrived against pairs ordered, next bill, payment terms.
- With fewer than three received orders the on-time figure is shown as a count, with "too few to judge".
- Bills due in the next 30 days, in order, with the total.

## Profit and loss (`/profit-and-loss`)

Answers: am I making money?

- Last 30 days against the 30 before: sales, cost of goods, gross profit and margin, each expense, and what is left before and after the owner's pay.
- A chart of weekly gross profit and a list of what made the most and the least.
- Cash: the outlook line with the bills that fall due on its days. The line also moves for reasons no row explains, so the page does not say the two add up.
- It says that it is not an accountant's statement, and what it leaves out (income tax and paying back loans). The owner's pay is counted, on its own line.

## Ask Jambo (`/ask`)

The look of `docs/design/ask-jambo-reference.png`: the bear, "I'm Jambo. What can I help with?", a large box, and suggested questions.

- Each answer is worked out by tested functions from the store's tables. No language model writes it. That is Phase 7.
- It knows a fixed list of 18 kinds of question. Typing finds the closest one by its words. When nothing is close, Jambo says it cannot answer that yet and shows what it can.
- Every answer shows the numbers, where they came from, and a link to the page that holds them.
- The Ask bar on Today opens this page with the question. What is typed is never put in the address, stored or logged by our code.
- No paper clip, microphone, saved chats or notifications until they work.

## Done when

- Every number on a page can be traced to rows, and the same number on two pages is the same.
- `pnpm lint`, `pnpm typecheck`, `pnpm test`, `pnpm test:db` and `pnpm test:e2e` pass.
- Each page was looked at next to the reference at 1440px and at 390px.
