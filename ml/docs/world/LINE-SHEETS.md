# A brand shows more shoes than the shop takes (`line_sheets`)

2 January 2027. Off by default. The rule is `world/line_sheets.py`, and `catalog()` uses it when it is given one. **No run does yet:** the setting `line_sheets` and the table `passed_over` are in `trial/four-rules-runtime.diff`, for the Mac to apply.

**What a shop owner would say:** "The rep showed me six boots. I took two, and I still think about the third."

**Why.** Every shoe a made-up shop hears of is one that it buys. So "which shoes should I take for spring" cannot be asked (RB-084, and 4.7 of the checker's list). Nothing was ever left.

## How it works

1. For each place in the range there are two to four shoes to choose from. Each is a shoe of its own, with its own brand, price, colours and kind.
2. The owner takes the one they believe in most. How good their eye is was there already (0 to 0.9), and it does not change.
3. What they pass over never comes to the shop, and nobody asks for it. It is written down. How wanted it would have been is fixed, so **a second run can take it instead** (`instead`), and everything else stays.
4. **The opening range was picked in the same way.** Otherwise every new shoe would be better than every old one, only because somebody chose it, and shops would grow for no reason.

## The one number

| What | Range | Why |
| --- | --- | --- |
| Shoes to choose from for a place, one value for a shop | 2 to 4 | **Our assumption.** A rep shows many more, but most are not what the shop sells or not in its price. This is how many the owner really wavers between |

**What would settle it:** one real order form, with what was shown and what was taken. A founder can ask a pilot shop for last season's.

## What to know before using it

- **Shops with a good eye get better shoes and shops with a bad one do not.** An eye of 0 finds the same as a throw of the dice. That is the difference an adviser could make.
- **The pick is made before the run.** The owner does not go by what sold here last month. So an adviser who reads the shop's own sales has something that this owner does not use. Any gain from that is the most it can be, and must be said so.
- **So today it measures how blind this owner is.** The fair one to beat is an owner who looks at which brands sold here (the independent checker, 1 January). That owner is not built.
- **One shoe for one place.** Nobody takes ten of a brand for a better price, and nobody takes fewer shoes because money is short. How many is still `collections.py`, and how deep is still the first buy.
- **They look at one colour,** the one that is shown first. Going by all colours made ranges narrower, because one colour alone is further from the middle than three together.
- **With `brand_taste`** ([THREE-SMALL-RULES.md](THREE-SMALL-RULES.md)) a brand gets its shoes after the pick. The owner's eye sees part of what a brand is worth, for it sees part of what each shoe is worth.

## Checked

16 tests of its own, and 13 mistakes planted, of which 12 are caught and one changes nothing. Without the rule each range is the one it was, and with one shoe to choose from too.
