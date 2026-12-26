# Design system

The look comes from two reference images made by the founders:

- `docs/design/today-reference.jpg`: the Today page. This is the main reference.
- `docs/design/ask-jambo-reference.png`: the Ask Jambo page and the bear mascot. Ask Jambo is built in a later phase, but the shell, sidebar and bear are the same.

Look at both before building any screen. They are AI-generated mock-ups, so they contain mistakes. Copy the layout, spacing, hierarchy and feel. Do not copy the errors listed at the end of this file. Where an image and this document disagree, this document wins.

## The feel

Warm, calm and crafted, like a well-run shop. A cream page, near-white cards with soft edges, black primary buttons, brown as the brand accent, and small tinted chips for status. Plenty of white space. It should feel closer to a notebook on the counter than to an analytics dashboard.

## Color tokens

The palette was chosen by Shaurya: cream, brown, mustard, lilac and near-black. Green and red were added for good and bad status, because a store dashboard needs both. Define these as CSS variables in `src/app/globals.css` and expose them to Tailwind with `@theme`.

| Token | Hex | Use |
| --- | --- | --- |
| `--bg` | `#F2EDE5` | Page background, sidebar |
| `--surface` | `#FBF8F3` | Cards, top bar, inputs, the active sidebar item |
| `--surface-inset` | `#F5F0E8` | Panels inside cards (image wells, evidence boxes) |
| `--border` | `#E4DBCD` | Hairlines and card edges (decorative) |
| `--border-strong` | `#8C8378` | Input and outlined-button borders (3.5 to 1 on surface) |
| `--ink` | `#1C1A18` | Body text, headings, primary buttons |
| `--ink-muted` | `#5F5850` | Secondary text (6.0 to 1 on bg) |
| `--ink-subtle` | `#7A7168` | Captions and axis labels, on `--surface` only (4.5 to 1) |
| `--brand` | `#8E5634` | Brand brown: logo, key numbers, chart bars, progress, links |
| `--brand-tint` | `#EBDDD2` | Brown chip background |
| `--brand-ink` | `#6E3F22` | Text on brown tint |
| `--mustard` | `#E0A93C` | Fills only: highlights, warnings, Jambo-suggested shifts |
| `--mustard-tint` | `#F6E7C6` | Warning chip background |
| `--mustard-ink` | `#6B4A0E` | Text on mustard tint |
| `--lilac` | `#D3C0D8` | Fills only: shift blocks, the Inventory tag |
| `--lilac-tint` | `#EEE5F0` | Lilac chip background |
| `--lilac-ink` | `#4F3B57` | Text on lilac tint |
| `--success` | `#3F6B3A` | Good: up, in stock, on target |
| `--success-tint` | `#E1EDDC` | Good chip background |
| `--success-ink` | `#2F5A2B` | Text on success tint |
| `--danger` | `#A63A2B` | Bad: zero stock, loss, errors |
| `--danger-tint` | `#F6DEDA` | Bad chip background |
| `--danger-ink` | `#8A2A1E` | Text on danger tint |

Rules:

- Mustard and lilac are never text colors and never thin lines on cream. Their contrast on the background is under 2 to 1. Use them as fills with `--ink` text on top.
- Mustard and lilac are almost the same lightness, so never use them as two adjacent chart series. Pair brown with lilac, or brown with mustard.
- The primary button is black (`--ink` background, `--surface` text), as in the Today reference. Brown is the brand accent, not the button color.
- The Ask Jambo reference uses an orange-red for the word "Jambo" and the send button. That color is not in the palette. Use `--brand` there unless Shaurya adds a new token.
- Status is never shown by color alone. Pair it with an icon, a word or a sign (+8%, "Target 48%").
- Add a contrast test that checks every text and background pair used in the tokens file stays at or above 4.5 to 1.
- Light theme only for now. Do not build a dark theme.

## Typography

- **Font:** Inter (variable), loaded with `next/font`. Use Inter for everything.
- **Numbers:** `font-variant-numeric: tabular-nums` in KPI cards, tables and the schedule.
- **Scale:**

| Role | Size / line height | Weight | Notes |
| --- | --- | --- | --- |
| Page greeting (H1) | 32 / 38 | 650 | Letter spacing -0.02em |
| KPI number | 34 / 38 | 650 | Tabular |
| Card title | 18 / 24 | 600 | |
| Body | 15 / 22 | 400 | |
| Secondary | 14 / 20 | 400 | `--ink-muted` |
| Section label | 12 / 16 | 600 | Uppercase, letter spacing 0.08em, `--ink-muted` |
| Chip | 13 / 18 | 500 | |
| Caption | 12 / 16 | 400 | |

Use sentence case everywhere except the small uppercase section labels.

## Shape, space and depth

- **Radius:** cards 16px, inner panels 12px, buttons and inputs 10px, chips fully rounded.
- **Borders:** 1px `--border` on cards and panels.
- **Shadow:** almost none. Cards use `0 1px 2px rgb(28 26 24 / 0.04)`. Popovers and dialogs use `0 8px 24px rgb(28 26 24 / 0.10)`.
- **Spacing:** a 4px base. Card padding 20 to 24px. Gap between cards 16px. Page padding 32px on desktop and 16px on mobile.
- **Focus ring:** 2px `--ink` outline with a 2px offset, on every interactive element.
- **Motion:** 150ms ease-out for hover and press, 200ms for popovers. Respect `prefers-reduced-motion`.

## The app shell

```
+--------------------------------------------------------------------------------+
| [bear] jambo | Northside Shoes  Store 1            [Demo data]  Maya Okonkwo (MO)|
+----------------+---------------------------------------------------------------+
| ( Today )      |                                                               |
|   Ask Jambo    |   page content, max width 1280px, centered                     |
| INVENTORY      |                                                               |
|   Stock and sizes                                                              |
|   Missed demand  (9)                                                           |
|   Purchasing     (2)                                                           |
| MONEY          |                                                               |
|   Profit and loss                                                              |
|   Suppliers    |                                                               |
| TEAM           |                                                               |
|   Schedule     |                                                               |
|                |                                                               |
| [Calibration   |                                                               |
|  day 5 of 7]   |                                                               |
+----------------+---------------------------------------------------------------+
```

- **Top bar** (56px, `--surface`, bottom border): bear mark, "jambo" wordmark in weight 700, a divider, the store name and store label in `--ink-muted`. On the right: a "Demo data" chip when the store is a demo store, the user's name and an avatar circle with initials. This is a web app, so do not draw the macOS window dots from the images.
- **Sidebar** (248px, `--bg`, right border): nav items are 40px tall with a 20px line icon and a 15px label. The active item is a `--surface` pill with a border and the soft card shadow. Section labels (INVENTORY, MONEY, TEAM) use the section label style. The reference shows count badges at the right edge of some items (mustard tint when the count needs attention, neutral otherwise). They are notification counts: things the owner has not seen yet. Do not show them until Jambo has notifications. The (9) and (2) in the sketch above only show where they will sit.
- **Icons** (lucide): Today `Sun`, Ask Jambo the bear mark, Stock and sizes `Package`, Missed demand `Search`, Purchasing `Truck`, Profit and loss `TrendingUp`, Suppliers `Building2`, Schedule `CalendarDays`.
- **Calibration card:** pinned to the bottom of the sidebar. Title "Calibration, day 5 of 7", one line of muted text, and a brown progress bar. Hidden once calibration ends.
- **Coming-soon pages:** the nav item is visible and clickable. The page shows the bear, the page name, one sentence on what it will do and "Coming soon". No fake data.
- **Mobile (under 768px):** the sidebar becomes a slide-in drawer opened from a menu button in the top bar. Page content becomes a single column.

## Components

Start from shadcn/ui and restyle to the tokens. Build these Jambo components in `src/features/` and `src/components/`:

- **Button:** primary (black), secondary (outlined: `--surface` background, `--border-strong` border), ghost. Heights 40px and 32px. Approve is primary and wider than Edit and Skip.
- **Chip:** a rounded pill with an optional leading dot or icon. Variants: success, warning, danger, lilac, brown, neutral.
- **Category tag:** a small uppercase tag with a tinted background. Inventory is lilac, Pricing is mustard, Staffing is success green.
- **KPI card:** label, big number, one chip, and a small chart on the right (sparkline, progress bar or mini bars).
- **Recommendation card:** described in `docs/04-phase-1.md`.
- **Segmented control:** Today / Week / Month. The active segment is a `--surface` pill.
- **List panel:** a card with a section label and rows whose first words are bold ("**Saturday** forecast traffic is 38% above normal.").
- **Ask bar:** the bear mark, a single-line input and a black Ask button. Built in Phase 7 with Ask Jambo. Do not render it before it works.
- **Toast:** bottom center, with an Undo action where the change can be undone.
- **Empty state:** the bear, one sentence, one action.

## Charts

Use Recharts.

- One color per chart where possible: `--brand`. A second series uses `--lilac`. A highlighted bar or point uses `--mustard` or `--ink`.
- A positive sparkline may use `--success`, with a soft fill of the same color at 10% opacity.
- Small charts in KPI cards have no axes and no grid lines. Larger charts have thin `--border` grid lines and `--ink-subtle` labels.
- Time axes use 12-hour labels such as "8am", "12pm", "4pm".
- Every chart has an `aria-label` that states its point, for example "Saturday traffic peaks at 2pm, 38% above a normal Saturday".

## The bear

- **Logo mark:** a simple, friendly bear face in `--brand` with a lighter muzzle. A placeholder is at `public/brand/jambo-bear.svg`. Use it for the top bar, favicon, the Ask Jambo nav icon and empty states until the founders supply final art, then swap the file and keep the name.
- **Mascot:** the Ask Jambo reference shows a 3D cartoon bear waving, wearing a staff name badge. That image is the founders' art. When they export it with a transparent background, save it as `public/brand/jambo-mascot.png` and use it on the Ask Jambo page and on coming-soon pages. Until then, use the logo mark at a larger size.
- Use the bear where Jambo is speaking or suggesting: next to "3 recommendations from last night", in the Ask bar, and on suggested shifts. Do not scatter it elsewhere.

## Writing in the UI

- Lead with the action and the number: "Reorder Nike Air Max 90", then "12 pairs · $1,080 · arrives Jan 6".
- Reasons are one short sentence each. "7 requests in 10 days, 4 walked out."
- Buttons are verbs: Approve, Edit, Skip, Post to team.
- Dates read like speech: "Sat, Dec 26", "Tuesday", "in 3 weeks". Times are 12-hour: "12 to 4 PM".
- Money has no cents above $100 ($4,820) and uses "k" only in KPI cards ($18.4k).
- Never write "AI-powered". Say what Jambo did.

## Mistakes in the reference images that must not be copied

The Today image:

- Garbled or misspelled text: "PHya" (Priya), "Diago" (Diego), "untll" (until), "Stale Stock · 41 days Idie" (idle), "Pack Traffic" (Peak traffic), "Applicsx: 1 of ton-lhsorse" (meaningless, leave it out), "7 requests - High availability" (should say what happened to the 7 requests), "took the SC instead" (name the product).
- The avatar initials "MG". Maya Okonkwo's initials are MO.
- The pricing card shows a "-29%" chip beside "$120 → $90" under a title that says 25%. $120 to $90 is 25%. Use 25% everywhere.
- "Frees $2,900 cash" for 31 pairs at $90. 31 × $90 is $2,790.
- The staffing card says "+38% traffic surge" in the chart and "Forecast traffic +28%" in the sentence. Use 38%.
- Chart labels "8am, 9am, 12am, 12pm, 14pm, 6pm, 8pm". Use evenly spaced 12-hour labels across opening hours, such as 10am, 12pm, 2pm, 4pm, 6pm, 8pm.
- The size grid shows 9.5 twice. The sizes are 8.5, 9, 9.5 and 10.
- "Sat 12:00 – 4:00 PM (Ak)". Drop the "(Ak)".
- The margin chip says "Target 46% (-3%)" beside a 46% figure. Use "Target 48%".
- Spring stock arrives "in 5w" on one card and in "3 weeks" in Coming up. Use 5 weeks.
- "Uses 6% of Jan budget" and "Under 30 hrs total" refer to data Phase 1 does not have. Leave out the budget, and show the employee's real weekly hours.
- The macOS window dots, product photos of real shoes and a staff photo. This is a web app with no photos yet: no window dots, illustration tiles for products, initial circles for people.
- The Ask bar at the bottom. It arrives with Ask Jambo in Phase 7.

The Ask Jambo image:

- The orange-red accent on the word "Jambo" and the send button is not in the palette. Use `--brand`.
