# The worked example of missed demand, 1 January 2027

**The question of the brief:** somebody wants a size that is not there, on a quiet shift or on a full one. Who learns of it, and what is it worth to know?
24 shops nobody had looked at (seeds 808, 909 and 1010), a year, `REBUILT` at `44e1fd10`, each shop run four times, computed once. The tool is
`scripts/realism_rebuild/missed_demand.py`. The seeds were picked before the first run.

## Who learns of it

The quietest and the fullest quarter of each shop's days. For this table every shop keeps a notebook. In the world itself one in four does.

| Days | Visitors | Wanted a size that was gone | Lines in the notebook | Left because nobody was free |
| --- | ---: | ---: | ---: | ---: |
| quiet | 116,148 | 9,387 | 1,473 (16%) | 753 |
| full | 643,211 | 44,936 | 6,266 (14%) | 24,615 |

- **A notebook has about one in seven.** A few lines in it name the wrong size.
- **On a full day many leave whom no record shows:** 24,615 people because nobody was free, four times what the notebook holds, beside 44,936 whose size was gone. On quiet days it is 1 to 12.
  A tool that only logs requests cannot see them.
- **One size of one shoe:** 37 people wanted a women's 6.5 in vain. Six were written down, and the till shows 17 sales. Another was wanted 32 times in vain, written 4 times and sold 3 times.
  (Widths are not in this world, so the 9.5 wide of the brief is a size like any other.)

## What it is worth

An adviser puts up to five suggestions a day before the owner, who follows some of them. It is a plain rule and not Jambo. "Everybody" is told of every request: **a diagnosis, never a method.**
Points of the shop's own sales against the owner alone, leftover stock valued at what sells in 26 weeks. In brackets: where the middle lands when the shops are drawn again, 90 of 100.

| Adviser knows | All 24 | Better | 9 well staffed | 15 hurried |
| --- | ---: | ---: | ---: | ---: |
| sales | +0.1 (-0.1 to +0.2) | 14 of 24 | +0.1 | +0.1 |
| sales and the notebook | +0.1 (-0.1 to +0.3) | 13 of 24 | +0.2 | +0.1 |
| everybody | +0.3 (+0.1 to +0.7) | 18 of 24 | +0.1 (-0.4 to +0.2) | +0.9 (+0.3 to +1.4) |

| Adviser knows | Units | First wishes missed, points | Order lines | Dead stock |
| --- | ---: | ---: | ---: | ---: |
| sales | +1.1% | -0.6 | +1.2% | +1.2% |
| sales and the notebook | +1.6% | -0.7 | +2.2% | +1.0% |
| everybody | +2.0% | -1.0 | +1.6% | +1.2% |

Two of the 24 closed in every arm. The result counts returns, freight, handling and what is left over. Nothing is charged for writing the notes or for reading the list.

## What it says, and what it does not

- **A realistic notebook adds nothing that can be told from zero to what the sales say already.** That is an unfavourable result for a tool whose promise is to capture missed demand, and it stands as it is.
- **Even knowing everybody is worth little:** 0.3 points in the middle, and about one in hurried shops. Likely reasons are that the owner follows a
  part, a brand wants a minimum and the season ends. They were not taken apart.
- **It is no verdict on Jambo.** The adviser is one plain rule with five lines a day. It does not know a hurried shop from a quiet one, and it only orders more of what the shop has: in this world nobody asks for
  what is not carried (NF-05), and that may be the most valuable thing a request log holds. So this example cannot show that part.
- **What would turn it round:** owners who follow more, a log that has half of the requests and not a seventh, or requests for shoes the shop does not carry. None was run.
- **The smallest thing to look at in a real shop:** two weeks in which one person at the door writes down everybody who leaves without what they wanted and why, next to the shop's own notes and till.
