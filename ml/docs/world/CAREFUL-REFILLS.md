# Owners who refill carefully

Without this setting an owner takes one or two sales for a pace that goes on, and buys two or three back. Ishnoor's rule
of 28 December 2026 is different: "initially the shopkeeper should be sceptical and reorder back in lesser quantities. if
it is a fast mover and rhat too for a sustained period, only then does the owner increase reorder number."

**It is off by default.** The code is `world/careful_refills.py`. This page is about the first half of the rule. That core
shoes are refilled otherwise than seasonal ones is the second half, and nothing here knows of it.

## How it works

1. **Careful is how it begins.** Of each size the owner puts back what was sold and not put back yet, and no more. A pair that
   a shopper brought back and that went on the shelf again counts as put back. When
   there is none left and none on its way, it is one, also when the last one was stolen.
2. **A shoe that sells fast for a while is refilled by the rule of before,** for the weeks to come and with a margin. The
   days of proof have two halves, and it has to sell fast in both. One good week is not enough.
3. **When it slows down the owner is careful again,** on the first evening on which one half is too slow.
4. **A shoe that sold fast and then sold out has not slowed down.** When half of its sizes or more were gone in the second half,
   by the store's own records, the first half is enough. It stays fast until more than half of them are back. A size that was
   not there in the first half does not count. The half is our assumption.

What is fast is asked of a style in one colour, over all of its sizes. How many to put back is asked of each size. The limit
only makes an order smaller, never bigger. The supplier's packs and the owner's own hand come after it, so a pack of six
still brings six. A first buy does not go by the limit.

## What an owner draws

| What | Range | Drawn | Whose number |
| --- | --- | --- | --- |
| Never careful | One owner in ten | | Our assumption. "Exceptions are always there" |
| Days of proof | 7 to 42 | 14 is likeliest, the middle owner takes about 16 | **The 2 weeks are Ishnoor's.** The range is our assumption |
| Fast is, in units of a shoe a week | 0.5 to 4 | Half as many as likely as twice as many | Our assumption |
| Or, in a quiet store, times what the average shoe sells there | 1 to 2.5 | Evenly | Our assumption |

The lower of the last two counts, and never less than one unit in each half.

**Why two ways to be fast.** We tried each alone on the same 32 stores before we chose, and looked only at our own stores. With
"more than the average shoe" a busy store kept small orders for shoes that sold every week. With "so many a week" a quiet
store never had a fast shoe. Both together did least harm: 5 of 32 stores missed over 30%, and not 7 or 8.

## One trial

128 stores (32 of each of the seeds 42, 7, 11 and 23) for a year from 5 January 2026, with every setting on that is wired
but `pays_by_record`. A size of a shoe that a shopper wanted first and did not get counts as missed, and so do those who
stayed at home. Computed once, by the session that built this.

| 128 stores | Neither | `one_back` | `careful_refills` |
| --- | ---: | ---: | ---: |
| First choices missed, middle store | 18.0% | 19.6% | 19.9% |
| Stores that miss over 30% | 13 | 21 | 26 |
| Broken by row 6 of the variety gate | 1 | 3 | 1 |
| Closed for good | 2 | 2 | 2 |
| Units sold | 1,519,000 | 1,508,000 | 1,498,000 |
| Stock on day 365 against day 85, middle store | 1.12 times | 1.07 times | 1.07 times |
| The same for all stores together | 0.93 | 0.91 | 0.90 |

113 of the 128 owners are careful and 15 never are. More shoppers were missed in 102 stores, fewer in 10, and as
many in 16. (All of this is from before rule 4 and before returned pairs counted as put back.) Of the 113, the 75 smaller ones by units sold went from 8 to 19 stores over 30%, and the 38 biggest from 4 to 6.

**It costs a little more than `one_back` in missed shoppers, and holds the stock as level.** Rule 2 was meant to win back
what the careful refills lose. In small stores it does so for few shoes. We looked at 15 of the careful stores, spread by size, on
every evening of the year. In the middle one of the 10 smaller stores 1 shoe in 10 is fast on an average evening, and those make
half of the sales. In the middle one of the 5 bigger stores it is half of the shoes and 94% of the sales.

**Row 6 breaks one store with and without it,** store 11 of seed 42. It misses 53% without and 59% with it.

## What it does not do

- **Nobody remembers the time before the run.** A store that has been open for years begins careful about every shoe, for
  the days of its proof. In the first weeks of a run it buys less than such a store would.
- **No core and no seasonal shoes.** Both are refilled all year by the same rule.
- **The owner does not think ahead of a season for a slow shoe.** The view of the season counts for fast ones only, because the
  limit goes by what was sold.
- **Careful is a yes or a no.** A real owner may go from one to two and then to four.

## How it differs from `one_back`

`one_back` changes only what a single sale does: the owner waits until the shelf is empty and buys one. Here the owner
refills at once, and is careful about every shoe that has not proved itself. With both on, both limits hold. The first
dataset has `one_back` off (`docs/DECISIONS.md`).
