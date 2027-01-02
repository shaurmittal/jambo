# Shoppers who move on from a shoe that left the shop

`moves_on`, in `world/moves_on.py`. Off by default, and not in the rebuilt world yet. Built by the checks lane on 2 January 2027.

**What was wrong.** Our shoppers drew what they want from every shoe the shop ever had. So a visitor in year four could still be drawn to one that left in year one, and some of them left without a word. Of 15 older shops followed for four years, 8 kept as many styles as they had, and there too those whose shoe was there in no size went from 1.5 to 2.9 of 100 visits. That is a fault of the world and no fault of the owner. Ishnoor calls it a stale demand pool ([22-two-causes.md](../realism-rebuild/22-two-causes.md)).

**What it does**
- After 30 to 120 days, drawn for each shop, half of those who wanted a shoe that is gone do not think of it any more. Never fewer, whoever else forgets.
- They want what they would have taken instead, if it is there, and else any shoe of their size that is there, by how wanted it is.
- **A small range is still worth less.** Only as many find another one as the shop's own `range_pull` gives a range of that size. So an owner who lets the range run down still loses people, and that is the second cause, which this does not hide.
- A shoe that is back is wanted as before. A size that is missing of a shoe that is there has nothing to do with it.

| Number | Value | Where from |
| --- | --- | --- |
| That most move on, and within a few months | | Ishnoor, 2 January 2027 |
| 30 to 120 days | half-life | **Our estimate** of "a few months" |
| How many find another one | by `range_pull`, 0 to 0.6 | A number the world had already, and that was our assumption |

**What changes for a model.** The answer key goes by what people want. With this on, the wish for a shoe that left dies down, also in the answer key.

**What it does not do.** It does not look for the model that came instead: a shopper takes their own next best, which may be something else. It changes nothing about why a shoe left.
