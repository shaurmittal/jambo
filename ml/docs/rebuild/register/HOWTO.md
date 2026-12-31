# How the audit register is filled

One JSON object per line, one line per audit entry. Keys, all required:

- `source`: the audit's own ID, prefixed: `A1:RUN-001`, `A2:R-160`, `A2:N-3`, `A3:D-12`, `A3:case-store-19`, `A3:sc-06`.
- `page`: page number in that audit's PDF.
- `claim`: what the entry says, in one plain sentence.
- `issue`: one canonical ID from `../ISSUES.md` (`C01`..`C38`), or `OK` (existing behaviour, real enough, no change asked), or `NEW` (material problem that fits none).
- `also`: list of other canonical IDs it touches (may be empty).
- `code`: file and function read today that shows the behaviour, e.g. `world/traffic.py:shock_factor`. Empty only when the finding is that nothing exists; then `searched` says which words were searched.
- `searched`: string, may be empty.
- `config`: `active` | `some shops` | `off` | `partial` | `absent` | `usage` (about use, not code).
- `agrees`: `yes` | `partly` | `no` | `not checked`: does the code today say what the audit says? With `why` when not `yes`.
- `why`: string, may be empty.
- `error_direction`: which way a wrong assumption would bend Jambo's results, in a few words ("flatters any system given requests").
- `severity`: `high` | `medium` | `low` for Jambo's decisions.
- `decisions`: list from: demand, replenishment, seasonal, deadstock, markdown, offers, reconciliation, cash, staffing, evaluation.
- `basis`: `founder` | `owner` | `research` | `engineering` | `structural` | `unknown`.
- `proposal`: `verified existing` | `implement` | `experimental` | `defer: evidence` | `superseded` | `out of scope`, with a short reason after a semicolon.

Do not turn an assumption into a bug because it is an assumption. Say `OK` where the thing is adequate for the decisions.
