"""Entries read by hand from the two case-study papers, where the findings sit in prose.

Agent 1's ten reconstructions (Part B) and shop profiles (Part A), and Agent 3's ten stores.
Each line: id, title, summary. The issue each one belongs to is in `register_issues.py`.
"""

from __future__ import annotations

# ruff: noqa: E501, ANN001, ANN201 -- mostly lines of prose, and small helpers.

A1_FILE = "13-ten-simulated-store-case-studies.md"
A3_FILE = "agent-3/13-ten-simulated-store-case-studies.md"

A1 = [
    (
        "CASE-REC-1",
        "An ordinary working day: nobody serves anyone",
        "Shop G, 29 April 2026: 25 of 30 asks ended in a sale. The day holds no record of who served, how long anyone stayed, how people paid, or sales tax.",
    ),
    (
        "CASE-REC-2",
        "The busiest day: $107,529 in six hours on a normal day's wages",
        "Shop I, 27 December 2026: 4,271 visitors, everyone served at once, on a wage bill of about $1,050 a day. The audit says the size of the swing is the issue, not that busy days exist.",
    ),
    (
        "CASE-REC-3",
        "A bad day: no lost customer is written down anywhere the owner can see",
        "Shop A, 15 February 2026: 39 visitors, eleven asks, three sales. The shop's own records show three sales and four refunds and nothing about the customers let down.",
    ),
    (
        "CASE-REC-4",
        "An item wanted for fifteen months that never came, and was put on offer five times while unavailable",
        "Shop A, style 17 in sand: asked for first 178 times, 16 got it, 87 left with nothing. The shop received 14 of the 95 it ordered. No chasing call, no second source, no record of the lost sales.",
    ),
    (
        "CASE-REC-5",
        "An owner who cancels goods that are about to arrive and re-orders them from the same late supplier",
        "Shop G, August 2026: 101 lines (1,038 pairs) cancelled, of which 1,021 pairs were on their way. 529 asks left with nothing in August against 93 in July. There is no conversation and no revised date.",
    ),
    (
        "CASE-REC-6",
        "A shop that could never have worked closes after 96 days",
        "Shop J: net takings of about $2,650 a month against fixed costs of about $2,780 before buying a shoe. The run simply stops, with no closing sale and 608 pairs on the shelves, more than on day one.",
    ),
    (
        "CASE-REC-7",
        "A change of season is three separate things that are not connected",
        "Shop F, 17 October 2026: collection dates, a style's own season and the trading calendar do not know about each other. Markdowns follow days without a sale, not the end of the season.",
    ),
    (
        "CASE-REC-8",
        "A $144,920 order in which the owner chose nothing",
        "Shop E, 28 April 2026: 79 new styles in 199 colours, all of them taken, sized by rule, with no money down. No choice of styles, no buying budget, no rep, no samples, no cancelling part of it later.",
    ),
    (
        "CASE-REC-9",
        "A 26%-off sale on the whole shop in the two weeks before Christmas, by dice",
        "Shop H, December 2026: the offer rule does not look at the calendar, and the refill rule looks back 37 days, so it did not see December coming in time.",
    ),
    (
        "CASE-REC-10",
        "A new shop is saved by stock it was given on day one",
        "Shop D: opened with 30 weeks of shoes on the shelf, so a nine-week freeze on buying cost it almost no sales. Like shop J without that stock, the same fixed costs would have closed it in the spring.",
    ),
    (
        "CASE-SHOP-B",
        "Orders put off for lack of money 30,649 times",
        "Shop B: from June 2026 the owner put orders off every evening for lack of money. 38 in 100 asks left with nothing, and the owner took no pay in 16 months.",
    ),
    (
        "CASE-SHOP-C",
        "A 44% fall in footfall that came and went without a reason",
        "Shop C: visitors fell from 814 in May to 300 in June 2026 and came back on 9 April 2027. The owner took out $106,336, 62% of net sales, in a shop that nobody ever counts.",
    ),
    (
        "CASE-SHOP-D",
        "Opened with $30,423 against fixed costs of about $62,000 a month",
        "Shop D survived because its shelves were already full and takings rose every month.",
    ),
    (
        "CASE-SHOP-E",
        "42 of every 100 pairs came back, and 58 in 100 stocked sizes had a wrong record when counted",
        "Shop E: $1,625,237 refunded of $3,841,139 sold. One pair in ten left in the wrong box. The owner took home $782,911 in all.",
    ),
    (
        "CASE-SHOP-H",
        "Lost 37% of its footfall overnight for no reason",
        "Shop H, 6 July 2026: visitors went from 8,189 in June to 3,696 in October, while stock went from 1,851 units to 6,316. 646 orders were left as too small for a supplier's minimum.",
    ),
    (
        "CASE-SHOP-I",
        "A rescue with $421,026 in the bank, a new loan with $304,581, then $947,533 taken home",
        "Shop I: a loan instalment of $61,660 a month makes several months count as losing even with a large balance, so the rescue rules start. $1,044,002 went to the bank in 16 months.",
    ),
]

A3 = [
    (
        "CASE-ALL-1",
        "Yearly totals are believable in most of the ten stores. Days are not",
        "Sales, rent share, wage share and stock turn fall in ranges a retailer would accept. The daily record behind them (dozens of single-size orders an evening, thousands of tags changed at opening, crowds with no staff) would not be accepted for any.",
    ),
    (
        "CASE-ALL-2",
        "In every one of the ten, a heavily asked-for item was missing much of the time",
        "The most-missed style was not given as asked between 14% and 97% of the time, including in shops holding a year of stock. The simulated owner cannot hear a request.",
    ),
    (
        "CASE-ALL-3",
        "Four of the ten had no new style, or almost none, in 16 months",
        "store-0 and store-10 had none, store-19 four and store-4 eight. The others received new styles evenly every two or three months. None has a spring and a fall.",
    ),
    (
        "CASE-ALL-4",
        "The owners who took the most money out are not the ones whose shops earned it",
        "store-17's owner took $131,101 from a shop that failed. store-10's owner left $790,000 lying in the bank.",
    ),
    (
        "CASE-ALL-5",
        "Every busiest day outside December and Black Friday has no cause in the data",
        "The busiest day of a store is a random draw unless it falls in the Christmas run-up or on Black Friday.",
    ),
    (
        "CASE-store-0",
        "store-0: 47 styles for sixteen months with not one new arrival",
        "A small clothes shop with 31% of sales returned, 37 staff-hours for 56 open hours, and its best seller in size S missing on 267 of 480 days. The year is believable, the way it gets there is not.",
    ),
    (
        "CASE-store-1",
        "store-1: an owner who reviews the stock every single evening",
        "A tiny dear clothes shop selling three items a day. On its busiest day 29 items were asked for and 17 shoppers left with nothing, where a boutique owner would have shown each of them something else.",
    ),
    (
        "CASE-store-4",
        "store-4: $4.2 million a year, $68,000 a month in rent and 31,000 pairs is not an independent",
        "428 pairs of one size of one colour, while its best seller was missed 45% of the time on 40 weeks of stock. 1,962 people came in on 19 August for no reason the run records.",
    ),
    (
        "CASE-store-10",
        "store-10: excellent on every yearly number and unlike any real shop",
        "Cash goes from $170,000 to $960,000 because the owner's drawn pay is far below what the shop earns. $1.7 million of clothes sold with no new style in sixteen months.",
    ),
    (
        "CASE-store-17",
        "store-17: drawn broke, lent $31,201 on day ten, closed after fifteen months",
        "It began with $28,649 and 39 weeks of stock, ran six sales and closed in March 2027 while the owner took $131,101 out. A retailer would recognise the spiral, not the pay or the loan.",
    ),
    (
        "CASE-store-19",
        "store-19: the most-wanted shoe was not reordered for eleven months while 575 people asked for one size of it",
        "Size 9 of style-13 red was empty for 267 days in a row. The owner's records showed no sales because there was no stock. The same shop has no rent and no staff on $1.27 million of sales.",
    ),
    (
        "CASE-store-22",
        "store-22: a shop that was never a business",
        "166 visitors a day of whom 8 in 100 ask for anything, under five items sold a day, and an owner drawn to take $8,180 a month. It closed in under six months. On 1 May 1,862 people walked in for no reason.",
    ),
    (
        "CASE-store-27",
        "store-27: a plausible year made of impossible days",
        "54 pairs a day on 42 staff-hours a week in a shop open 63 hours. 690 visitors came on 17 December. 27% of pairs come back.",
    ),
    (
        "CASE-store-30",
        "store-30: 242 styles, 56 weeks of stock, 63% of everything sold at a discount",
        "78,000 price changes in sixteen months, more than 4,200 tags changed at opening on each of two mornings three days apart. The bank went from $197,310 to $1 by December, and the range still arrived by rule.",
    ),
    (
        "CASE-store-3000023",
        "store-3000023: $1.8 million of stock, three quarters of it dead, and the shop is fine",
        "Shoes at $220 with 35% coming back. Nothing is charged for holding 51 weeks of stock, so the shop ends with more cash than it began. The audit says this store best shows why deadstock advice cannot be judged here.",
    ),
]


def hand_entries() -> list[dict]:
    out = []
    for source, file, rows in (("A1", A1_FILE, A1), ("A3", A3_FILE, A3)):
        for id_, title, summary in rows:
            out.append(
                {
                    "id": f"{source}:{id_}",
                    "source": source,
                    "file": file,
                    "title": title,
                    "summary": summary,
                    "kind": "case-study",
                    "status_in_audit": "Read by hand from the case study",
                    "priority_in_audit": None,
                    "code_path": None,
                }
            )
    return out
