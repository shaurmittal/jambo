# Phase 1: the web app, Today and Schedule

## Goal

A signed-in store owner opens Jambo and sees a **Today** page that looks and behaves like the reference image, and a **Schedule** page where they can really build, edit and post a week of staff shifts. Both run on a real database with a seeded demo store. Approving a staffing recommendation on Today puts a real shift on the Schedule.

This phase proves the product's core loop (see, decide, approve, done) and gives the founders a demo to put in front of store owners.

## What "done" means

1. A new teammate can clone the repo, follow the README and have the app running locally with demo data in under 15 minutes.
2. Today and Schedule meet every acceptance criterion below.
3. `pnpm lint`, `pnpm typecheck`, `pnpm test` and `pnpm test:e2e` pass locally and in CI.
4. The app is deployed, and the founders can sign in on a laptop and a phone.
5. No screen shows invented numbers that are not labelled as demo data, and no button pretends to do something it cannot do.

## Not in this phase

Do not build these yet. Each has a later phase in `docs/05-roadmap.md`.

- Connecting a POS, importing sales, or any real store data.
- Machine learning. Forecast numbers come from the seed.
- Language models and the Ask Jambo chat.
- Staff logins, the shop floor app, texting or emailing the schedule.
- Time clocks, payroll, tips, or checking labor law.
- The other sidebar pages (they are "coming soon" pages). Changed on Jan 2, 2027: Shaurya asked for first versions of all of them on demo data, see `docs/phases/first-pages.md`.
- Billing, multi-store switching UI, settings pages beyond the team sheet.
- Dark theme.

## The demo store

All Phase 1 screens read from the database. The seed script builds this store. Numbers are chosen to match the reference image where the image is sensible.

**Store:** Northside Shoes, label "Store 1", Columbus, Ohio. Time zone `America/New_York`, currency USD, week starts Monday. Open Monday to Saturday 10 AM to 8 PM and Sunday 11 AM to 6 PM. Labor target 14% of sales, gross margin target 48%, at least 1 person on the floor, 4 sales per staff member per hour, overtime threshold 40 hours a week, minimum rest between shifts 10 hours. Calibration started 4 days before the seed date, so the sidebar reads "day 5 of 7". `is_demo` is true.

**Owner:** Maya Okonkwo (initials MO), role owner. She is a user, not a scheduled employee.

**Employees:**

| Name | Role | Rate | Max hours | Notes |
| --- | --- | --- | --- | --- |
| Priya Shah | Assistant manager | $21 | 40 | Available every day |
| Diego Ramirez | Sales associate | $17 | 36 | Not Sundays |
| Marcus Bell | Stock and sales | $17 | 32 | Afternoons and evenings |
| Sam Carter | Sales associate, part-time | $18 | 24 | Available Saturdays 10 AM to 6 PM and weekday evenings from 4 PM. Not scheduled this Saturday. 16 hours this week (Monday to Thursday, 4 to 8 PM). |
| Lena Novak | Sales associate, part-time | $16 | 20 | Not Saturdays |
| Aisha Khan | Sales associate, part-time | $16 | 20 | Evenings and weekends |

These people are fictional.

**Dates are relative to the day the seed runs** ("seed day"), in the store's time zone, so the demo always looks current. Re-run `pnpm db:seed` to refresh it. "This Saturday" is the first Saturday on or after the seed day, and "this week" is the week that holds it. So when the seed runs on a Sunday, "this week" is the week starting the next day, and the Saturday shortage is never in the past. `demoWeeks()` in `src/lib/demo/schedule.ts` gives the dates.

**Schedule data:** last week and this week are fully scheduled and posted (24 shifts each, the same pattern, set out in `src/lib/demo/schedule.ts`). Next week is empty. Pay rates are in `employee_pay`, which staff cannot read. This Saturday is scheduled as: Priya 10 AM to 6 PM, Diego 10 AM to 6 PM, Marcus 12 to 8 PM, Aisha 4 to 8 PM. That gives 2 people from 10 to 12, 3 from 12 to 4, 4 from 4 to 6 and 2 from 6 to 8.

**Forecast data** (`demand_forecast_hourly`, source `seed`): eight weeks back and two weeks ahead, for every open hour. Weekdays total about 50 sales a day with a lunchtime and after-work bump. This Saturday is the important one:

| Hour starting | 10 | 11 | 12 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Normal Saturday (baseline) | 4 | 6 | 9 | 10 | 10 | 10 | 8 | 6 | 5 | 3 |
| This Saturday (expected) | 6 | 8 | 13 | 14 | 14 | 13 | 11 | 9 | 6 | 4 |
| Staff needed (expected ÷ 4, rounded up) | 2 | 2 | 4 | 4 | 4 | 4 | 3 | 3 | 2 | 1 |
| Staff scheduled | 2 | 2 | 3 | 3 | 3 | 3 | 4 | 4 | 2 | 2 |

Expected is 98 sales against a baseline of 71, which is 38% above normal. The store is one person short from 12 to 4 PM. Expected sales in dollars are expected transactions times a $95 average sale.

**Daily metrics** (`daily_store_metrics`): 60 days of history. Yesterday: sales $4,820, cost of goods $2,602.80 (so margin is 46.0%), missed demand $1,240 from 9 requests. The same weekday one week earlier: sales $4,463 (so yesterday is up 8%). Other days vary sensibly around those levels, with weekends higher.

**Cash outlook:** $18,400 after bills due in the next 14 days.

**Weather for seed day:** mostly sunny, 42°F now, high 52°F, low 36°F.

**Recommendations** (three, pending, for seed day):

1. **Reorder Nike Air Max 90** (kind `reorder`, category inventory, generated by `seed`).
   - 12 pairs, $1,080 at $90 a pair, arrives 14 days after seed day.
   - Sizes: 8.5 × 2, 9 × 4, 9.5 × 4, 10 × 2. All four sizes have 0 in stock.
   - Evidence: 7 requests in the last 10 days (size 8.5: 1, size 9: 3, size 9.5: 2, size 10: 1). 4 customers left without buying and 3 bought something else.
   - For: "7 customers asked for sizes you're out of in the last 10 days, and 4 left without buying." "It was selling about 5 pairs a week before it sold out 6 days ago."
   - Against: "Ties up $1,080 for about three weeks." "Jambo is still calibrating, so the size split is based on only 5 weeks of sales."
2. **Mark down Fall Boots 25%** (kind `markdown`, category pricing, generated by `seed`).
   - $120 to $90, 31 pairs, 41 days without a sale. Up to $2,790 back if all 31 sell at $90.
   - For: "31 pairs have not sold in 41 days." "Spring stock arrives in about 5 weeks and needs the shelf space and the cash."
   - Against: "You give up $30 a pair, $930 in total, on pairs that might have sold at full price." "Jambo has no markdown history for this store yet, so 25% is a starting point. 15% may be enough."
3. **Add Sam on Saturday, 12 to 4 PM** (kind `add_shift`, category staffing, generated by `rules`).
   - 4 hours, $72.
   - Evidence: the hourly table above.
   - For: "Saturday's forecast is 38% above a normal Saturday." "From 12 to 4 PM you have 3 people for about 14 sales an hour. Jambo's rule of thumb is 4 sales per person per hour."
   - Against: "Adds $72 in labor. If traffic turns out normal, you'll have one more person than you need for 4 hours." "The forecast is from seeded demo data."
   - This one must be produced by the real staffing rule (below), not typed into the seed. A test asserts that running the rule on the seeded week yields exactly this suggestion.

All three have confidence `early`, because the store is in calibration.

**Activity** ("On the floor now", seeded events with times relative to now, following the reference image): "**Priya** logged a request for a size 9 Air Max. The customer took the Samba instead." (20 minutes ago). "**Diego** received 12 pairs of Hoka Clifton 9 by voice." (1 hour ago). "**4 customers** were texted that their size is back in." (this morning). These describe features from later phases. They are demo events, shown under the demo-data label, so owners can see where the product is going.

**Agenda** ("Coming up", seeded): "**5 weeks** until spring stock arrives and needs the shelf."

Product and brand names in the demo data follow the founders' mock-up. They are sample data for development.

## Business rules

These are pure functions in `src/lib/domain/` with unit tests. Write the tests first.

### Time

- A **business day** is a calendar day in the store's time zone. A shift belongs to the day it starts on.
- A **week** starts on the store's `week_starts_on` day.
- All conversion between store-local dates and times and UTC instants goes through `src/lib/time/`. Test the two US daylight-saving weeks in 2027 (March 14 and November 7): a 10 AM to 6 PM shift is 8 hours on both days, and the grid shows the right local times.
- Shift times snap to 15 minutes.

### Shifts and labor

- **Paid minutes** = (end minus start) minus `break_minutes`.
- **Shift cost** = paid hours × the employee's hourly rate, rounded to the nearest cent. Open shifts cost the store's average hourly rate across active employees.
- **Weekly hours** per employee = the sum of paid hours for shifts starting in that week.
- **Labor percentage** for a day or week = labor cost ÷ forecast sales for the same period. If there is no forecast, show hours and cost and write "No forecast yet" in place of the percentage.
- Overtime pay rules are not modelled. Cost uses the plain hourly rate, and the overtime warning tells the owner when someone passes the threshold.

### Coverage

- **Staff needed** in an hour = the larger of `min_staff_on_floor` and (expected transactions ÷ `transactions_per_staff_hour`, rounded up). Zero outside opening hours.
- **Staff scheduled** in an hour = the number of shifts (with an employee assigned) that cover the whole hour. Breaks are ignored for coverage in this phase.
- A **gap** is a run of at least 2 consecutive hours where scheduled is below needed. A one-hour shortfall shows in the coverage chip but does not produce a suggestion.

### Shift checks

Blocking errors (the shift cannot be saved):

| Code | Rule |
| --- | --- |
| `invalid_range` | End is not after start, or the shift is longer than 16 hours |
| `overlap` | The employee already has a shift that overlaps |
| `time_off` | The employee has time off that day |
| `inactive` | The employee is not active |

Warnings (the shift saves, and the warning shows on the shift and in the week's warning count):

| Code | Rule |
| --- | --- |
| `outside_availability` | Any part of the shift is outside the employee's availability for that weekday |
| `over_max_hours` | The employee's weekly hours pass their own maximum |
| `overtime` | The employee's weekly hours pass the store's overtime threshold |
| `short_rest` | Less than the store's minimum rest between this shift and the employee's previous or next one |
| `outside_store_hours` | The shift starts more than 1 hour before opening or ends more than 1 hour after closing |

The database's exclusion constraint also blocks overlaps, as a backstop. Jambo does not check labor law in this phase. Some US cities and states have scheduling laws (for example, advance-notice rules), so the founders should check the rules for each pilot store's location before relying on Jambo's schedule there.

### Staffing suggestions (rules, version 0)

`suggestShifts(week)` turns coverage gaps into `add_shift` recommendations.

1. Find the gaps for each day of the week.
2. For each gap, propose one shift that covers it (minimum 3 hours, maximum 8, snapped to the hour).
3. Pick the employee: active, available for the whole shift, no time off, not already working that day, with no blocking error and no `over_max_hours`, `overtime` or `short_rest` warning after adding it. Among those, choose the one with the fewest hours that week. Ties go to the lower hourly rate, then to the name in alphabetical order.
4. If nobody qualifies, propose an open shift.
5. Keep at most 3 suggestions per week, the largest gaps (in missing staff-hours) first.
6. Each suggestion carries a `dedupe_key` (store, kind, date, start, end). Running the rule again does not create duplicates, and a pending suggestion whose gap has since been filled is marked `expired`.

The rule runs when the owner presses **Check coverage** on the Schedule page, and in the seed script. From Phase 5 the night manager runs it every night.

### KPIs

- **Period:** the control on Today has three settings. "Today" shows yesterday against the same weekday a week earlier. "Week" shows the last 7 full days against the 7 before. "Month" shows the last 30 full days against the 30 before.
- **Sales** = the sum of `sales_cents`. Change = (this ÷ previous) minus 1, shown as a whole percent with a sign.
- **Gross margin** = (sales minus cost of goods) ÷ sales, to one decimal internally and shown as a whole percent, next to the store's target.
- **Missed demand** = the sum of `missed_demand_cents`, with the request count.
- **Cash after bills due** = the latest `cash_outlook` row. It does not change with the period control.
- With no data for a period, the card shows a dash and "No data yet".

## Page 1: Today (`/today`)

Reference: `docs/design/today-reference.jpg`. Read the "mistakes that must not be copied" list in `docs/02-design-system.md` first.

### Layout

```
Good morning, Maya.                               [☀ 42°  High 52°] [Today|Week|Month] [Ask Jambo]
Mostly sunny today, 42° · 3 decisions need your approval.

[ Sales yesterday ] [ Gross margin ] [ Missed demand ] [ Cash after bills due ]

(bear) 3 RECOMMENDATIONS FROM LAST NIGHT                    Nothing happens until you approve
[ INVENTORY: Reorder ... ] [ PRICING: Mark down ... ] [ STAFFING: Add Sam ... ]

[ ON THE FLOOR NOW                    ] [ COMING UP                           ]
```

Desktop: four KPI cards in a row, three recommendation cards in a row, two panels side by side. Tablet: two columns. Mobile: one column. The KPI cards become a 2 × 2 grid without their charts, and the recommendations come right after them.

### Shell data

The shell reads real data too. The store name, label and user come from the database. The calibration card shows the day number from `calibration_started_on` and hides after day 7. The sidebar shows no count badges in this phase. The numbers beside Missed demand and Purchasing in the mock-up are notification counts (things the owner has not seen yet), and Jambo has no notifications yet. The "Demo data" chip shows whenever `stores.is_demo` is true.

### Header

- Greeting by store-local time: "Good morning" before 12, "Good afternoon" before 5 PM, "Good evening" after. Then the user's first name.
- Subline: the weather in words and the number of pending recommendations: "Mostly sunny today, 42° · 3 decisions need your approval." With none pending: "You're all caught up."
- Weather card: icon, current temperature, and "Mostly sunny · High 52°". Weather comes from `weather_daily` through the `WeatherProvider` interface in `src/lib/weather/`. The demo store uses its seeded row. A real provider adapter (Open-Meteo is a simple one to start with; check its terms for commercial use before launch) refreshes the cache for non-demo stores. If there is no weather, hide the chip and drop the weather words. Never block the page on a weather request.
- Period control: Today, Week, Month. Stored in the URL (`?period=week`) so it survives a reload.
- **Ask Jambo** button: links to `/ask`, which answers a fixed list of questions since Jan 2, 2027 (`docs/phases/first-pages.md`). The Ask bar at the bottom of the reference image opens it. Do not render a text box that does nothing.

### KPI cards

| Card | Big number | Chip | Small chart |
| --- | --- | --- | --- |
| Sales yesterday (label changes with period) | $4,820 | "+8% vs last Tue", green with an up arrow when positive, red with a down arrow when negative | Sparkline of the last 14 days |
| Gross margin | 46% | "Target 48%", warning style when below target, success style when at or above | A bar showing margin against target |
| Missed demand | $1,240, in brown | "9 requests", brown tint | Mini bars of the last 10 days, in brown tint with the highest day darker |
| Cash after bills due | $18.4k | "Next 14 days", neutral | A soft line of the projected balance over the 14 days (store the daily points in `cash_outlook`) |

Each card links nowhere in this phase (the detail pages come later), so cards are not clickable and have no hover state.

### Recommendations

Section header: the bear mark, "3 RECOMMENDATIONS FROM LAST NIGHT" (the count is live, and it reads "1 RECOMMENDATION" for one), and on the right "Nothing happens until you approve".

Cards are ordered by `impact_cents`, largest first. Each card follows the reference image from top to bottom:

1. **Top row.** On the left, a category tag (INVENTORY, PRICING, STAFFING) and, during calibration, an "Early" chip with the tooltip "Jambo is still learning this store." On the right, a status chip that sums up the trigger: "7 requests · High priority", "Stale stock · 41 days idle", "Peak traffic · Sat 12–4 PM". The chip text and tone are stored in the recommendation's `metrics`.
2. **Evidence panel** (an inset panel), drawn by kind:
   - `reorder`: a product image tile on the left. On the right, the style name and a grid with one box per size, showing the size and the stock on hand. Zero stock is a red "0" on a danger tint, with "out of stock" as its accessible label.
   - `markdown`: a product image tile, a "-25%" chip in mustard, and the old price, an arrow and the new price ("$120 → $90"), with the new price in brown.
   - `add_shift`: the day and time ("Sat 12:00 – 4:00 PM"), a thin timeline of the store's opening hours with the proposed shift highlighted in brown, the employee's initial circle and name, a divider, then "+38% traffic surge" above a small line chart of the day's expected hourly traffic with a marker on the peak.
3. **Second panel** (reorder and markdown only):
   - `reorder`: "7 requests in 10 days" in bold, and under it "4 left without buying, 3 bought something else".
   - `markdown`: mini bars of weekly sales fading toward zero, and "31 pairs on the shelf · Spring stock arrives in 5 weeks".
4. **Title:** "Reorder Nike Air Max 90".
5. **Metrics line:** "12 pairs · $1,080 · arrives Jan 6". For the shift: "4 hours · $72 · Sam at 20 of 24 hours".
6. **Reasons.** The first reason for, as a sentence. Under it, in muted text, "Watch out:" and the first reason against. A "See all reasons" toggle expands the rest. The reference image shows only a reason for. Jambo always shows a reason against as well, because that is a product principle.
7. **Buttons:** **Approve** (primary, wider), **Edit**, **Skip**.

Product images: the reference shows product photos. There are no product images until a POS is connected, so the image tile holds a neutral shoe or boot line illustration on `--surface-inset`. Employee photos are also not available, so use the colored initial circle.

**Approve**

- Writes a decision (`approved`), sets the status, runs the applier for the kind, writes an `actions` row. All in one Server Action.
- `add_shift`: creates a draft shift with `source = 'jambo'` and the recommendation's id. The card collapses to a resolved row: "Approved. Sam is on the schedule for Sat 12 to 4 PM as a draft. **View schedule** · **Undo**".
- `reorder` and `markdown`: the applier returns `needs_connection`. The resolved row says what did not happen and what the owner does now. For a reorder: "Approved. Nothing was sent, because no supplier is connected. Copy the order on Purchasing and send it yourself. **Undo**". For a markdown: "Approved. No price was changed, because no POS is connected. Change it at your register. **Undo**". (Changed on Jan 2, 2027. It used to promise that Jambo would carry it out later, while Purchasing told the owner to send the order.) Do not write "Order placed" or "Price changed".
- If the applier fails (for example the employee now has an overlapping shift), nothing is saved, the card stays, and a toast explains why in plain words with a suggestion ("Sam already has a shift then. Edit the suggestion or skip it.").

**Edit**

Opens a dialog with a form for the kind, prefilled from the payload:

- `reorder`: quantity per size (0 or more), with the total pairs and total cost updating live.
- `markdown`: percent off (5 to 70, step 5), with the new price and the amount given up updating live.
- `add_shift`: employee (or open shift), day, start, end, break. Runs the same shift checks as the Schedule page and shows errors and warnings inline.

"Approve with changes" writes a decision (`edited`) with both the original and final payloads, then applies as above.

**Skip**

Opens a small popover: "Why skip? (optional)" with chips "Not now", "I disagree with the numbers", "Already handled", "Other" (which reveals a short text field), and a Skip button. Writes a decision (`skipped`) with the reason. The resolved row says "Skipped. **Undo**".

**Undo**

Available on a resolved row until the page is left or the underlying thing has changed (for example the draft shift was edited or posted). Writes a decision (`undone`), returns the recommendation to pending and reverses the applier (deletes the draft shift). The decision log keeps every row, including the undone ones.

**States**

- No pending recommendations: the bear, "You're all caught up. Jambo will have new suggestions tomorrow morning."
- Expired recommendations (`expires_at` in the past) are not shown.
- Buttons show a pending state while the action runs and cannot be pressed twice.

### On the floor now

A list panel. First row, derived from real shifts: "**Priya and Diego** are on until 4 PM." (who is on shift right now in store time, and when the next change is), or "Nobody is scheduled right now." Then the five most recent `activity_events`, each with a relative time ("20 min ago").

### Coming up

A list panel. Derived rows first, then `agenda_items` by due date, five rows at most:

- For each of the next 7 days whose forecast is at least 20% above its baseline: "**Saturday** forecast traffic is 38% above normal."
- For a pending reorder: "**Jan 6** the Nike delivery arrives, if you approve today." (the arrival date and supplier come from the recommendation).
- If next week has no posted schedule: "**Next week's schedule** isn't posted yet." with a link to that week on the Schedule page.

### Acceptance criteria for Today

- [ ] The page matches the reference in layout, spacing and style at 1440px wide, using only design tokens. (Compare a screenshot side by side.)
- [ ] Greeting, weather line and pending count are correct for the store's time zone and data.
- [ ] The four KPI cards show the seeded values, and the period control changes the first three. (e2e)
- [ ] Approving the staffing recommendation creates a draft shift for Sam on Saturday 12 to 4 PM that is visible on the Schedule page, and Undo removes it. (e2e)
- [ ] Approving the reorder shows the "nothing was sent" message and records a decision and an action with status `needs_connection`. (e2e)
- [ ] Editing the markdown to 15% and approving records both payloads in the decision log. (e2e)
- [ ] Skipping with a reason records it, and the pending count in the header drops. (e2e)
- [ ] `recommendation_decisions` rows cannot be updated or deleted by any app user. (database test)
- [ ] Everything works with the keyboard alone, and an automated accessibility scan (axe) reports no serious issues.
- [ ] At 390px wide the page is one column and nothing overflows.
- [ ] A user from another store cannot see any of this store's data. (database test)

## Page 2: Schedule (`/schedule`)

There is no reference image for this page. Build it in the same visual language as Today: cream page, near-white cards, black primary button, soft chips.

### Layout

```
Schedule      [<] Dec 21 – 27 [>] [This week]      (Posted · 1 unposted change)   [Team] [Check coverage] [Copy last week] [Post to team]

[ Hours 186 ] [ Labor cost $3,310 ] [ Labor 9.4% of forecast · target 14% ] [ Open shifts 0 ] [ Warnings 2 ]

(bear) Jambo suggests: Add Sam on Saturday, 12 to 4 PM · 4 hours · $72        [Approve] [Edit] [Skip]

+----------------+---------+---------+---------+---------+---------+---------+---------+
|                | Mon 21  | Tue 22  | Wed 23  | Thu 24  | Fri 25  | Sat 26  | Sun 27  |
| Forecast       | $4.6k   | $4.8k   | ...     |         |         | $9.3k   |         |
|                | covered | covered |         |         |         | short 12–4        |
| Open shifts    |         |         |         |         |         |         |         |
| Priya Shah     | 10–6    | 10–6    |         | 10–6    | 10–6    | 10–6    |         |
|  38 / 40 h     |         |         |         |         |         |         |         |
| Diego Ramirez  | ...                                                                   |
| ...            |                                                                       |
| Day total      | 26 h    | 26 h    |         |         |         | 28 h    |         |
|                | $470    | $470    |         |         |         | $504    |         |
+----------------+---------+---------+---------+---------+---------+---------+---------+
```

The numbers in this sketch are examples, not the seed's exact values.

### Header

- Title "Schedule".
- Week picker: previous and next arrows, the range ("Dec 21 – 27"), and a "This week" button. The week is in the URL (`?week=2026-12-21`), always a week-start date.
- Status chip: "Draft" (never posted), "Posted" (posted and unchanged since), "Posted · N unposted changes".
- **Team** opens the team sheet. **Check coverage** runs the staffing rule for the week shown. **Copy last week** and **Post to team** are described below.

### Summary strip

Five small cards for the week shown: scheduled hours, labor cost, labor percentage against the target (success style at or under target, warning style over), open shifts, warnings. Clicking Warnings opens a list of them, each linking to its shift.

### Jambo suggests

A strip above the grid listing pending `add_shift` recommendations for the week shown, each with Approve, Edit and Skip that behave exactly as on Today (the same components and Server Actions). Hidden when there are none.

### The grid

- Columns: the 7 days of the week, starting on the store's first day. Today's column has a subtle highlight. Days the store is closed are shaded.
- **Forecast row:** each day's expected sales, a tiny bar chart of the hourly shape, and a coverage chip: "Covered" (success) or "Short 12–4" (warning) for the largest shortfall. Hovering or focusing the chip shows needed against scheduled, hour by hour.
- **Open shifts row:** shifts with no employee.
- **Employee rows:** active employees, ordered by role then name. The row header shows a colored initial circle, the name, the role, and weekly hours against the maximum ("20 / 24 h"), which turns to warning style past the maximum.
- **Cells:** shift blocks stacked top to bottom by start time. A block shows the time range ("12 – 4 PM") and paid hours. Time-off days show a hatched "Time off" block and cannot take a shift.
- **Shift block styles:** normal shifts are lilac fills with ink text. Shifts that came from Jambo are mustard fills with the small bear mark. Draft shifts have a dashed border, posted shifts a solid one. Open shifts are surface-colored with a dashed strong border. A shift with warnings shows a small warning icon with the list on hover and focus.
- **Day total row:** hours and cost for each day.

### Editing shifts

- **Add:** click an empty area of a cell, or focus the cell and press Enter. A dialog opens with the employee and day filled in: start, end, break minutes (defaults to 30 for shifts of 6 hours or more, otherwise 0), note. Start and end default to the store's opening time and 8 hours later, capped at closing.
- **Edit:** click a shift. The same dialog, with Delete.
- **Checks:** blocking errors show inline and disable Save. Warnings show inline, and Save stays enabled.
- **Move by drag:** drag a shift to another day or another employee's row (or the open shifts row). Times stay the same. The drop runs the same checks: a blocking error cancels the move with a toast, and warnings are kept on the shift. Use `@dnd-kit` with its keyboard sensor so the move also works with the keyboard, and keep "Move to" fields (employee and day) in the edit dialog as a plain alternative.
- **Optimistic:** the grid updates at once and rolls back with a toast if the server rejects the change.
- **Delete** asks for confirmation only for posted shifts.

### Copy last week

Copies every shift from the previous week into the week shown, same weekday and times, as drafts with `source = 'copied'`. Rules: only into a week that has no shifts (otherwise the button is disabled with a tooltip explaining why). Skips shifts for inactive employees and for days the employee now has time off, and reports what was skipped ("Copied 24 shifts. Skipped 2: Lena is off Thursday and Friday.").

### Post to team

- Marks every draft shift in the week as posted, records the week in `schedule_weeks`, and clears the unposted-changes count.
- A confirmation dialog summarizes the week: hours, cost, labor percentage, open shifts and warnings. Warnings do not block posting.
- Be honest about what posting does in this phase. The dialog says: "Posting marks this week as final. Sending it to your team by text arrives with the shop floor app."
- Any change to a posted week (add, edit, move, delete) counts as an unposted change. An edited shift goes back to draft style until the week is posted again.
- **Print:** a print stylesheet gives a clean one-page week (names down the side, days across), so the owner can pin it up. This is the way to share the schedule in Phase 1.

### Team sheet

A side sheet for the minimum staff management that scheduling needs:

- List of employees with role, rate and maximum hours. Add, edit, and deactivate (never hard-delete, because past shifts refer to them).
- For each employee: name, role title, hourly rate, maximum weekly hours, color, weekly availability (per weekday: unavailable, all day, or a from and to time), and time off (date ranges).
- Only owners and managers can see rates and edit the team.

### Mobile

Under 768px the grid becomes a day view: a day picker across the top (seven chips with the date and total hours) and a list of that day's shifts grouped by employee, with an "Add shift" button. Drag and drop is desktop only. Everything else works.

### Acceptance criteria for Schedule

- [ ] The seeded week renders with the right shifts in the right cells in the store's time zone, including when the browser is set to a different time zone. (e2e, with the browser time zone set to `Asia/Kolkata`)
- [ ] An owner can add, edit, move (drag and keyboard) and delete a shift, and the totals update. (e2e)
- [ ] An overlapping shift cannot be saved, in the UI and directly against the database. (unit and database tests)
- [ ] Each warning in the table appears when its rule is broken. (unit tests, plus one e2e)
- [ ] Hours, cost and labor percentage match hand-calculated values for the seeded week. (unit test with fixed data)
- [ ] The Saturday forecast cell shows "Short 12–4", and Check coverage yields exactly one suggestion: Sam, Saturday, 12 to 4 PM. (unit test and e2e)
- [ ] Approving that suggestion from the Schedule page adds the mustard draft shift, the chip changes to "Posted · 1 unposted change", and the Saturday coverage chip changes to "Covered". (e2e)
- [ ] Copy last week fills an empty week and reports skipped shifts. (e2e)
- [ ] Post to team marks the week posted, and a later edit shows as an unposted change. (e2e)
- [ ] The daylight-saving tests pass.
- [ ] A user with the staff role can view the schedule and cannot change it or see pay rates. (database test)
- [ ] Keyboard-only use works for every action, and the accessibility scan reports no serious issues.
- [ ] The print view fits a week on one landscape page.

## Milestones

Work through these in order. Each milestone is one or more Claude Code sessions. Finish a milestone (acceptance met, tests passing, `docs/STATUS.md` updated, committed) before starting the next.

### M0. Project setup

- Scaffold a Next.js app (App Router, TypeScript, Tailwind, ESLint, `src/` directory, pnpm) at the repo root. The folder already contains `CLAUDE.md`, `docs/`, `.claude/` and `public/brand/`. If the scaffolder refuses because the folder is not empty, scaffold into a temporary folder and move the files in, keeping the existing ones.
- TypeScript strict. Prettier. Path alias `@/*` to `src/*`.
- Add shadcn/ui, Vitest (with one sample test), Playwright (with one smoke test).
- `supabase init`. Add the `db:*` scripts from `CLAUDE.md`, plus `db:seed`.
- `.env.example`, `.gitignore` (including `.env.local`, `ml/data/`, `CLAUDE.local.md`), a README with setup steps.
- GitHub Actions workflow: lint, typecheck, unit tests. (End-to-end tests join in M4.)
- `git init` and a first commit.

Done when: `pnpm dev` serves a page, and `pnpm lint`, `pnpm typecheck` and `pnpm test` pass.

### M1. Design tokens and the app shell

- Tokens in `globals.css`, Inter through `next/font`, the type scale.
- Primitives: Button, Chip, Card, CategoryTag, SegmentedControl, Dialog, Sheet, Popover, Toast, EmptyState.
- Shell: TopBar, Sidebar with all nav items and icons, CalibrationCard, mobile drawer, ComingSoon pages for every route that is not Today or Schedule.
- A contrast unit test over the token pairs. A dev-only page at `/dev/components` that shows every primitive.
- Use hard-coded store and user names for now.

Done when: the shell matches the reference's top bar and sidebar at 1440px and works as a drawer at 390px.

### M2. Database, auth and tenancy

- Migrations: `organizations`, `stores`, `profiles`, `memberships`, `store_hours`, the two RLS helper functions, policies, the `updated_at` trigger.
- Supabase auth with magic links, `src/proxy.ts`, `/login`, the confirm route, sign out. Sign-in is for existing users only in this phase (no public sign-up).
- Current-store resolution, and the shell reading the real store and user.
- Seed script part 1 (`scripts/seed-demo.ts`, run with the secret key against the local database only): organization, store, hours, owner. The dev-only "Sign in as demo owner" button.
- RLS tests with two stores.

Done when: signing in as Maya shows her store in the shell, and a second user cannot read it.

### M3. Schedule data and rules

- Migrations: `employees`, `employee_pay`, `employee_availability`, `time_off`, `shifts` (with the exclusion constraint), `schedule_weeks`, `demand_forecast_hourly`.
- `src/lib/time/` and `src/lib/domain/` for shifts, labor, coverage and warnings, each with tests written first.
- Seed part 2: employees, pay, availability, two posted weeks of shifts with an empty week after them, the forecast.

Done when: the unit tests cover every rule in "Business rules", including the daylight-saving cases.

### M4. Schedule page

Build in this order, checking each in the browser: read-only grid, summary strip, add and edit dialog, delete, drag and keyboard move, team sheet, copy last week, post to team, warnings list, mobile day view, print view. Then the end-to-end tests, added to CI.

Done when: the Schedule acceptance criteria that do not involve suggestions pass.

### M5. Today data and the recommendation engine

- Migrations: `daily_store_metrics`, `cash_outlook`, `weather_daily`, `recommendations`, `recommendation_decisions`, `actions`, `activity_events`, `agenda_items`.
- Domain: KPI functions, payload schemas per kind, `suggestShifts`, the appliers (`add_shift` real, the other two `needs_connection`) with undo.
- Server Actions: approve, edit-and-approve, skip, undo, check coverage.
- Seed part 3: metrics, cash, weather, the two seeded recommendations, activity, agenda. The seed then runs the staffing rule to create the third.

Done when: the unit tests pass, including "the seed produces exactly the Sam suggestion".

### M6. Today page

Header and weather, KPI cards with charts, recommendation cards with all three evidence types, approve, edit, skip and undo, the two list panels, then the "Jambo suggests" strip and Check coverage on the Schedule page. Then the end-to-end tests.

Done when: all Today and Schedule acceptance criteria pass.

### M7. Polish and deploy

- Loading skeletons, empty states and error states on both pages.
- Accessibility pass (keyboard, focus order, labels, axe in Playwright) and responsive pass (390, 768, 1024, 1440).
- Create the hosted Supabase project and the Vercel project. Apply migrations. Set environment variables. A script (`scripts/create-demo-user.ts`) that creates a user with their own demo store, for the founders and for demos.
- Check the deployed app on a laptop and a phone.

Done when: "What done means" at the top is true.

### M8. Landing page (optional, last)

A single public page at `/`: the bear and wordmark, one headline, three short sections (what Jambo captures, how the morning brief works, "nothing happens until you approve"), a screenshot of Today, and a waitlist form (email and store name) that writes to a `waitlist` table through a Server Action with validation and a honeypot field. Shaurya decides whether to do this now or later.

## Open questions for the founders

None of these block the build. Each has a default that the spec already uses.

1. **Accent color on Ask Jambo.** The Ask Jambo mock uses an orange-red that is not in the palette. Default: palette brown.
2. **Does the owner work shifts?** Default: the owner is not in the schedule unless added as an employee.
3. **Labor target.** The demo store uses 14% of sales. Ask pilot owners what they aim for, and make it a store setting.
4. **Sales per staff member per hour.** The demo uses 4. This drives every staffing suggestion until a real model replaces it, so ask pilot owners how many customers one person can serve.
5. **How staff see the schedule before the shop floor app exists.** Default: print view. A read-only share link is a small addition if owners ask for it.
6. **Final bear art.** The repo has a placeholder SVG. Supply final art as `public/brand/jambo-bear.svg` and the mascot as `public/brand/jambo-mascot.png`.
