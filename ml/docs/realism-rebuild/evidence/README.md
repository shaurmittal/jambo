# External evidence register: how it is built

This folder holds what was learned outside the repository about how independent footwear and apparel shops work. Each research lane writes two files here: `R<n>-<topic>.md` (readable) and `R<n>-<topic>.jsonl` (one JSON object per claim).

## What the evidence is for

We are rebuilding a simulator of independent, owner-operated shoe and clothing shops (one to three locations, United States first, Canada kept and checked separately). The simulator is used to test software, to rehearse forecasting methods and to judge whether a piece of advice to an owner (reorder, mark down, count stock, take a supplier's offer, pay a bill, schedule staff) would help or hurt. Three audits found that the simulator today rewards some advice that would hurt a real shop:

- Stock costs nothing to hold and has no space limit, so "buy more" always wins.
- Marking down never pays, so "never discount" wins.
- Staff are only a wage bill: cutting hours loses no sales.
- The owner never hears that a customer asked for something missing, and never runs out of time.
- Wrong stock records barely change sales.
- Price level does not change how many people buy.
- Seasons start on random dates, products have no type (boot, sandal, runner), weather only changes visits.
- Shoes come in 7 whole sizes with no half sizes or widths; a third of shops want every size equally.
- Suppliers never make an offer: no closeout, pre-book discount, early-payment discount, dating, return to vendor, price floor, dropped account.
- No sales tax, utilities, insurance; bills are paid on the exact due day.
- Records are wrong inside a perfectly tidy file: no "misc" key, duplicate codes, system migration, missing history.
- Returns are drawn from 0% to 40% of sales per shop (looks like an online figure).
- No repeat customers, no gain from good service.

Your lane's job is to find what the real numbers and behaviours are, so each of these can be rebuilt on evidence or left open honestly.

## Rules

1. **Never invent a source, a number or a quotation.** If you could not open a document (paywall, blocked, 404), say so and mark the claim `access: "abstract-only"`, `"secondary"` or `"not-accessed"`. A number you remember but could not find again goes in the notes as "recalled, not verified", never as evidence.
2. **Open the source.** Search results and snippets are leads. Fetch the page or paper and read the method before recording a claim. Trace a repeated statistic to the study it came from where you can.
3. **Do not put "Jambo", the founders' names or any project detail into a search query or a URL.** Do not post, comment, sign up, fill in forms or contact anyone.
4. **Search for the opposite.** For each mechanism look for a source that says it is small, absent or reversed, and record negative results ("searched X, found nothing usable").
5. **Do not carry a number across a boundary silently.** Online return rates are not shop return rates. Chain and department-store figures are not independents' figures. A US term is not a Canadian term. If a number is a proxy, class it as a proxy.
6. **Quote sparingly:** at most about 25 words from any one source, in quotation marks. Otherwise paraphrase.
7. Separate correlation from causation, and say which a source shows.

## Evidence classes

| Class | Meaning |
| --- | --- |
| `measured` | A direct measurement on the population we care about (independent footwear or apparel shops in the US or Canada) |
| `measured-adjacent` | A direct measurement on a neighbouring population (chains, department stores, other specialty retail, another country) |
| `mechanism` | A peer-reviewed or field-experiment result that establishes that an effect exists and its direction, with a size from another setting |
| `practice` | A published term, policy, document format or how-to that shows what is actually done (a vendor's terms sheet, a POS help page, an export sample) |
| `retailer-estimate` | A number a retailer, trade body or consultant states without a published method |
| `anecdote` | A forum post, review, podcast remark: shows that a behaviour can happen, never how often |

## One JSON object per claim (`.jsonl`)

```json
{"id": "R3-014", "topic": "supplier terms", "claim": "plain-English statement of the finding",
 "value": "the number or range, with unit, or null", "class": "practice",
 "url": "https://...", "source": "author / organisation, title", "published": "2023 or 2023-05-01 or unknown",
 "accessed": "2026-12-31", "access": "full-text | abstract-only | secondary | not-accessed",
 "geography": "US | Canada | other (name it)", "channel": "independent shop | chain | department store | online | mixed",
 "sample": "who and how many, or null", "method": "survey | field experiment | transaction data | policy document | ...",
 "denominator": "what the percentage is a share of, or null", "passage": "short quotation or table reference",
 "limitations": "why this may not transfer", "affects": "which simulator design decision this bears on",
 "suggested_range": "what range the simulator could draw from, or null", "confidence": "high | medium | low",
 "second_source": "id of an independent claim that agrees or disagrees, or null"}
```

## The readable file (`.md`)

1. **Summary:** the ten to twenty findings that most change a design decision, each with its claim id.
2. **Findings by question**, each with source, class, and what it changes in the simulator.
3. **What contradicts what** (sources that disagree, and audit statements the evidence does not support).
4. **What was not found** (the questions that stay open, and the smallest real observation that would settle each).
5. **Search log:** the search terms used, the date, and what each turned up, including dead ends.

Write plainly. Explain a term the first time it appears. Use sentence case for headings and "Mon D, YYYY" dates.
