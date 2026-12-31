# Brief for the world session (Chrome): WP-06, product kinds, seasons and weather

Read `ml/docs/realism-rebuild/01-plan.md` first: it has the rules every package keeps. This brief is yours to plan and build. Post your plan on issue #1 before the first code, as usual. Your allowance is the smallest of the three sessions, so the pieces are in order of value: finish and push each before starting the next.

- **Your branch:** `shaurya/rr-kinds`, cut from `origin/shaurya/realism-rebuild`. (`shaurya/world` stays as it is.)
- **Do not edit:** `simulate/realism/`, `simulate/audit/`, anything under `ml/docs/realism-rebuild/` except your own files named below, or another package's new modules.
- **Your papers:** `ml/docs/realism-rebuild/packages/wp06-kinds-seasons-weather.md` (what you built, the assumptions table, the paired runs) and the usual `ml/docs/world/` paper per new module.

## What is wrong today

The audits are in `ml/docs/reality-audit/`. Read Agent 3's `09` and scenario 11 of `14`, and Agent 2's finding F-2 and rows R-103, R-105, R-140 in `agent-2/02-gap-analysis.md`.

1. **Nothing is a boot, a sandal or a runner.** A product has a supplier, a style, a colour and a size, and no kind.
2. **A seasonal style's season starts on a date of its own**, different for every shop and unrelated to the calendar. "Spring is spring" does not hold.
3. **Weather changes how many people come and nothing else**, and each three-day block is a fresh draw with no memory. A cold October cannot sell boots early; a warm one cannot leave them on the shelf.
4. So a forecasting method gets no credit for knowing the calendar and no penalty for ignoring it, and the hardest real problem in seasonal buying (an order placed in spring for an autumn nobody can forecast) does not exist.

## What to build

Each as its own setting in `WorldOptions`, off by default. The names are yours.

1. **Kinds of product.** Every style gets a kind. Keep the list short and useful: for shoes something like cold-weather (boots), warm-weather (sandals), all-year (casual and dress), athletic, and children's; for clothes a matching short list. A shop's mix of kinds follows what sort of shop it is, so shops differ in how seasonal they are for a reason. The kind is something the shop knows, so it belongs in the observed catalog (as a department or category column, the way a till has one).
2. **Trade seasons on the calendar.** Two seasons a year, spring/summer and fall/winter, shared by every shop, with a region's climate moving the dates a little. A seasonal style belongs to a season by its kind: its goods arrive before the season, it is wanted during it, and it is old once the season ends. The existing season-order machinery (`season_orders`, `core_styles`) should buy for these seasons instead of each style's private one. Back-to-school is tied to the region's school start, which is not one date everywhere.
3. **Weather in spells that moves what sells.** Weather that lasts (a cold snap, a wet fortnight, a warm autumn: persistence, not a fresh draw every three days), shared by shops in a region as now. It still moves how many come. It now also moves which kinds are wanted: cold brings boots forward, a warm autumn delays and shrinks them. Some of what a bad spell loses is only delayed and some is gone for the season; the split is an assumption to state and vary.
4. **The year differs from the last one.** The same shop's boot season is early and strong in one year and late and weak in another, so last year's sales are an honest but imperfect guide. A run of 480 days barely shows two autumns: say what run length the package needs to show its effect, and measure at that length.

## What must be true when you are done

On the four development seeds (42, 7, 11, 23):

| Test | Today | After |
| --- | --- | --- |
| Start date of the fall season across shops in one region | Random per style and shop | Close together, and near the calendar |
| Share of cold-weather units sold by month | No pattern by kind (there is no kind) | A season, visible in the observed sales by the catalog's kind column |
| The same shops and seeds with a cold October against a warm October | Only visits move | The mix moves: more boot units in the cold run, more left over in the warm one, and the season's leftover stock differs |
| A forecast that knows the calendar against one that does not (two of the baselines in `ml/`'s backtest will do) | No difference worth the name | The calendar-aware one is better on seasonal kinds. Report by how much; do not tune toward a target |
| Autocorrelation of the daily weather factor | Near zero beyond three days | Spells of days to weeks |
| Each new setting off | | Both reference fingerprints unchanged |

And the opposite cases: an all-year kind must not acquire a season; a shop in a mild region must be less weather-driven than one with hard winters; a seasonal order placed early must be able to be wrong in both directions.

## Numbers

A research agent is gathering outside evidence on product seasonality by month, weather effects by category, and how persistent weather is. It lands in `ml/docs/realism-rebuild/evidence/R6-…` on the integration branch within hours. Until then draw from wide ranges and mark each number "our assumption". When the evidence arrives, reconcile each number with it and say which class it has (plan, rule 4). No reserved dataset sets any of these.

## After this, if allowance remains: WP-07, sizes

Half sizes, widths in the shops that carry them, separate men's, women's and children's runs, and no shop in which every size is equally wanted (a third of shops draw a flat curve today). Agent 2's finding F-1 has the case. Ask on issue #1 before starting it.

## What to hand back

The guide's handoff on issue #1: branch, commit, pushed or local, files, tests, interface changes, next dependency. Plus the package paper with the assumptions table and the paired-run tables, and a plain list of what you did not get to.
