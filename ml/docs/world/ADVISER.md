# An adviser, and the owner who listens to it

Settings: `adviser` (`--adviser sales`) and `always_follows`. Off unless asked for. The code is `world/adviser.py`, and `_take_advice` in `assembly_back_office.py` joins it to the owner's evening.

On an evening on which the owner has time for the stock, an adviser puts at most five suggestions before them: refill this size by so many, or do not buy what you were going to. The owner approves, changes, puts off or skips each one. It is a plain rule and no model, and it is not what Jambo will be. It is there to ask what better information is worth in the same shop with the same owner.

**No number here was measured in a shop.** Each is our assumption, unless it says otherwise.

## Who knows what

| | What it goes by |
| --- | --- |
| The owner | The records, and what they heard (`owner_hears`), taken for a part of a sale |
| `sales` | The records: what sold, what is there, what is on order. Nothing that anybody said |
| `notes` | The same, and the shop's request notes. Every such shop then keeps a notebook |
| `all-requests` | The same, and everybody who did not get their first choice. No shop could know that. It is a diagnosis and never a method |

**The adviser reads the till, and not the owner's head.** An owner who heard that somebody wanted a size reckons with a bit more than it sold. That bit is taken off again before any adviser reads the line. Until Dec 31, 2026 it was taken off only when there were notes to read, so the `sales` adviser was given sales that were partly hearsay (an audit found it). What it still sees of the owner is their own order of the evening, because it speaks to that.
