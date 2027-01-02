"""The canonical issues: one record per thing the audits say, duplicates merged.

`add()` holds everything written by hand. `src` lists the audit entries that belong to the issue
("A1 RUN-020 A2 N-3 A3 F-4": a source name applies to every id after it). `ev` lists entries whose
own audit text is quoted as the evidence. Numbers (RB-001 and so on) are given by
`register_build.py` in the order the gaps stand here, so add new gaps at the end of the file.
"""

from __future__ import annotations

# ruff: noqa: E501, ANN001, ANN201 -- mostly lines of prose, and small helpers.

DECISIONS = {
    "D": "demand",
    "R": "replenishment",
    "S": "seasonal purchasing",
    "K": "deadstock",
    "M": "markdown and clearance",
    "O": "supplier offers",
    "C": "reconciliation",
    "P": "cash and payments",
    "W": "staffing and owner workflow",
    "F": "forecasting benchmark",
    "T": "software testing",
}

ISSUES: list[dict] = []


def add(
    key,
    wp,
    title,
    statement,
    dec,
    direction,
    mechanism,
    src,
    ev="",
    sev=None,
    why=None,
    code=None,
    ask=None,
    notes="",
):
    """One gap. `sev` overrides the highest priority the audits give; `why` says for what reason."""
    assert key not in {i["key"] for i in ISSUES}, key
    ISSUES.append(
        dict(
            key=key,
            wp=wp,
            title=title,
            statement=statement,
            dec=dec,
            direction=direction,
            mechanism=mechanism,
            src=src,
            ev=ev,
            sev=sev,
            why=why,
            code=code,
            ask=ask,
            notes=notes,
            disposition="open",
        )
    )


def verified(key, title, statement, dec, src, notes=""):
    """Working behaviour that no audit asks to change."""
    ISSUES.append(
        dict(
            key="VE-" + key,
            wp="none",
            title=title,
            statement=statement,
            dec=dec,
            direction="None claimed. The audits describe it and do not ask for a change.",
            mechanism="Keep. A change elsewhere must not break it.",
            src=src,
            ev="",
            sev=None,
            why=None,
            code=None,
            ask=None,
            notes=notes,
            disposition="verified-existing",
        )
    )


def rule(title, statement, dec, src, ev="", notes=""):
    """A rule about how the simulator is used or described, not a change to it."""
    n = 1 + sum(i["key"].startswith("UR-") for i in ISSUES)
    ISSUES.append(
        dict(
            key=f"UR-{n:03d}",
            wp="none",
            title=title,
            statement=statement,
            dec=dec,
            direction="Applies to how results are read, not to the world.",
            mechanism="Follow the rule in every report.",
            src=src,
            ev=ev,
            sev=None,
            why=None,
            code=None,
            ask=None,
            notes=notes,
            disposition="usage-rule",
        )
    )


# --- WP-01 Stock costs and space ----------------------------------------------------------

add(
    "holding",
    "WP-01",
    "Holding stock costs nothing inside the world",
    "No simulated shop pays for keeping stock, and the 20% a year is added by the scoring tool afterwards, so no owner ever feels it and more stock always looks better.",
    "R S K M P",
    "Rewards buying more and holding longer",
    "Charge a holding cost inside the run, to every policy alike, so that it reaches the bank balance and the owner's rules.",
    "A2 R-152 A3 I-02 F-2 P0-3 SCORE-3 FREE-5 INDEP-14 NOLOOP-06 Q-MONEY-6 Q-FOUNDER-6 DISPUTE-07 TASK-2 USE-3 CASE-store-3000023",
    "A3:F-2 A3:PAIR-12 A3:SCORE-3",
)
add(
    "space",
    "WP-01",
    "A shop never runs out of room",
    "The shop floor and stockroom have no size, so any number of units fits and nothing is blocked, stacked or lost for lack of space.",
    "R S K M W",
    "Rewards deep stock, bulk buys and accepting every delivery",
    "Give each shop a capacity in units, linked to its size and rent. Over it, receiving slows and pairs are harder to find.",
    "A1 SHOP-013 A2 R-005 V-082 Q-B6 A3 I-01 FORGOT-3 CANNOT-5 VIEW-09-3 Q-07",
    "A3:I-01 A2:R-005 A3:P0-3",
    sev="P0",
    why="Agent 3's P0-3 asks for a cost and a limit together, Agent 2 gives the limit alone P2.",
)
add(
    "open_free",
    "WP-01",
    "Opening stock is a free gift in comparisons",
    "A run that starts with three times the stock pays nothing for it, so it wins on margin and cash without a better decision.",
    "R S K P",
    "Rewards any policy or setting that begins with more stock",
    "Charge opening stock at cost, the same way, in every comparison.",
    "A3 GAME-3 PAIR-12 PAIR-11",
    "A3:PAIR-12 A3:PAIR-11 A3:GAME-3",
    sev="P1",
    why="Agent 3 lists it among the policies that win here and lose in a real shop, and it touches every buying comparison. No audit gives a P number.",
)
add(
    "dead_pile",
    "WP-01",
    "Stock piles up to levels no owner described",
    "At the end of the run 41% of stock at cost had not sold in 90 days, the middle shop held 16% more units than a year before, and single sizes reached 428 pairs.",
    "R K M",
    "Makes deadstock common and harmless, and hides the cost of a wrong size mix",
    "Recheck after holding cost, space and ageing are in. Compare the depth of the best sizes with the owner's answer of about 15 pairs.",
    "A2 V-020 A3 PILE-1 PILE-3 UNK-2 ANSWER-1 CASE-store-4 TASK-4",
    "A3:PILE-1 A3:PILE-3 A3:ANSWER-1",
    ask="How many of your best-selling size do you hold at most, and what share of your stock has not sold in three months?",
    notes="The audit says 41% 'looks high' and that nobody has checked it against a real shop.",
    sev="P2",
    why="It is what the lack of a holding cost and a limit (P0-3) leads to. No audit gives a P number.",
)

# --- WP-02 Ageing and markdowns ------------------------------------------------------------

add(
    "md_loses",
    "WP-02",
    "Marking down always loses money",
    "In the paired runs the shop earned more with every markdown and promotion switched off, in 12 of 12 shops, so the best policy here is never to discount.",
    "M K S P",
    "Rewards never discounting, which is bad advice in a real shop",
    "Give waiting a cost (holding, space, lost appeal, cash) and check with paired runs that both waiting and marking down can win.",
    "A3 F-1 P0-4 SCEN-12 TASK-5 GAME-1 PAIR-15 DISPUTE-06 UNK-5 USE-4",
    "A3:F-1 A3:PAIR-15",
    notes="Agent 3 did not test distressed shops: the twelve paired shops all survived.",
    ask="Think of the last thing you marked down deeply. Were you better off than if you had kept it, and how do you know?",
    code="world/merchant.py, world/markdown_steps.py, world/habits.py (from A3:O-07); measured by switching markdowns and campaigns off",
)
add(
    "no_ageing",
    "WP-02",
    "Old stock never loses its value or its appeal",
    "A pair is as sellable after a year on the shelf as on its first day. Boxes do not go shabby and last year's version does not look old.",
    "K M S",
    "Understates the cost of waiting",
    "Let a unit lose selling power with time on the shelf and at the end of its season or model.",
    "A2 R-147 V-112 A3 RARE-7",
    "A2:R-147 A3:RARE-7 A3:P0-4",
    sev="P0",
    why="It is one of the causes Agent 3's P0-4 names for markdowns never paying. Agent 2 gives the row itself a lower level.",
)
add(
    "carryover",
    "WP-02",
    "Carrying stock over to next year is automatic, never a decision",
    "Unsold seasonal goods simply stay. The owner never weighs packing them away against marking them down.",
    "M K S",
    "Hides the main alternative to an end-of-season markdown",
    "Make 'pack and hold' a choice with a cost, a place to keep it and a price next year.",
    "A1 OWN-019 A2 S-6 U-06 V-004 V-083 Q-C7 A3 Q-15",
    "A2:S-6 A1:OWN-019",
    ask="What do you do with seasonal stock that did not sell: mark down, keep for next year, send back, sell in bulk?",
)
add(
    "price_level",
    "WP-02",
    "The price on the tag does not change how many people buy",
    "Multiplying every list price by three leaves demand identical to four decimals. Only a discount against an item's own full price has any effect.",
    "D M S F",
    "Rewards high prices and hides the cost of price rises",
    "Let the shop's price level and a price rise change the chance of buying.",
    "A1 CUST-008 A3 D-12 F-8 P1-9 GAME-5 DISPUTE-01 NOLOOP-07 INDEP-12 FREE-2 OUTSIDE-9 Q-01",
    "A3:F-8 A1:CUST-008",
)
add(
    "no_discount_response",
    "WP-02",
    "Most ordinary shoppers ignore a discount of any depth",
    "In more than half of the shops the ordinary customer does not respond to a markdown at all.",
    "M K D",
    "Makes markdowns look useless in most shops",
    "Draw a response for every shop, with the range set from retailers' answers.",
    "A1 CUST-007 OFF-004 A2 R-196 REV-03 Q-F1 A3 D-13 RARE-5 Q-CUST-4",
    "A2:REV-03 A3:F-8",
    notes="51 of the 128 audited shops respond, by Agent 2's and Agent 1's count.",
)
add(
    "md_clock",
    "WP-02",
    "Markdowns follow a no-sale clock and random depths, not the season",
    "An item is cut after a fixed number of days without a sale, by a depth drawn for that item. End of season, cash and what was paid do not enter.",
    "M K S",
    "Teaches timing that no owner uses",
    "Trigger markdowns from the season's end, stock cover and cash as well as the clock.",
    "A1 OWN-025 OWN-026 A2 R-192 V-032 Q-F2 A3 O-07 ANSWER-5 Q-OWNER-3 IRRATIONAL-1",
    "A3:O-07 A3:ANSWER-5",
)
add(
    "md_below_cost",
    "WP-02",
    "A markdown goes deeper without asking what the item cost, and marked-down goods are still reordered",
    "Three owners in four cut again by the clock, and half keep reordering a shoe after it has been marked down.",
    "M R K",
    "Adds losses that a real owner would avoid, which makes discounting look worse",
    "Tie the depth and the reorder choice to cost, season and cover.",
    "A1 OWN-027 OWN-029",
    "A1:OWN-027 A1:OWN-029",
)
add(
    "md_return_full",
    "WP-02",
    "A marked-down shoe can go back to full price",
    "A markdown ends when the record says the last pair is gone, and one owner in five restores the full price when a large refill arrives, although a founder said that never happens at the end of a season.",
    "M K",
    "Overstates what a marked-down line earns later",
    "Keep a marked-down line marked down until it leaves the range.",
    "A1 OWN-028 DISC-5",
    "A1:DISC-5 A1:OWN-028",
    notes="Contradiction recorded by Agent 1 between the code and a founder's answer.",
)
add(
    "md_accept",
    "WP-02",
    "The owner accepts every markdown the rule proposes, on core lines too",
    "Nothing is protected and no owner refuses. Real owners rarely mark down the lines they carry all year.",
    "M K W",
    "Over-applies markdowns, which makes them look worse",
    "Exempt core lines for most owners and let owners refuse or delay.",
    "A3 O-08 VIEW-01-3",
    "A3:O-08 A3:VIEW-01-3",
)

# --- WP-03 What the owner hears ------------------------------------------------------------

add(
    "deaf",
    "WP-03",
    "The owner never hears that somebody asked",
    "An owner sees only sales and stock records. A size that is empty sells nothing, so the owner reads it as no demand, however many people asked.",
    "D R S K F W",
    "Makes any method that sees requests look far better than it would beside a real owner",
    "Let staff pass on some missed requests, with a chance that depends on how often it happened and how busy the day was.",
    "A1 RUN-020 OWN-002 CASE-MISS-5 CASE-REC-3 A3 O-02 F-4 P0-5 SCEN-06 UNK-4 Q-09 DISPUTE-03 DISPUTE-04 INDEP-08 CASE-ALL-2 CASE-store-19 LOOP-1",
    "A3:F-4 A3:CASE-store-19 A3:DISPUTE-03",
    notes="Agent 3: the best-selling tenth of sizes is out of stock as often as the slowest half (29% of days).",
)
add(
    "request_log",
    "WP-03",
    "Nobody writes down what was asked for",
    "There is no lost-sale notebook, form or till button, so the data holds no trace of missed demand, not even a partial or biased one.",
    "D R F",
    "Removes the one real-world signal Jambo wants to add",
    "Add an optional, partial request log: some requests, some days, some staff.",
    "A1 OBS-010 A2 N-3 U-01 V-041 R-110 Q-07 Q-I7",
    "A2:N-3 A1:OBS-010",
    notes="R-110 ('sales are not demand') is handled well in the truth tables. It is kept here because the shop has no log of its own.",
)
add(
    "core_blind",
    "WP-03",
    "A wrong idea of which styles are core or seasonal is never corrected by what people ask for",
    "The owner's sorting of styles is mostly right on day one, and a style sorted wrongly is starved or overbought with no way to hear it.",
    "R S K",
    "Builds in a mistake that any model can fix, which flatters the model",
    "Let requests and sales correct the owner's idea over time.",
    "A1 OWN-018 OWN-020 A3 O-12 IRRATIONAL-2 IRRATIONAL-5",
    "A1:OWN-018 A3:O-12",
)

# --- WP-04 Shops that could exist ----------------------------------------------------------

add(
    "traits",
    "WP-04",
    "A shop's traits are drawn independently, so shops come out that could not exist",
    "Price level, size, place, rent, staff, supplier count and range do not know about each other.",
    "D R S P F T",
    "Averages over shops that no retailer would recognise",
    "Draw a kind of shop first, then draw its traits together.",
    "A1 SHOP-012 CAT-010 CASE-OK-6 A2 R-001 S-5 U-22 REV-06 A3 S-02 INDEP-13",
    "A1:SHOP-012 A2:S-5",
)
add(
    "location",
    "WP-04",
    "A place is only a time zone",
    "There is no main street, mall, tourist town or college town. The four places differ by clock, currency and shared weather.",
    "D S F",
    "Removes the main cause of real differences between shops",
    "Add a kind of place that sets footfall shape, rent, seasons and weather together.",
    "A1 SHOP-002 CASE-MISS-6 A2 R-006 A3 S-03 FORGOT-6 P3-1",
    "A3:S-03 A2:R-006",
)
add(
    "never_business",
    "WP-04",
    "Some shops were never a business",
    "Shops are drawn with fixed costs, a loan or an owner's pay their sales could never carry, and they fail from day one whatever anybody decides.",
    "P R W F",
    "Averages reward advice that suits a dying shop: buy less, take no pay",
    "Reject or redraw a shop whose expected sales cannot carry its costs. Keep real decline, but give it a cause.",
    "A1 FIN-002 FIN-017 CASE-NO-9 CASE-NO-14 CASE-REC-6 CASE-SHOP-B CASE-SHOP-C CASE-SHOP-D CASE-REC-10 A2 REV-09 A3 F-10 P0-6 O-17 M-06 REASON-1 PREDICT-10 YEARDAY-4 CASE-store-17 CASE-store-22 CASE-ALL-4 DISPUTE-11 PILE-2",
    "A3:F-10 A3:CASE-store-22 A1:CASE-REC-6",
)
add(
    "wages_volume",
    "WP-04",
    "Wages and family-run shops are unrelated to how busy the shop is",
    "One shop in ten has no wage bill at all, including shops selling over a million dollars a year.",
    "W P",
    "Gives some shops free labour",
    "Tie staff hours to footfall and opening hours. Limit family-run shops to a size a family can run.",
    "A1 FIN-006 A2 R-035 A3 M-02 YEARDAY-2",
    "A1:FIN-006 A3:M-02 A3:YEARDAY-2",
)
add(
    "population",
    "WP-04",
    "Shops range up to $5 million a year, far beyond an owner-run store",
    "Weekly visitors come from three equally likely bands and sales run from about $100,000 to $5 million, so some shops are big-box stores with 65 styles.",
    "F R P",
    "Mixes in shops that Jambo will never serve",
    "Set the range of sizes from the shops the product is for, and report the rest apart.",
    "A1 SHOP-005 A3 S-06 S-07 Q-SHOP-1 Q-SHOP-2 Q-FOUNDER-1",
    "A3:S-07 A3:CASE-store-4",
    ask="Is the product for shops of $300,000 to $1.5 million a year, or for the whole range up to $5 million?",
    notes="The first question is for the founders, by Agent 3's list.",
)
add(
    "rent",
    "WP-04",
    "Rent follows sales, not the place",
    "Rent is 5% to 12% of what a shop of its size usually sells, so a good corner costs nothing extra and an old lease or an owned building is only a dice roll.",
    "P",
    "Hides rent as a cause of failure and makes weak shops look affordable",
    "Set rent from the kind of place and the floor area. Add lease age and renewal.",
    "A1 FIN-004 FIN-005 A2 R-212 R-282 V-006 A3 M-01 INDEP-15 VIEW-01-6 Q-MONEY-1",
    "A3:M-01 A1:FIN-004",
)
add(
    "old_loans",
    "WP-04",
    "Opening loans can be impossible for the shop",
    "Four shops in ten begin with a loan, and one clothes shop repaid $61,660 a month.",
    "P",
    "Creates cash crises with no business reason",
    "Size the opening loan from what the shop could have borrowed and repaid.",
    "A1 FIN-011 CASE-NO-8 CASE-SHOP-I A3 M-07",
    "A1:CASE-NO-8 A1:CASE-SHOP-I",
)

# --- WP-05 Staff and attention -------------------------------------------------------------

add(
    "no_staff",
    "WP-05",
    "Staff are a wage bill: cutting hours saves money and loses no sale",
    "There are no employees. Hours can be cut in a bad month and sales are identical to the unit.",
    "W P C",
    "Rewards cutting staff, and gives the Schedule page nothing to be measured against",
    "Give staff hours a capacity, and let too few hours lose sales, slow receiving and raise mistakes.",
    "A1 FIN-007 FIN-008 CASE-MISS-1 A2 F-3 R-040 R-041 R-042 R-046 R-047 R-048 R-051 R-265 P-03 U-15 V-034 V-043 V-053 V-065 V-027 Q-D4 Q-D5 A3 O-18 O-19 F-3 P1-5 SCEN-01 GAME-2 PAIR-01 LOOP-5 NOLOOP-04 DISPUTE-02 FORGOT-1 FREE-6 Q-06 Q-STAFF-2",
    "A3:F-3 A3:PAIR-01",
)
add(
    "capacity",
    "WP-05",
    "Every customer is served at once, however many arrive",
    "The share of visitors who ask is one fixed number per shop, on the quietest morning and on the busiest Saturday.",
    "D W F",
    "Overstates sales on busy days and hides the value of staffing",
    "Set a number of customers a staff-hour can serve, and let the rest leave.",
    "A1 RUN-010 CUST-002 CASE-NO-2 CASE-REC-1 CASE-REC-2 A2 N-7 R-045 V-044 V-130 Q-04 Q-D1 A3 S-08 O-20 PREDICT-05 CANNOT-1 VIEW-14-1 FREE-1 YEARDAY-1 CASE-store-27 Q-SHOP-3 Q-STAFF-1",
    "A1:CASE-REC-2 A3:YEARDAY-1",
    ask="On a busy Saturday, how many people can one person serve in an hour, and of ten who would have bought, how many leave without being served?",
)
add(
    "owner_time",
    "WP-05",
    "The owner has unlimited time and never forgets",
    "Every size of every style is reviewed on schedule, every bill is paid on its day and every markdown is applied at opening.",
    "W R M P",
    "Removes the gap Jambo is meant to fill: things a busy owner did not get to",
    "Give the owner a limited number of tasks an evening. What is not done waits.",
    "A1 RUN-006 A2 F-4 R-020 R-021 R-071 R-072 P-14 V-016 V-045 Q-D6 A3 O-01 F-5 P1-4 RARE-1 RARE-2 EASY-4 FORGOT-2 DISPUTE-05 PREDICT-01 VIEW-01-7 CASE-store-1 CASE-ALL-1 Q-OWNER-2 Q-STAFF-4 PREDICT-02",
    "A3:F-5 A3:CASE-store-30",
)
add(
    "owner_away",
    "WP-05",
    "The owner is never ill or away",
    "The owner acts on every day of the run. No holiday, illness, trade show or family event stops ordering, markdowns or payments.",
    "W R P",
    "Overstates how well a shop runs without help",
    "Add spells when the owner does nothing or only the urgent things.",
    "A1 RUN-007 A2 R-022 V-042 A3 O-16 SCEN-02 CANNOT-12 VIEW-02-5 Q-OWNER-6",
    "A3:SCEN-02 A2:R-022",
)
add(
    "errors_busy",
    "WP-05",
    "Mistakes have nothing to do with busy days, new staff or an untidy stockroom",
    "Each kind of error has the same small chance on every day of the run, for every hand.",
    "C W R F",
    "Makes errors look like noise that cannot be prevented or predicted",
    "Raise error rates with footfall, short staffing and deliveries.",
    "A1 REC-016 A2 F-7 R-066 R-144 R-246 P-05 U-23 V-144 V-063 Q-D3 A3 R-01 R-05 SCEN-09 CLEAN-3 INDEP-01 INDEP-02 REASON-4 NOLOOP-05 VIEW-05-3 Q-10 Q-STAFF-5",
    "A2:F-7 A3:SCEN-09",
)
add(
    "receiving",
    "WP-05",
    "A delivery is on the shelf the moment the doors open",
    "Boxes are never waiting to be opened, checked and tagged, in the quietest week or the busiest.",
    "R W C D",
    "Overstates how fast stock can be sold in the peak",
    "Put a receiving delay between the door and the shelf, longer when the shop is busy or short of staff.",
    "A1 RUN-005 REC-005 A2 F-6 R-062 P-13 V-080 Q-D2 A3 I-03 P2-8 VIEW-05-2 Q-STAFF-3",
    "A2:F-6 A3:I-03",
)
add(
    "substitution",
    "WP-05",
    "Whether a customer takes another shoe depends on the crowd, not on the seller",
    "It is one number per shop, and in half of the shops the ordinary customer never takes a substitute.",
    "D R W F",
    "Overstates the cost of a missing size in some shops, and hides what a good seller saves",
    "Let the share depend on who is serving and how busy they are. Remove the shops where nobody ever switches.",
    "A1 CUST-006 CUST-029 A2 REV-02 R-052 V-050 V-051 Q-D7 Q-A4 A3 D-18 D-19 RARE-3 REASON-2 VIEW-06-1 VIEW-04-4 Q-CUST-5",
    "A2:REV-02 A3:RARE-3",
    notes="The audits count this differently: Agent 2 says 58 of 128 shops have an ordinary shopper who never switches, Agent 3 says the share is almost nil in about a fifth of shops once shopper kinds are counted.",
)
add(
    "counts_easy",
    "WP-05",
    "Counting stock is perfect, free and done almost every night",
    "Seven owners in ten look into a few odd sizes each evening. Every check is exactly right, takes no time and costs nothing.",
    "C W F",
    "Reveals the true stock far too often, which makes reconciliation look easy and worthless",
    "Give counts a time cost, a chance of being wrong and a rarer rhythm.",
    "A1 REC-011 REC-013 A3 I-10 I-11 CLEAN-1 CLEAN-2 TASK-7",
    "A3:TASK-7 A3:CLEAN-1",
    notes="Agent 3 corrected its own first finding here (A3:CORR-1): the founders' 'once or twice a year' is what the whole-shop count does. The complaint that stands is the nightly check of a few sizes.",
)
add(
    "bill_check",
    "WP-05",
    "The owner checks every supplier bill perfectly",
    "Every wrong bill is caught against the stock record, every time.",
    "P C W",
    "Removes the value of checking bills",
    "Let some bills go unchecked, more so in busy weeks.",
    "A1 SUP-028",
    "A1:SUP-028",
)
add(
    "wrong_harmless",
    "WP-05",
    "Wrong records cost the shop almost nothing",
    "Switching off theft, damage, receiving mistakes and late entries raises units sold by only 0.3% to 0.4%.",
    "C R",
    "Makes reconciliation advice look worthless",
    "Recheck once errors come in bursts, staff cannot always find a pair and counts are rare.",
    "A1 REC-015 A3 F-6 PAIR-05 PAIR-06 GAME-7 PILE-4",
    "A3:F-6 A3:PAIR-05 A3:PAIR-06",
)

# --- WP-06 Product kinds, seasons and weather ----------------------------------------------

add(
    "no_kinds",
    "WP-06",
    "Nothing is a boot, a sandal or a school shoe",
    "A product is a style, a colour and a size. It has no category, gender or season, so nothing about it can explain when it sells.",
    "D S R M F O",
    "Hides the first thing a buyer or a model would use",
    "Give every style a kind, with its own season, price, size run and return rate.",
    "A1 DEM-001 A2 F-2 R-140 R-176 V-007 A3 S-12 P1-1 FORGOT-4",
    "A2:F-2 A3:S-12",
)
add(
    "season_random",
    "WP-06",
    "A seasonal style peaks on a random day of the year",
    "Each seasonal style draws its own season, unrelated to the calendar or to other styles, so a shop has no spring and no fall.",
    "S D M K R F",
    "Gives a forecast no credit for knowing the calendar and no penalty for ignoring it",
    "Tie the season to the kind of product and to the calendar, with some spread.",
    "A1 DEM-009 DEM-012 CASE-REC-7 A2 N-6 Q-09 Q-C1 A3 D-30 F-9 RARE-6 PREDICT-09 INDEP-05 DISPUTE-08 Q-04 CASE-ALL-3",
    "A3:F-9 A3:D-30 A2:N-6",
)
add(
    "weather_mix",
    "WP-06",
    "Weather changes how many people come and never what they want",
    "A cold week brings fewer visitors and sells no more boots.",
    "D S R F",
    "Hides the main surprise in seasonal selling",
    "Let weather move demand between kinds of product.",
    "A1 DEM-019 A2 R-105 R-120 U-21 Q-C2 A3 INDEP-06 OUTSIDE-4 Q-11",
    "A2:R-105 A1:DEM-019",
)
add(
    "weather_spells",
    "WP-06",
    "Weather has no spells and no seasons",
    "Each region gets one number for each block of three days, with the same odds in January and July and no memory of the block before.",
    "D S F",
    "Removes long bad spells, which are what hurt a shop",
    "Draw weather that lasts, with a yearly pattern by region.",
    "A1 ENV-001 A3 D-07 P1-2 SCEN-11 INDEP-07 PREDICT-08",
    "A3:SCEN-11 A3:D-07",
)
add(
    "yearly_wave",
    "WP-06",
    "Each shop's year peaks on a random day",
    "On top of the trading seasons each shop follows one smooth yearly wave whose peak is drawn at random.",
    "D S F",
    "Gives a shop a busy season nobody could explain",
    "Drop the wave or tie its peak to the kind of place and trade.",
    "A1 TRAF-002 A3 D-05",
    "A1:TRAF-002",
)
add(
    "school_dates",
    "WP-06",
    "Back-to-school falls on the same dates everywhere",
    "Each season has a fixed shape on the calendar, whatever the local school date.",
    "D S",
    "Makes the largest children's peak easier to predict than it is",
    "Draw a school start date by region.",
    "A1 ENV-010 A2 R-103 V-123 A3 VIEW-13-1",
    "A1:ENV-010 A2:R-103",
)
add(
    "collections",
    "WP-06",
    "New collections arrive on fixed random dates, evenly round the year",
    "A shop's collection dates are drawn once and repeat, unrelated to spring and fall, and every colour stays or goes by rule.",
    "S K M",
    "Removes the two buying seasons a shoe shop lives by",
    "Bring most collections in for spring and fall, with a few in between.",
    "A1 CAT-009 A2 V-002 A3 I-07",
    "A1:CAT-009 A3:I-07",
)
add(
    "run_length",
    "WP-06",
    "The run is too short to see any season twice in full",
    "480 days hold one full year and part of a second, so last year's lesson can be tested once at most.",
    "S F D",
    "Season methods cannot be tested on a repeat",
    "Run at least two full years for season tests.",
    "A2 S-7 R-run-length UNAUDITED-5",
    "A2:S-7",
    notes="The WP-06 brief does name it.",
)

# --- WP-07 Sizes ---------------------------------------------------------------------------

add(
    "half_sizes",
    "WP-07",
    "Shoes come in seven whole sizes, with no half sizes, widths or separate runs",
    "A style has at most seven shoe sizes, 6 to 12, so stock is spread over far fewer boxes than in a real shop and each one sells much more often.",
    "D R S K F",
    "Makes size-level demand far easier to forecast and broken runs far rarer",
    "Give shoes half sizes, some widths, and separate men's, women's and children's runs.",
    "A1 CUST-003 CUST-017 A2 F-1 R-003 R-100 N-4 Q-03 Q-B1 Q-B2 A3 S-10 D-20 P2-5 Q-SHOP-5 Q-SHOP-6 Q-CUST-6",
    "A2:F-1 A2:N-4 A2:R-100",
    notes="Agent 2 ranks it P0. Agent 3 ranks the same change P2-5.",
)
add(
    "size_curve",
    "WP-07",
    "In many shops every size is equally wanted, or two far-apart sizes are",
    "A third of shops have a flat size mix and a third have two separate peaks, and one mix covers every style in the shop.",
    "D R S K F",
    "Hides the ordinary problem of selling out of middle sizes and keeping the end sizes",
    "Use one bell-shaped mix per run, moved a little by shop.",
    "A1 SHOP-008 A2 R-101 R-141 R-142 R-261 REV-01 Q-B3 A3 S-09",
    "A2:REV-01 A1:SHOP-008",
)

# --- WP-08 Suppliers who offer -------------------------------------------------------------

add(
    "size_by_size",
    "WP-08",
    "New styles are bought one size at a time, not as size runs",
    "Almost every purchase can be any quantity of any size. Mixed cartons exist and are hardly ever taken.",
    "S R K O",
    "Hides the cost of being forced to buy sizes that will not sell",
    "Sell pre-season goods as size runs, and allow single sizes only for refills of lines a brand keeps in stock.",
    "A1 SUP-005 SUP-007 A2 R-167 V-012 A3 I-08 P1-3 EASY-3 TASK-3 VIEW-02-2 Q-05",
    "A1:SUP-005 A3:I-08",
    notes="Contradiction: Agent 2 marks size packs as present, while Agent 1 and Agent 3 show they are almost never used in practice.",
)
add(
    "order_cost",
    "WP-08",
    "Placing an order costs nothing and freight is a flat share",
    "A shop can write tiny orders every evening. Freight is a percentage of goods, so small orders are never dearer.",
    "R O P W",
    "Rewards ordering a little from everyone every day",
    "Charge a cost per order and a freight rate that falls with the size of the order.",
    "A1 FIN-010 A3 U-13 GAME-6 Q-SUPPLY-6",
    "A3:GAME-6 A1:FIN-010",
)
add(
    "order_header",
    "WP-08",
    "The order record has no header: it is one row per size",
    "Lines written to one brand on one evening share no order number, so an order cannot be told from its lines.",
    "T O R",
    "Makes one ordinary order look like hundreds of tiny ones",
    "Write a header with number, brand, dates and terms, and keep the lines under it.",
    "A3 CORR-5",
    "A3:CORR-5",
    sev="P1",
    why="Agent 3's P1-3 asks for it together with size runs.",
    notes="Contradiction: Agent 3 first reported 'hundreds of tiny orders' as the owner's behaviour and withdrew it. What is left is the record layout.",
)
add(
    "preseason",
    "WP-08",
    "Ordering a season early earns nothing",
    "Four brands in five take orders months ahead, and none gives a lower price, extra time to pay or free freight for it.",
    "S O P",
    "Removes the reason to commit early, and with it the trade-off",
    "Give some brands an early-order discount or later payment dates.",
    "A1 SUP-006 SUP-011 A2 F-8 R-161 Q-05 Q-E1 A3 VIEW-10-5 Q-SUPPLY-7",
    "A2:F-8 A1:SUP-006",
)
add(
    "early_pay",
    "WP-08",
    "Paying early or being a good account earns nothing",
    "There is no early-payment discount, and a supplier never treats a reliable shop better than another.",
    "P O",
    "Rewards paying as late as possible",
    "Add an early-payment discount at some brands, and better offers for accounts that pay well.",
    "A1 SUP-025 A2 R-168 R-217 R-266 V-031 V-033 Q-E2 A3 U-08 FREE-3 NOLOOP-10 VIEW-04-3 Q-SUPPLY-2",
    "A3:FREE-3 A2:R-217",
)
add(
    "no_offers",
    "WP-08",
    "Suppliers never make an offer",
    "There are no closeouts, bulk deals, deadlines or tied purchases. Two of the three offers on Jambo's roadmap cannot be posed.",
    "O S K P",
    "Offer advice cannot be tested at all",
    "Send offers with a price, a quantity, a deadline and sometimes a condition. Some must be bad.",
    "A1 PRC-007 SUP-031 A2 N-5 R-150 R-174 V-022 V-090 V-093 V-104 Q-E6 A3 U-12 P1-8 SCEN-08 TASK-6 VIEW-03-4 VIEW-10-1 Q-12",
    "A2:N-5 A3:SCEN-08 A3:TASK-6",
)
add(
    "rtv",
    "WP-08",
    "Old stock has one way out: an anonymous buyer at a fraction of cost",
    "No goods go back to the brand, none are swapped, and no brand gives markdown money.",
    "K M O P",
    "Makes dead stock look worse than it need be, and hides an option worth asking for",
    "Let some brands take goods back, swap them or give a credit, on terms.",
    "A1 OWN-032 OWN-035 A2 R-175 Q-E5 A3 I-05 P2-11 CANNOT-4 VIEW-01-4",
    "A3:I-05 A1:OWN-032",
)
add(
    "price_floors",
    "WP-08",
    "No brand limits how far a shop may discount",
    "Every item can be marked down at any time to any price.",
    "M O",
    "Recommends markdowns a real shop is not allowed to make",
    "Give some brands a lowest price or a start date for discounts.",
    "A2 R-171 U-05 P-08 Q-06 Q-E3 A3 VIEW-01-5",
    "A2:R-171",
)
add(
    "scarcity",
    "WP-08",
    "A hit is no scarcer at the brand than a dud",
    "What a supplier has in stock never depends on what shops want. The rule that would change this (`seasonal_sells_out`) is built and switched off.",
    "S R O F",
    "Makes chasing a hit look easy and buying deep up front look unnecessary",
    "Switch the rule on after a check, and ration the hottest styles among accounts.",
    "A1 SUP-018 SUP-022 SUP-024 OFF-003 OWN-022 A2 R-107 R-263 U-04 Q-E9 A3 U-06 VIEW-10-3",
    "A1:SUP-024 A1:OFF-003",
)
add(
    "accounts_alike",
    "WP-08",
    "A brand treats every shop the same",
    "A small late payer and a large account get the same goods, dates and service, and those who booked first are not served first.",
    "O S R",
    "Overstates what a small shop can get",
    "Let the size and history of the account set priority, minimums and terms.",
    "A1 SUP-001 A2 R-124 R-162 V-092 V-094 V-100 V-105 V-011 V-010 A3 U-02 P2-10 VIEW-11-2 VIEW-02-1 Q-SUPPLY-5",
    "A3:U-02 A2:R-124",
)
add(
    "brand_drop",
    "WP-08",
    "A brand cannot drop the shop, and the shop cannot drop a brand",
    "No brand closes a small account, sells direct next door or is walked away from.",
    "O S R",
    "Hides the largest supply risk a small shop has",
    "Let a brand close or shrink an account, with notice, and let an owner leave one.",
    "A2 R-028 R-125 P-20 V-036 Q-E7 A3 VIEW-10-2 IRRATIONAL-4",
    "A2:R-125",
)

# --- WP-09 Cash like a person --------------------------------------------------------------

add(
    "sales_tax",
    "WP-09",
    "The bank holds no money that belongs to somebody else",
    "There is no sales tax or payroll tax, so the balance overstates what the shop can spend and no tax day empties it.",
    "P R",
    "Overstates the cash free for buying",
    "Collect sales tax in the till and pay it on the local dates.",
    "A1 FIN-001 A2 N-11 R-218 U-11 P-11 V-025 V-115 Q-H1 A3 CANNOT-11 VIEW-03-3 VIEW-12-2",
    "A2:N-11 A3:VIEW-12-2",
)
add(
    "overheads",
    "WP-09",
    "Ordinary overheads and surprise bills are missing",
    "Insurance, utilities, software, accountant and repairs are never paid, and no unexpected bill arrives.",
    "P",
    "Overstates profit and hides the bill that starts a crisis",
    "Add a monthly overhead and rare one-off bills.",
    "A1 FIN-033 A2 R-222 A3 M-03 FORGOT-8 VIEW-12-4 P3-5 PREDICT-06 Q-13",
    "A3:VIEW-12-4 A1:FIN-033",
)
add(
    "pay_choice",
    "WP-09",
    "Bills are paid in full and in a fixed order, never by choice",
    "The owner cannot pay part of a bill, choose which supplier to pay first, or call to agree a date.",
    "P O W",
    "Payment-priority advice has nothing to choose from",
    "Let the owner choose whom to pay and how much, with different consequences by supplier.",
    "A1 FIN-012 OFF-006 A2 R-216 S-10 V-005 Q-E10 A3 M-04 P1-7 TASK-9 GAME-8 RULE-4 VIEW-01-9 VIEW-03-1 IRRATIONAL-8 Q-08",
    "A3:TASK-9 A2:S-10",
)
add(
    "credit_line",
    "WP-09",
    "The credit line is built and switched off, and an overdrawn bank has no consequence",
    "No shop can use a card or bank line, and a balance below zero passes without a fee or a call.",
    "P",
    "Hides the most common way through a tight month and its cost",
    "Switch on a line with a limit and interest, and charge for an overdraft.",
    "A1 FIN-003 FIN-032 CASE-NO-12 A2 R-215 V-024 Q-H2 A3 VIEW-03-2",
    "A1:FIN-032 A1:CASE-NO-12",
)
add(
    "card_money",
    "WP-09",
    "Card money is in the bank at the moment of the sale, and there is no cash drawer",
    "Every sale is paid the same way, at once. No tender, no till difference, no two-day wait.",
    "P C T",
    "Overstates cash at the weekend and leaves cash errors out of the data",
    "Record how each sale was paid, and pay card money one to three days later.",
    "A1 FIN-009 A2 R-067 R-093 R-219 V-071 A3 M-09 M-10 VIEW-08-3 P3-3",
    "A3:M-10 A2:R-219",
)
add(
    "gift_cards",
    "WP-09",
    "There are no gift cards or store credit",
    "Money taken for goods not yet given does not exist.",
    "P C T",
    "Misses a debt that looks like income",
    "Add gift cards sold in December and used later, and store credit for some returns.",
    "A2 R-220 V-074 V-076",
    "A2:R-220",
)
add(
    "supplier_credit_bite",
    "WP-09",
    "Supplier credit limits almost never bite",
    "Switching supplier credit off changes gross margin by 0.1% and units by 0.2%.",
    "P O R",
    "Makes late payment look harmless",
    "Recheck in shops in trouble, and make a hold matter for the brands that sell.",
    "A1 SUP-029 SUP-030 A2 V-021 A3 U-09 PAIR-02 UNK-6 LOOP-4 VIEW-11-3 Q-SUPPLY-4",
    "A3:PAIR-02",
    notes="Agent 2 marks supplier credit as present and good (A2:R-169, in VE-supplier-credit). Agent 3 finds no measurable effect. Its twelve paired shops all survived, so shops in trouble were not tested.",
)

# --- WP-10 Customers who come back ---------------------------------------------------------

add(
    "no_regulars",
    "WP-10",
    "No customer is a person who comes back",
    "Every visit is anonymous and new. The one shop that answered said half of its customers are repeat customers.",
    "D S F",
    "Removes the most forecastable demand a shop has",
    "Give each shop a set of regulars who replace shoes on a cycle and know their size.",
    "A1 CUST-001 A2 F-5 N-10 R-036 R-081 R-281 P-02 V-001 V-008 V-120 Q-08 Q-G1 A3 D-16 VIEW-01-2 VIEW-13-4 ANSWER-3 Q-14",
    "A2:N-10 A3:ANSWER-3",
)
add(
    "good_service",
    "WP-10",
    "Serving people well brings nobody back",
    "A let-down can keep people away for a while. A good visit has no effect, so no shop can grow through its own doing.",
    "D R S W",
    "Understates the value of fewer missed sales",
    "Let good visits raise later visits, for the shop's regulars first.",
    "A1 CUST-020 TRAF-006 ENV-012 A2 R-091 R-092 R-267 V-014 V-131 V-135 Q-G3 A3 F-7 D-09 D-17 P2-1 GROWTH-1 GROWTH-2 GROWTH-3 GROWTH-4 NOLOOP-01 DISPUTE-12 CANNOT-3 FREE-4 PILE-6 VIEW-04-1 VIEW-14-2 VIEW-14-4 ANSWER-4 LOOP-2 PAIR-09 Q-CUST-10",
    "A3:F-7 A3:PAIR-09 A3:GROWTH-3 A3:GROWTH-4",
    notes="Agent 2 marks let-down customers (A2:R-092) as present. What is missing is the upward half.",
)
add(
    "hot_product",
    "WP-10",
    "A shoe everyone wants brings nobody new through the door",
    "The number of visitors who ask does not depend on what is in fashion or in the shop. A hit only takes sales from other shoes.",
    "D S R F",
    "Understates the reward for having the hit in stock",
    "Let a wanted product add visitors, who may buy something else.",
    "A1 DEM-014 A3 D-10 P2-2 SCEN-04 NOLOOP-02 Q-02",
    "A3:SCEN-04 A3:D-10",
)
add(
    "special_orders",
    "WP-10",
    "The shop never orders a pair in for a customer",
    "Some shoppers come back or leave a name, but there are no special orders, deposits, holds or layaways.",
    "D R P",
    "Overstates the sales lost to a missing size",
    "Let staff offer to order in, with a deposit, a wait and a thinner margin.",
    "A1 CUST-022 A2 R-070 R-084 U-02 P-09 V-055 V-064 V-122 Q-G5 A3 D-21 P2-7 VIEW-01-8 VIEW-06-4 Q-CUST-7",
    "A2:R-084 A3:D-21",
)
add(
    "return_rate",
    "WP-10",
    "Return rates look like a web shop's",
    "Shops return up to 40% of what they sell, with one rate for every product and season.",
    "D P K F",
    "Understates net sales and adds noise to demand",
    "Set the rate from retailers' answers, by kind of product.",
    "A1 CUST-014 CUST-023 CASE-NO-10 CASE-SHOP-E A2 R-089 REV-05 Q-G2 A3 D-25 P1-11 RARE-4 INDEP-09 DISPUTE-10 Q-03",
    "A1:CASE-NO-10 A2:REV-05",
)
add(
    "return_policy",
    "WP-10",
    "The shop has no return policy and gives a full refund for anything",
    "Worn or damaged goods are refunded in full up to 120 days later. Nobody refuses, gives store credit or tightens the rule.",
    "P C",
    "Overstates the cost of returns and leaves return fraud out",
    "Give each shop a policy with a time limit and a condition, and record the condition.",
    "A1 RUN-012 CUST-024 CUST-025 CUST-026 A2 R-069 P-10 U-24 V-133 V-146 A3 D-27 SCEN-10 FREE-7 RULE-5 VIEW-14-3 VIEW-15-3",
    "A3:SCEN-10 A1:CUST-025",
    notes="The audits give different shares of returned goods that cannot be sold: about 10% (Agent 2's reading), about a quarter (Agent 1's register), 28% measured in Agent 3's baseline.",
)
add(
    "wild_days",
    "WP-10",
    "Some days bring many times the usual crowd for no reason",
    "Visitors swing up to thirtyfold from one day to the next, and the biggest days outside December have no cause in the data.",
    "D W F",
    "Adds noise no method could predict and hides real causes",
    "Give big days a cause that is recorded, or cap them.",
    "A1 TRAF-003 ENV-007 CASE-NO-1 CASE-MISS-2 A3 D-02 D-08 P1-10 UNK-3 PREDICT-07 DISPUTE-09 YEARDAY-3 CASE-ALL-5 Q-CUST-1 Q-CUST-2",
    "A1:CASE-NO-1 A3:DISPUTE-09",
)
add(
    "local_events",
    "WP-10",
    "No local event exists or can be known ahead",
    "There is no street fair, home game or parade, and nothing outside the shop has a name.",
    "D W S",
    "Removes days an owner plans stock and staff around",
    "Add named local dates, some known months ahead.",
    "A1 ENV-017 A2 R-109 A3 E-04 OUTSIDE-8 Q-WORLD-4",
    "A3:E-04 A2:R-109",
)

# --- WP-11 Messy records -------------------------------------------------------------------

add(
    "clean_catalogue",
    "WP-11",
    "The product list is perfect and permanent",
    "No product has two codes, a re-used code, a misspelt brand or a missing cost.",
    "T C F O",
    "Data work looks finished when it has not begun",
    "Add duplicate, re-used and renamed codes, and supplier names that differ from the shop's.",
    "A1 OBS-005 A2 R-242 Q-I5 A3 R-06 CLEAN-4 Q-DATA-1",
    "A3:R-06 A2:R-242",
)
add(
    "till_mess",
    "WP-11",
    "No sale is ever lost, rung twice or rung as 'miscellaneous'",
    "Every sale and every return reaches the records, linked to its item and its first sale. Even swaps are always recorded.",
    "C T F",
    "Understates how far sales records are from what was sold",
    "Add a miscellaneous key, missing and duplicate sales, unlinked returns and unrecorded swaps.",
    "A1 RUN-014 REC-006 REC-007 REC-017 A2 R-241 R-243 R-new U-12 V-062 V-070 V-073 Q-I4 Q-I6 A3 R-02 R-03 R-07 CLEAN-5 CANNOT-7 FORGOT-9 P1-6 VIEW-07-2 VIEW-07-3 VIEW-08-1 VIEW-08-2 Q-DATA-2 Q-DATA-5",
    "A3:CLEAN-5 A2:R-241",
)
add(
    "stock_history",
    "WP-11",
    "The data holds a perfect stock level for every size on every day",
    "Most real systems keep only today's number. The simulator's owner and any model can look back at days in stock.",
    "R F D",
    "Hands over an input that a real shop may not have: without it, units fall 5.6% to 8.3%",
    "Offer the data with today's figure only, and rebuild the past from sales and receipts.",
    "A1 OBS-003 A3 R-08 CLEAN-6 EASY-1 EASY-2 INFO-2 PAIR-10 Q-DATA-3 Q-FOUNDER-2",
    "A3:PAIR-10 A3:R-08",
)
add(
    "full_systems",
    "WP-11",
    "Every shop has a complete, unchanged system from the first day",
    "Purchase orders, receipts, bills, books and bank are all recorded and linked. No shop works on paper or changes system.",
    "T F O P",
    "Results apply only to the best-equipped shops",
    "Draw a level of record keeping per shop, from sales only to everything, and let some change system during the run.",
    "A1 OBS-006 OBS-007 A2 N-8 R-240 R-245 Q-I1 A3 R-09 CLEAN-7 Q-DATA-4 Q-DATA-6 Q-FOUNDER-3",
    "A2:N-8 A3:R-09",
)
add(
    "records_exact",
    "WP-11",
    "Every record has the right time, is never edited and always adds up",
    "Sales lines carry nothing about who sold or how, stock adjustments carry no reason, and the tables always reconcile.",
    "T C F",
    "Software built on it is not ready for records that disagree",
    "Add late and edited records, missing fields and totals that do not match.",
    "A1 OBS-002 OBS-004 OBS-008 OBS-015 OBS-016",
    "A1:OBS-015 A1:OBS-002",
)

# --- WP-12 Evaluation ----------------------------------------------------------------------

add(
    "owner_skill",
    "WP-12",
    "Nobody has checked how good the simulated owner is",
    "Every score is a comparison with an invented owner. The share of first choices the owner misses has no real figure beside it, and a plain weeks-of-stock rule matches or beats the owner.",
    "R S F D",
    "Makes any improvement look larger or smaller by an unknown amount",
    "Calibrate the owner against retailers' answers and always show simple rules beside the owner.",
    "A1 CAT-005 CAT-006 CAT-007 CAT-008 OWN-024 A2 N-1 R-083 R-191 REV-10 V-013 Q-01 Q-02 Q-A1 Q-A2 Q-A3 A3 RISK-1 X-44 PAIR-13 PAIR-14 GAME-4 ANSWER-7",
    "A2:N-1 A3:RISK-1 A3:PAIR-13",
)
add(
    "owner_info",
    "WP-12",
    "The owner's ordering rule uses facts a real owner does not have",
    "It allows for the days each size was out of stock and works from exact figures and a formula.",
    "R F",
    "Makes the comparison owner stronger than a real one in this respect",
    "Offer an owner who works from memory and today's stock figure, and compare with both.",
    "A1 OWN-004 OWN-006 A2 U-25 Q-A5 A3 O-03 O-04 Q-OWNER-1",
    "A2:U-25 A3:O-03",
    notes="Agent 3's paired run (A3:PAIR-10) puts the value of this knowledge at 4.4% to 9.1% of gross margin.",
)
add(
    "advice_exact",
    "WP-12",
    "Advice is carried out exactly and at once",
    "A policy replaces the owner. No recommendation is refused, changed, late or half done.",
    "W R M P",
    "Overstates what advice is worth",
    "Evaluate with partial adoption: some advice ignored, some changed, some late.",
    "A2 N-2 U-20 P-19 Q-10 Q-J1 Q-J2 Q-J3 A3 VIEW-05-1 IRRATIONAL-9 CANNOT-6",
    "A2:N-2 A3:CANNOT-6",
)
add(
    "policy_scope",
    "WP-12",
    "Only the refill rule can be swapped for a model's",
    "Markdowns, season orders, payments, offers and staffing cannot be handed to another policy, so most of the nine jobs cannot be tested.",
    "R M S P O W",
    "Results say nothing about the other jobs",
    "Add a policy hook for each kind of decision, starting with markdowns and season orders.",
    "A1 CASE-MISS-3 A3 V-05 RISK-2 Q-FOUNDER-5",
    "A3:V-05",
    sev="P1",
    why="Agent 3 calls three of the nine jobs 'not posed', and most cannot be handed to a policy. No audit gives a P number.",
)
add(
    "lost_value",
    "WP-12",
    "A lost sale is valued at the full list price of the first choice",
    "Many sales are discounted and many are returned, so a missed sale is worth less than its list price.",
    "R F",
    "Overstates the gain from filling gaps",
    "Value a missed sale at expected net margin after discounts and returns.",
    "A3 V-02 SCORE-1",
    "A3:SCORE-1",
)
add(
    "dead_def",
    "WP-12",
    "Dead stock means any item with no sale in 90 days",
    "The count takes in off-season goods and new arrivals and is not a loss anyone took.",
    "K M F",
    "Can flag stock that is only out of season",
    "Judge against the item's season and expected sales, and report a loss when it is taken.",
    "A3 V-03 SCORE-2",
    "A3:V-03 A3:SCORE-2",
)
add(
    "same_people",
    "WP-12",
    "Policies can be compared only when the same people set out for the shop",
    "The check needs identical visitors, so a policy that changes who comes cannot be scored fairly.",
    "D R M W F",
    "Hides any benefit that works through more visits",
    "Compare by shop over several seeds when a policy may change footfall.",
    "A3 V-04 SCORE-4",
    "A3:SCORE-4",
    notes="This starts to matter once WP-10 makes good service bring people back.",
)
add(
    "leak_depth",
    "WP-12",
    "How deep a style was stocked on day one gives away how much it is wanted",
    "Opening stock leans toward the styles that are truly more wanted, so a model can read hidden appeal from it.",
    "D F S",
    "Flatters any model that sees opening stock",
    "Test for the leak and hide or blur the opening depth, or start with a real sales history.",
    "A3 S-17 INFO-1 PAIR-04",
    "A3:INFO-1 A3:PAIR-04",
    notes="Agent 3 measured a correlation of 0.375 between opening depth and appeal.",
)
add(
    "closed_out",
    "WP-12",
    "Shops that close under one policy may be left out of the score",
    "The scoring tool's header says such shops are left out of the money of all policies. Nobody has tested what that does.",
    "P R",
    "May hide the worst result a policy can have",
    "Count a closure as an outcome of its own.",
    "A3 UNK-7",
    "A3:UNK-7",
    code="decision_table.py (its header, as A3:UNK-7 quotes it)",
)

# --- No work package -----------------------------------------------------------------------

add(
    "choose_styles",
    "none",
    "The owner never chooses which styles to buy",
    "Every style in a collection comes, in every colour, sight unseen. Slow ones are dropped by count, not by judgement.",
    "S O K",
    "Purchasing advice can only be about how many, never about what",
    "Offer more styles than the shop can take, and let a policy pick within a budget.",
    "A1 OWN-016 OWN-017 OWN-031 CASE-REC-8 A3 I-06",
    "A1:CASE-REC-8 A3:TASK-3",
    sev="P1",
    why="Agent 3 says the seasonal purchasing task is 'not posed' without it, which is its own test for P1. No audit gives it a P number.",
    ask="How do you decide which new styles to take, and how many of those you are shown do you turn down?",
)
add(
    "no_budget",
    "none",
    "There is no buying budget or plan for the season",
    "Tonight's cash and the suppliers' credit are the only limits. Season orders need no money down and no plan of what will be left.",
    "S P K",
    "Hides overbuying, the usual way a season goes wrong",
    "Give the owner a season budget from last year's sales, and let a policy set another.",
    "A1 OWN-014 OWN-023",
    "A1:OWN-023 A1:CASE-REC-8",
    ask="Do you set a buying budget for a season? From what, and how often do you go over it?",
)
add(
    "sale_draws",
    "none",
    "A sale brings nobody in off the street",
    "A discount can make more of today's visitors buy. It never adds a visitor, and every visitor knows every discount from the first minute.",
    "M D P",
    "Understates what a sale can do, which adds to 'never discount'",
    "Let an announced sale add visitors for a few days, then fade, and take some from later weeks.",
    "A1 CUST-005 CUST-009 FIN-023 A2 V-125 A3 D-14 NOLOOP-03",
    "A1:CUST-005 A3:D-14",
)
add(
    "random_offers",
    "none",
    "Short offers land on random items and random weeks",
    "The offer rule does not look at stock or the calendar. It has put an empty item on offer five times and the whole shop at 26% off in the two weeks before Christmas.",
    "M K P",
    "Makes promotions look worse than an owner's would",
    "Tie offers to slow stock and quiet weeks, and never to an empty shelf.",
    "A1 OWN-030 CASE-NO-4 CASE-NO-5 CASE-REC-9 A2 R-194 A3 O-09 Q-OWNER-4",
    "A1:CASE-REC-9 A1:CASE-REC-4",
)
add(
    "permanent_sale",
    "none",
    "In some shops a sale price is the normal price",
    "64 in 100 pairs sold at a cut price in one shop and 39 in 100 in another. Agent 3 found 63% in a third.",
    "M F",
    "Blurs the difference between full-price and marked-down demand",
    "Check the share sold at full price against the retail range after the markdown rules change.",
    "A1 CASE-NO-15 A3 CASE-store-30",
    "A1:CASE-NO-15 A3:CASE-store-30",
)
add(
    "price_bands",
    "none",
    "Cost and price are spread evenly, with a markup drawn for each style",
    "No brand sets the starting price, and price does not gather round the points real shops sell at.",
    "M O D",
    "Gives odd price ladders and margins",
    "Draw a suggested retail price from the brand and a price point, then the cost from it.",
    "A1 PRC-001 PRC-002 A2 R-190 Q-F5 A3 S-14 S-15 Q-SHOP-7",
    "A3:S-14 A2:R-190",
)
add(
    "no_history",
    "none",
    "A shop has no past on day one",
    "The run begins with stock and wrong records but no earlier sales. The first 90 days are not scored, and the owner starts with a given opinion instead of last year's figures.",
    "S F R D",
    "Season advice has no last year to learn from",
    "Run each shop for a year before the scored period and hand over that history.",
    "A1 SHOP-011 DEM-018 RUN-018 A3 S-16 T-01",
    "A3:S-16 A1:SHOP-011",
)
add(
    "one_trade",
    "none",
    "A shop sells only shoes or only clothes, with no socks, insoles or bags",
    "The trade is a coin toss per shop. Add-on goods with good margins do not exist, and a second item is rare.",
    "D O P",
    "Leaves out the best-margin sales and every basket question",
    "Add a small range of add-on goods that sell beside the main item.",
    "A1 SHOP-001 CUST-016 A2 S-4 REV-08 Q-B4 A3 S-01 P2-6 VIEW-06-2 Q-SHOP-4 Q-CUST-8",
    "A2:S-4 A3:S-01",
)
add(
    "fixed_hours",
    "none",
    "Opening hours are the same every day of the year",
    "One opening and one closing hour, Sundays and Christmas week included.",
    "W D",
    "Leaves the Schedule page a flat day to fill",
    "Give hours by weekday and season.",
    "A1 SHOP-004 A2 R-060 REV-07 U-14 Q-C5 A3 S-04 Q-SHOP-8",
    "A2:REV-07",
)
add(
    "week_shape",
    "none",
    "In four shops in ten the weekend is quieter than midweek",
    "Each shop draws whether its weekends are quieter, busier or equal, with no link to the kind of shop or place.",
    "W D F",
    "Gives a staffing tool the wrong busy days",
    "Make Saturday the strongest day in most shops, by kind of place.",
    "A1 SHOP-007 TRAF-004 TRAF-005 ENV-011 A2 R-061 REV-04 Q-C4 A3 D-03 D-04 X-02",
    "A2:REV-04 A1:SHOP-007",
    notes="53 of the 128 audited shops have quieter weekends, 67 busier and 8 equal (Agent 1). Agent 1 also records that the founders were shown this and decided that it stays as it is, so changing it reopens a founder decision.",
)
add(
    "closed_days",
    "none",
    "Closed days and holidays are dice",
    "Each shop decides once which of seven holidays it shuts for, and may be shut without notice on up to 2% of days.",
    "W D",
    "Closures carry no reason a schedule could plan for",
    "Give closures a cause: weather, illness, stocktaking, a local date.",
    "A1 ENV-003 ENV-004 ENV-006 A3 REASON-3 X-03 X-04",
    "A3:REASON-3",
)
add(
    "sells_constant",
    "none",
    "Rent and wages are tuned to a constant measured on the simulator itself",
    "`SELLS = 0.62` in `world/costs_of_sales.py` says what share of demand a usual shop of this world sells. It comes from the simulator's own outcome, so it goes out of date whenever a rule changes how much shops sell.",
    "P F T",
    "Every rebuilt mechanism will quietly make shops look richer or poorer",
    "Measure it again after each work package, or set rent and wages without it.",
    "A3 M-12 INFO-3",
    "A3:M-12 A3:INFO-3",
    sev="P1",
    why="No audit gives a P number. Raised because every work package that changes sales makes this constant wrong.",
    code="world/costs_of_sales.py (SELLS)",
)
add(
    "always_found",
    "none",
    "A pair that is in the shop is always found",
    "Staff look on the shelf and never miss a pair, even one in the wrong box or missing from the record, so a misplaced shoe never costs a sale.",
    "C R D W",
    "Makes misplaced stock and wrong records harmless",
    "Give each search a chance of failing, higher when the pair is misplaced or the shop is busy.",
    "A1 RUN-015 REC-008 A2 R-065 R-111 V-054 V-060 A3 R-04 VIEW-07-1 RULE-2",
    "A1:RUN-015 A3:VIEW-07-1",
    notes="Contradiction: Agent 2 marks R-111 present and says a wrong box or record does lose sales here. Agent 1 (REC-015, RUN-015) says staff look on the shelf, so a till that says none never loses a sale. The WP-05 brief lets a better seller find a pair more often, which touches this without covering it.",
)
add(
    "not_for_sale",
    "none",
    "Everything in the building is for sale",
    "No display pair, held pair, faulty pair or unopened box is ever in the count and off sale.",
    "R C D",
    "Overstates usable stock",
    "Mark some units as on display, on hold, faulty or in transit.",
    "A1 RUN-013 A2 R-064 S-3 U-03 V-084 A3 CANNOT-2",
    "A2:S-3 A3:CANNOT-2",
)
add(
    "no_learning",
    "none",
    "Owners never learn, tire or have an off day",
    "Rules and habits are fixed for the run. One person makes every decision, with the same noise every week.",
    "W R F",
    "Makes the comparison owner too easy to predict",
    "Let a few habits move after a bad result, and let effort vary by week.",
    "A1 OWN-001 CASE-MISS-4 A2 R-032 R-283 P-04 REV-11 V-029 V-040 Q-A6 A3 O-10 T-02 P2-9 REASON-5 RULE-6 NOLOOP-08 Q-OWNER-5 LOOP-8",
    "A3:O-10 A2:REV-11",
)
add(
    "missing_dates",
    "none",
    "Several dates of the trade's year are missing",
    "Five trading seasons exist. Tax-refund weeks, paydays, Mother's Day, prom, sales-tax holidays and others do not, and one shop in five does not feel a given season.",
    "D S W F",
    "Leaves out peaks an owner plans for",
    "Add the missing dates by kind of product and region.",
    "A1 ENV-008 ENV-009 A2 R-104 R-122 R-129 S-1 Q-C3 A3 D-06 Q-CUST-3",
    "A2:S-1 A2:R-104",
)
add(
    "few_new_styles",
    "none",
    "Some shops never get a new style",
    "Four of the ten case-study stores had no new style, or almost none, in 16 months.",
    "S D K",
    "Shows a range that no shopper would return to",
    "Give every shop new styles each season. Only the amount should vary.",
    "A3 CASE-store-0 CASE-store-10",
    "A3:CASE-ALL-3",
)
add(
    "appeal",
    "none",
    "How wanted a style is has nothing to do with its brand, price or colour",
    "Appeal is one fixed draw per style and colour. Two colours of a style are strangers, and black is no more wanted than pink.",
    "D S F",
    "Nothing about a new style can be learned from similar ones",
    "Let brand, price, colour and kind each explain part of the appeal.",
    "A1 DEM-002 DEM-004 CAT-003 A3 D-28 PREDICT-03",
    "A1:DEM-004 A1:DEM-002",
)
add(
    "life_stories",
    "none",
    "Every item follows one of four smooth life stories, and no model is ever replaced by its next version",
    "Basics never age, fads halve again and again, and a new item is wanted in full from its first minute. The 14 never becomes the 15.",
    "D S K M F",
    "Leaves out the yearly event that turns good stock into old stock",
    "Add a new version that replaces the old one on a date, with notice from the brand.",
    "A1 DEM-005 DEM-006 DEM-007 DEM-016 DEM-017 A2 R-106 U-07 V-121 Q-C6 A3 D-29 Q-CUST-9",
    "A2:R-106 A1:DEM-017",
)
add(
    "trends",
    "none",
    "Fashion trends last a few weeks and exist in half the shops",
    "A trend lifts one group of styles for 7 to 42 days in one time zone and has no source.",
    "D S F",
    "Trends end before an order could arrive",
    "Let trends last months, start outside the shop and show up at the brands.",
    "A1 DEM-011 A2 R-108 A3 D-31",
    "A3:D-31 A1:DEM-011",
)
add(
    "range_one_way",
    "none",
    "What people want ignores what is on the shelf",
    "A wider range pulls in more buyers and never fewer when it shrinks, and a shopper keeps asking for shoes the shop does not have.",
    "D R K",
    "Half-empty shelves cost less than they should",
    "Let a thin or broken range lower the share who ask.",
    "A1 RUN-019 CUST-019 DEM-013 A3 D-11 LOOP-7 OUTDATED-1",
    "A1:RUN-019 A3:D-11",
)
add(
    "size_gaps",
    "none",
    "Which sizes a shop leaves out is random, and an end size is never allowed to run out",
    "Missing sizes are drawn per style, and any size that has ever sold is refilled to at least one pair.",
    "R K",
    "Keeps slow end sizes alive for ever",
    "Leave out end sizes first, and let owners stop refilling them.",
    "A1 CAT-004 OWN-011 A2 R-031 A3 S-11",
    "A1:OWN-011 A1:CAT-004",
)
add(
    "no_rep",
    "none",
    "There is no sales rep and no trade show",
    "Nobody shows a line, suggests an order, warns that a style is running out, does a favour or has a target to hit.",
    "S O W",
    "Leaves out how most small shops really buy",
    "Model the rep as the source of offers, suggested orders and early news.",
    "A2 R-170 U-08 V-003 V-091 V-095 V-097 V-096 Q-E4 A3 FORGOT-5 VIEW-01-1 VIEW-10-4",
    "A2:R-170 A3:FORGOT-5",
)
add(
    "supplier_kinds",
    "none",
    "A supplier's size has nothing to do with its minimums, terms or lead times",
    "The three kinds of brand differ only in how well they deliver. Lead time, one fixed wait of 3 to 45 days, and the rest are drawn apart from the kind.",
    "O S R P",
    "Gives brands no retailer would recognise",
    "Draw lead time, minimum, terms and reliability together by kind of brand and by order type.",
    "A1 SUP-002 SUP-004 SUP-008 SUP-009 SUP-010 A3 U-03 U-07 PREDICT-04 X-31",
    "A3:U-03 A1:SUP-004",
)
add(
    "silent_supplier",
    "none",
    "A late supplier says nothing and the owner's only answer is a fixed cancelling clock",
    "Nobody calls. Owners cancel on a set day, often just before the goods land, and then order them again: 3,285 of 3,447 cancelled pairs in one shop were on their way.",
    "R O S",
    "Punishes the owner with a mistake a phone call would prevent",
    "Let the shop ask, get a new date that is sometimes wrong, and then decide.",
    "A1 SUP-019 SUP-020 OWN-033 CASE-NO-3 CASE-REC-5 A3 O-14 SCEN-03 CORR-4",
    "A1:CASE-NO-3 A3:SCEN-03",
    notes="Contradiction inside Agent 3: it first reported that 1% of orders three weeks late were cancelled, then corrected it, because that counted only orders that arrived in the end.",
)
add(
    "wrong_goods",
    "none",
    "A brand never sends the wrong or faulty goods",
    "Boxes can be short. They never hold another colour, another style or a faulty pair waiting for a return label.",
    "C O",
    "Leaves out a common receiving problem",
    "Add wrong and faulty goods, with a claim and a credit.",
    "A2 V-085 A3 U-05 CANNOT-13 VIEW-09-2 Q-SUPPLY-3",
    "A3:CANNOT-13 A3:U-05",
)
add(
    "discontinued",
    "none",
    "Suppliers stop making shoes at random and tell nobody",
    "Up to 40% of a brand's line ends in a year with no notice, and 561 style-colours in 114 shops ended before day one, against the code's own comment.",
    "R S O",
    "Leaves the owner ordering goods that will never come",
    "Tie the end of a line to its season or next version, and announce it at most brands.",
    "A1 SUP-023 DISC-1",
    "A1:DISC-1 A1:SUP-023",
)
add(
    "closed_deliveries",
    "none",
    "Boxes are promised for and arrive on days the shop is shut",
    "The no-delivery rule knows weekends, not holidays or the shop's day off: 370 delivery lines in eight of nine shops.",
    "R T W",
    "Small error in when stock becomes sellable",
    "Skip holidays and the shop's closed day when a delivery is dated.",
    "A1 RUN-008 SUP-013 DISC-6",
    "A1:DISC-6",
)
add(
    "supply_shocks",
    "none",
    "Nothing ever holds up many brands at once",
    "Each brand is late on its own dice and has its own bad fortnights. No port, factory or carrier problem is shared.",
    "S R O",
    "Understates the worst season a shop can have",
    "Add rare shared delays that hit many brands for weeks.",
    "A1 SUP-014 SUP-017 A3 U-04",
    "A3:U-04",
)
add(
    "brand_list",
    "none",
    "The list of brands never changes and every shoe has one source",
    "A shop keeps the same 1 to 60 suppliers for the whole run and never tries a new one or another source for the same shoe.",
    "O S R",
    "Leaves the owner with no answer to a bad supplier",
    "Let an owner add and drop brands each season.",
    "A1 PRC-004 SUP-003 OWN-034 CASE-NO-6 CASE-REC-4 A2 R-280 Q-E8 A3 U-01 Q-SUPPLY-1",
    "A1:SUP-003 A1:CASE-REC-4",
    ask="How many brands do you buy from? How many make half your sales? Did the list change last year?",
)
add(
    "rescue_mismatch",
    "none",
    "Rescues start in shops with plenty of money and do not match the problem",
    "One shop began a rescue with $421,026 in the bank and borrowed with $304,581. Steps come from a drawn list in a fixed order.",
    "P W M",
    "Shows owners taking steps no owner would take",
    "Start a rescue from weeks of cash left, and pick the step that fits the cause.",
    "A1 FIN-019 FIN-020 FIN-022 CASE-NO-7 A2 A3 O-15 M-08 Q-MONEY-3 Q-OWNER-8",
    "A1:CASE-SHOP-I A1:CASE-NO-7",
)
add(
    "take_home",
    "none",
    "Once or twice a year the owner takes home everything above a cushion",
    "The sweep is large and badly timed: $947,533 in one evening in one shop, and shops short of money within months of one.",
    "P",
    "Creates cash crises that come from a rule and not from trade",
    "Spread drawings over the year and link them to tax dates and coming orders.",
    "A1 FIN-018",
    "A1:FIN-018 A1:CASE-SHOP-I A1:CASE-NO-9",
)
add(
    "closure",
    "none",
    "A shop closes on a fixed day set by one unpaid bill, and the story stops",
    "No landlord calls, no goods are sold off, no debts are settled. One shop closed with more pairs than it opened with.",
    "P K M",
    "Leaves the cost of failure out of every result",
    "Let the end take weeks, with talks, a closing sale and a final count of what is owed.",
    "A1 RUN-016 FIN-015 FIN-031 CASE-NO-13 A2 R-008 V-028 A3 M-05 PILE-5 Q-MONEY-4",
    "A1:CASE-REC-6 A1:CASE-NO-13",
)
add(
    "winddown",
    "none",
    "No owner winds down or retires",
    "Real shops often close because the owner is tired and nobody takes over. Here a shop closes for lack of money or by a drawn choice.",
    "P S K",
    "Leaves out shops that buy less on purpose",
    "Give a few owners a planned end, with smaller orders before it.",
    "A2 R-034 R-286 U-18 V-009 A3 P3-7",
    "A2:R-034",
)
add(
    "books_exact",
    "none",
    "The owner's view of profit is exact and up to date",
    "The books are right every evening. Real books run about a month late, and old stock sits in them at cost.",
    "P W K",
    "Owners react to trouble sooner and more correctly than they could",
    "Delay the books, and let old stock stand at cost until it is cleared.",
    "A2 R-224 S-11 V-110 V-111 V-114 Q-H3 Q-H4 A3 VIEW-12-3",
    "A2:S-11 A3:VIEW-12-3",
)
add(
    "canada",
    "none",
    "Canada is the United States with another currency",
    "Holidays and Boxing week differ. Nothing else does: no sales tax of its own, and no exchange rate on goods bought from American brands.",
    "P S O",
    "Says nothing reliable about Canadian shops",
    "Add an exchange rate on bought goods and Canadian dates, taxes and freight.",
    "A1 SHOP-003 A2 S-8 A3 M-11 OUTSIDE-7 P3-2 Q-MONEY-5",
    "A2:S-8 A3:M-11",
)
add(
    "groups",
    "none",
    "Nobody shops with a family or a friend",
    "Visitors arrive alone and at independent moments, buy for themselves and in one size.",
    "D W",
    "Leaves out the back-to-school basket and gifts",
    "Let some visits be a group that wants several sizes.",
    "A1 TRAF-001 A2 R-086 Q-G6 A3 D-01 D-23 CANNOT-10 RULE-1",
    "A2:R-086 A3:CANNOT-10",
)
add(
    "exact_item",
    "none",
    "Every shopper arrives with one exact item in mind",
    "Nobody comes to browse, for a wedding or with a budget, and the first acceptable item ends the visit.",
    "D W F",
    "Turns every visit into a request a list could answer",
    "Give a visit a purpose and a budget, and let the shop's offer shape the choice.",
    "A1 RUN-009 CUST-004 CUST-030 A3 D-15",
    "A1:CUST-004 A3:D-15",
)
add(
    "no_marketing",
    "none",
    "The shop cannot advertise, except in trouble",
    "The only marketing is a rescue step that wins customers back, and half the time it does nothing.",
    "D P O",
    "Leaves out an ordinary lever and its cost",
    "Add a small spend that brings visitors for a while.",
    "A1 FIN-029 A3 X-21",
    "A1:FIN-029",
)
add(
    "competitors",
    "none",
    "No competitor exists, on the street or online",
    "Nobody opens nearby, undercuts a price or sells the same shoe on the brand's own site.",
    "D M O F",
    "Overstates how far demand depends on the shop alone",
    "Add rivals as events with a date and a size, and a reference price for well-known shoes.",
    "A2 R-011 R-085 R-127 R-195 V-124 V-134 Q-F4 Q-G4 A3 E-01 SCEN-05 P2-3 CANNOT-8 CANNOT-9 NOLOOP-09 VIEW-13-3 FORGOT-7 OUTSIDE-1 OUTSIDE-2 OUTSIDE-3 Q-WORLD-1",
    "A3:SCEN-05 A2:R-085",
)
add(
    "own_online",
    "none",
    "The shop has no website or other way of selling",
    "Every sale is over the counter. Stock shown online, web orders, repairs and events do not exist.",
    "D C R T",
    "Leaves out shops that sell from one stock in two places",
    "Add an optional web channel that draws on the same stock.",
    "A2 R-010 U-17 V-132",
    "A2:R-010",
)
add(
    "no_economy",
    "none",
    "Shops share no economy and almost no luck",
    "No downturn, local layoff or good year touches many shops. Two shops in one town have almost unrelated weeks.",
    "D F P",
    "Makes a group of shops look safer and more varied than it is",
    "Add a slow shared factor by country and region, with a few local shocks.",
    "A1 RUN-001 ENV-002 ENV-016 DEM-010 A2 R-121 R-126 U-19 A3 E-03 D-32 INDEP-04 OUTSIDE-5 OUTSIDE-6 Q-WORLD-3",
    "A3:INDEP-04 A3:E-03",
)
add(
    "lasting_loss",
    "none",
    "A street can lose its trade for good with no cause, and nothing good ever comes from outside",
    "Three shops in ten lose part of their footfall from one day to the next. No shop gains any.",
    "D P",
    "Adds failures nobody could learn from",
    "Give each loss a cause and a warning, and add gains.",
    "A1 ENV-014 CASE-NO-11 CASE-SHOP-H A2 R-128 S-12 A3 E-02 PAIR-08 Q-WORLD-2",
    "A1:CASE-NO-11 A2:S-12",
)
add(
    "same_product",
    "none",
    "The same shoe is never sold in two shops",
    "Product ids belong to one shop, so a hot shoe in one shop says nothing about the next.",
    "F D O",
    "Nothing can be learned across shops",
    "Give brands a shared catalogue. Decide first whether learning across shops is wanted.",
    "A1 DEM-020 A2 S-2 A3 S-13 P2-4 INDEP-10 CANNOT-14",
    "A2:S-2 A3:P2-4",
    notes="The founders' rule of 27 December 2026 says one store's data makes only that store's predictions, which lowers the need for this.",
)
add(
    "one_shop",
    "none",
    "An owner has exactly one shop",
    "There is no second location and no moving of stock between sisters.",
    "R P W",
    "Leaves out a common kind of owner",
    "Leave until a pilot owner has two shops.",
    "A1 RUN-002 A2 R-002 R-148 R-285 U-16 V-035 A3 VIEW-04-2",
    "A2:R-002",
)
add(
    "price_paid",
    "none",
    "The price paid is always the price on the tag",
    "Nobody asks for a discount, no staff member takes ten off, and a low price never lacks a reason.",
    "M C T",
    "Makes price data cleaner than any till's",
    "Let some sales be below the tag, with the reason often missing.",
    "A1 RUN-011 A2 N-12 R-050 R-087 R-248 V-072 Q-F3 A3 D-24 VIEW-06-3",
    "A2:N-12",
)
add(
    "theft",
    "none",
    "Theft is a small even drizzle over every item",
    "Each unit has the same daily chance of vanishing. Losses do not follow value, crowds, thin staffing or a person.",
    "C",
    "Loss advice has no pattern to find",
    "Make loss follow product, crowd and staffing, with a few episodes tied to one person.",
    "A1 REC-001 REC-002 REC-003 A2 R-049 R-145 R-146 V-140 V-141 V-142 V-143 V-145 A3 I-04 INDEP-03 RULE-3 P3-4 VIEW-15-1 VIEW-15-2",
    "A3:I-04 A2:R-146",
)
add(
    "prelaunch_stock",
    "none",
    "Goods that arrive before their on-sale day are missing from the daily stock table",
    "A size has no row until its on-sale day even when the pairs are in the building.",
    "T R C",
    "Stock on hand is understated before each launch",
    "Write a row from the day of receipt.",
    "A1 DISC-8",
    "A1:DISC-8",
    sev="P1",
    why="No audit gives a P number. It is a fault in the data and not a missing behaviour, so it is raised for an early fix.",
    notes="In one shop 9,579 pairs were in the building and not in the table, by Agent 1's case study E.",
)
add(
    "wrong_share",
    "none",
    "How wrong the records are does not match the founders' figure or the builders' paper",
    "Agent 1 measured 33 wrong records in 100 in a shop not counted for a year, the paper says 56, and the founders said 35 to 65.",
    "C R",
    "The size of the reconciliation problem is not settled",
    "Measure it again on more shops and seeds, then fix the paper or the rates.",
    "A1 REC-009 REC-010 REC-014 DISC-2 UNK-3 A2 R-143 Q-I2",
    "A1:DISC-2 A1:UNK-3",
    notes="Contradiction between the code's outcome, the builders' paper and the founders' answer. Agent 1 lists it as an open unknown.",
)
add(
    "trouble_links",
    "none",
    "Troubles never share a cause",
    "Slow sales, a late supplier and a gap in staff each roll their own dice, so a bad spell is only bad luck.",
    "P W R",
    "Understates how bad a bad quarter gets",
    "Let one event, such as an absence or a storm, cause several troubles.",
    "A3 T-03 SCEN-13 INDEP-11 Q-WORLD-5",
    "A3:SCEN-13 A3:INDEP-11",
)
add(
    "shop_a",
    "none",
    "The one real shop behind many numbers has not been confirmed as North American",
    "Several ranges rest on the answers of a single shop whose country is not recorded.",
    "R M C F",
    "Ranges may describe another market",
    "Confirm its country and kind, and mark every range that rests on it.",
    "A2 N-9",
    "A2:N-9",
    ask="In which country and what kind of place is the shop that answered the founders' questions?",
    notes="A question for the founders.",
)
add(
    "papers",
    "none",
    "Papers and comments disagree with the code",
    "Builders' papers say rules are off that are on, money settings are drawn and shown but do nothing, and some founder answers are quoted without a source.",
    "T",
    "Misleads the next person who reads the paper",
    "Correct the papers and drop the unused settings.",
    "A1 DISC-3 DISC-4 DISC-7 A3 OUTDATED-2 OUTDATED-3 OUTDATED-4 OUTDATED-5 OUTDATED-6 UNK-9",
    "A1:DISC-4 A1:DISC-7",
)
add(
    "dont_build",
    "none",
    "Details the audits advise against building",
    "Full lives for shoppers, minute-by-minute queues, street maps, tax law in detail, bonus schemes, own-label goods and more owner habits.",
    "T",
    "None",
    "Do not build. Kept so that nobody has to decide it again.",
    "A2 R-043 R-044 R-172 R-198 V-052 A3 UNNEEDED-1 UNNEEDED-2 UNNEEDED-3 UNNEEDED-4 UNNEEDED-5 UNNEEDED-6 UNNEEDED-7",
    "A3:UNNEEDED-1 A3:UNNEEDED-7",
    sev="P3",
    why="The audits advise not to build it.",
)
add(
    "tariffs",
    "none",
    "Tariffs do not depend on where goods are made",
    "Brands raise prices once or twice a year. A tariff that hits one country's goods on a date is not in the simulator.",
    "O S P",
    "Small",
    "Leave until a retailer raises it.",
    "A3 P3-6",
    "A3:P3-6",
)

# --- Working behaviour ---------------------------------------------------------------------

verified(
    "run-mechanics",
    "How a run moves through time",
    "One day at a time, a fixed order inside the day, and the same seed always gives the same world.",
    "T F",
    "A1 RUN-003 RUN-004 RUN-017 CUST-028 A3 T-04 T-05",
)
verified(
    "shop-scale",
    "How big a shop's range and sales are",
    "Floors and ceilings on sales, and a number of styles fixed by the size of the shop.",
    "F R",
    "A1 SHOP-006 SHOP-009 SHOP-010 CAT-001 CAT-002 A2 R-004 Q-B5 A3 X-01",
    notes="Agent 1 calls some of these bounds a judgement (High or Medium to check). The top of the range is a gap of its own: see the issue on shops up to $5 million.",
)
verified(
    "new-openings",
    "New shops start with few customers and grow",
    "A new shop starts with 30% to 100% of its eventual footfall. Others start in the middle of their life, with wrong records and part-paid loans.",
    "D P",
    "A1 ENV-015 A2 R-007 RIGHT-2 A3 S-18 X-42 VIEW-02-3",
)
verified(
    "calendar",
    "Weekly closing days and moved visits",
    "One shop in five shuts on the same weekday, and trading seasons partly move visitors from other weeks.",
    "W D",
    "A1 ENV-005 ENV-013 A3 S-05",
)
verified(
    "demand-generation",
    "How requests arise",
    "Most visitors do not buy, products take sales from each other, and demand is uneven and mostly zero at size level.",
    "D F",
    "A2 R-080 R-112 P-01 P-12 RIGHT-6 A3 TASK-1 USE-2",
    notes="Agent 2 predicted that shops would be independent of each other (P-12) and found part of that wrong: shops in a region share weather and suppliers.",
)
verified(
    "lifecycle",
    "How styles age, start slowly and swing with a season",
    "Each shop has its own pace of ageing and its own inequality between styles.",
    "D S",
    "A1 DEM-003 DEM-008 DEM-021 A3 X-05 X-06 X-07 X-08 X-09",
)
verified(
    "shopper-kinds",
    "Kinds of shopper",
    "Bargain hunters, shoppers after one exact shoe, easy-going shoppers and people who only try on.",
    "D M",
    "A1 CUST-010 CUST-011 CUST-012 CUST-013 CUST-015 A3 X-17 X-19 X-20",
)
verified(
    "missing-size",
    "What happens when a size is missing",
    "Some shoppers take the next size, some another shoe, and the rest leave with nothing or come back.",
    "D R",
    "A2 R-082 A3 RECOGNISE-6 RECOGNISE-8",
)
verified(
    "on-the-wall",
    "Shoppers may not see a style that is not on the wall",
    "A style with few sizes left may be overlooked.",
    "D K",
    "A3 D-22",
)
verified(
    "fit",
    "Styles that run small or large, and local size mixes",
    "Some styles sell their small or large sizes better, and each shop has its own mix.",
    "D R",
    "A1 DEM-015 CUST-018 A2 R-102 A3 X-16 VIEW-02-4",
)
verified(
    "waiting",
    "Shoppers who wait for a markdown",
    "In two thirds of shops some shoppers learn to wait.",
    "M D",
    "A1 CUST-021 A2 R-088 R-197 R-264 RIGHT-5 A3 VIEW-13-2 LOOP-6 CORR-3",
    notes="Agent 3 corrected its own description: `patient_shoppers` are waiting for a markdown, not for stock (A3:CORR-3).",
)
verified(
    "returns",
    "Exchanges and late returns",
    "Some returns are really a swap for another size, and some come late or worn.",
    "D C",
    "A1 CUST-027 A2 R-090 V-075 A3 D-26 X-14 X-15",
)
verified(
    "price-tags",
    "Price endings",
    "Tags end in .99, .95, .00 or .50 by the shop's habit, alike in every size.",
    "M",
    "A1 PRC-003 PRC-005 A2 R-027 A3 X-45",
)
verified(
    "price-rises",
    "Brands raise prices once or twice a year",
    "Costs go up on a date and orders already placed keep the old price.",
    "P O",
    "A1 PRC-006 A2 R-123 R-177 U-09 V-106 A3 U-10",
)
verified(
    "refill-habits",
    "The owner's refill habits",
    "Review days, order days, look-back windows, caution with new items, round numbers and learned lead times differ by owner.",
    "R W",
    "A1 OWN-003 OWN-005 OWN-007 OWN-008 OWN-009 OWN-010 OWN-012 OWN-013 OWN-015 OWN-021 A2 R-024 R-025 R-029 R-030 A3 O-05 O-06 O-11 O-13 I-09 X-18 X-27 X-28 X-29 X-30 X-36 X-37 X-46 RECOGNISE-5 IRRATIONAL-3 IRRATIONAL-6 IRRATIONAL-7",
    notes="Agent 1 marks several of these High to check with retailers. No audit asks for a change.",
)
verified(
    "season-orders",
    "Season orders placed months ahead",
    "Owners commit four to eight months ahead, buy part of what they expect to sell, and some reorder a hit.",
    "S",
    "A2 R-033 R-151 R-160 P-07 RIGHT-4 A1 CASE-OK-4 A3 X-10 X-11 X-12 X-13 X-38",
    notes="Agent 2 predicted there would be no buying months ahead (P-07) and was wrong.",
)
verified(
    "markdown-habits",
    "Owners differ in how they mark down",
    "Many are slow and timid, some go deep, and about a quarter of items are never cut.",
    "M",
    "A2 R-026 R-193",
)
verified(
    "range-exits",
    "Several ways out for old stock inside the shop",
    "Marking down, clearing and a jobber exist.",
    "K",
    "A2 R-149 A3 X-26",
    notes="Returns to the brand and swaps are missing: see the issue on the one way out for old stock.",
)
verified(
    "owner-cancels",
    "Late orders can be cancelled",
    "Two owners in three give up on an order after a set wait.",
    "R O",
    "A2 R-165 A3 ANSWER-2 RECOGNISE-2",
)
verified(
    "supplier-lateness",
    "Deliveries come late, short, early and in bad spells",
    "Lateness differs by kind of brand, one evening's order travels in one box, and no box is more than 120 days late.",
    "R O",
    "A1 SUP-012 SUP-015 SUP-016 SUP-021 CASE-OK-3 A2 R-164 P-06 A3 X-32 X-33 VIEW-09-1",
    notes="Agent 2 predicted that suppliers deliver what was ordered (P-06) and was wrong.",
)
verified(
    "supplier-stock",
    "A refill may be impossible for a while",
    "A supplier is out of a size between production runs and says until when.",
    "R O",
    "A2 R-163 V-101 A3 VIEW-11-1",
)
verified(
    "supplier-minimums",
    "Minimum orders",
    "Most brands have a smallest order, and owners add to reach it or wait.",
    "O R",
    "A2 R-166 V-102 A3 X-35",
)
verified(
    "supplier-count",
    "Shops with many suppliers",
    "A shop buys from 1 to 60 brands.",
    "O",
    "A2 R-173",
)
verified(
    "billing",
    "Wrong bills and credits",
    "About one bill in sixteen is wrong, and most overcharges are credited weeks later.",
    "P C",
    "A1 SUP-026 SUP-027 A2 R-244 V-081 A3 U-11",
)
verified(
    "supplier-credit",
    "Supplier limits and holds",
    "A shop that pays late is asked for cash, then stopped, then slowly forgiven.",
    "P O",
    "A2 R-169 V-103 A3 X-34 VIEW-03-5",
    notes="Agent 3 found the rule has no measurable effect in shops that survive: see the issue on supplier credit.",
)
verified(
    "rent-wages",
    "Rent and wages are the largest costs after goods",
    "The middle shop pays 9 dollars in 100 of sales in rent and 19 in wages, inside the founders' ranges.",
    "P",
    "A2 R-210 R-211 A3 X-43",
)
verified(
    "owner-money",
    "The owner's own money",
    "Owners draw pay, stop it in bad months, keep a cushion and sometimes put money in.",
    "P",
    "A1 FIN-013 FIN-014 FIN-016 A2 R-023 R-213 R-214 R-221 U-10 V-015 V-026 V-113 Q-H5 A3 X-24 X-25 PAIR-07 VIEW-03-7 VIEW-12-1 ANSWER-8 Q-MONEY-2 TASK-8",
)
verified(
    "rescues",
    "What an owner in trouble does",
    "Cut pay, borrow, hold a sale, freeze buying, narrow the range, ask for time or close.",
    "P W M",
    "A1 FIN-021 FIN-024 FIN-025 FIN-026 FIN-027 FIN-028 FIN-030 A2 R-009 R-223 P-16 RIGHT-3 V-023 A3 X-22 X-23 PAIR-03 VIEW-03-6 ANSWER-9 RECOGNISE-3 RECOGNISE-7 SCEN-07",
)
verified(
    "record-errors",
    "Receiving mistakes, wrong boxes and late entries exist",
    "Records drift from the shelf in several believable ways.",
    "C T",
    "A1 REC-004 CASE-OK-5 A2 R-063 V-061 A3 X-41 RECOGNISE-1",
)
verified(
    "counts",
    "Whole-shop counts once or twice a year",
    "A count resets the record, and staff report some mismatches in between.",
    "C",
    "A1 REC-012 A2 R-068 R-247 U-13 V-030 Q-I3 A3 X-39 X-40 CORR-1 ANSWER-6 RECOGNISE-4 VIEW-15-4",
    notes="Agent 3 first called the record 'corrected by a count on 75% of shop-days' and corrected itself: the whole-shop count follows the founders' once or twice a year.",
)
verified(
    "truth-apart",
    "The truth and the shop's records are kept apart",
    "Two sets of tables. A model gets only the shop's side, as of a moment.",
    "F T",
    "A1 OBS-001 OBS-009 OBS-011 OBS-012 A2 P-15 RIGHT-1 A3 USE-1",
)
verified(
    "answer-key",
    "The answer key counts what people first wanted",
    "A forecast is tested on units, and on the first wish of each person, missed or not.",
    "F D",
    "A1 OBS-013 OBS-014 A3 V-01 Q-FOUNDER-4",
)
verified(
    "loops",
    "Trouble feeds on itself",
    "Little cash gives thin shelves, fewer sales and late bills. Wrong records hide demand. Stock, debts and lost credit carry forward.",
    "P R",
    "A1 CASE-OK-1 CASE-OK-2 A2 R-260 R-262 R-284 P-17 A3 LOOP-3 PAIR-16",
    notes="Agent 2 predicted a reset each year (P-17) and was wrong.",
)
verified(
    "comparison-tools",
    "Two simple reorder rules and test dials for comparisons",
    "Built for paired runs, along with a rule of ordering back one pair (`one_back`), and not used in the audited world.",
    "F T",
    "A1 OFF-002 OFF-005",
)

# --- Rules for using it --------------------------------------------------------------------

rule(
    "Do not use the simulator to judge markdown, dead-stock, cash, reconciliation, supplier-offer or payment advice yet",
    "Until the matching gaps are closed and shown closed by paired runs, results on these jobs are not reported.",
    "M K P C O",
    "A3 P0-1 USE-5 USE-6",
    "A3:P0-1",
)
rule(
    "Report healthy shops, shops in trouble and shops like Jambo's first customers separately, beside the weeks-of-stock rule",
    "An average over all shops is mostly about shops that were drawn to fail.",
    "F R P",
    "A2 S-9 A3 P0-2 RISK-3",
    "A3:RISK-3",
)
rule(
    "Say 'for shops that already run an itemised till system'",
    "Every result assumes complete, itemised records.",
    "F T",
    "A2 F-9",
    "A2:F-9",
)
rule(
    "Call every number an assumption, and never tune one to make a result look right",
    "The builders say themselves that nearly every range is their judgement.",
    "F T",
    "A1 UNK-4 UNK-8 A2 P-18 RIGHT-7 UNAUDITED-6 A3 CORR-2 DONOT-2",
    "A3:RISK-4",
    notes="Agent 3 first credited a founder with 4 of 129 entries and later raised that to 17 after reading the code's own notes (A3:CORR-2).",
)
rule(
    "Name the settings list and the commit with every result",
    "The audited world is `EVERYTHING` in `simulate/audit/dice.py` at commit b289c9c. The default settings are a different, simpler world.",
    "T F",
    "A1 OFF-001 UNK-1 A3 DONOT-4",
    "A1:OFF-001",
)
rule(
    "Never claim that a result here predicts a real shop",
    "Nothing measures the distance from the simulator to reality, and the reserved real data is for testing only.",
    "F",
    "A1 UNK-7 A3 RISK-4 USE-7 DONOT-3",
    "A3:USE-7",
)
rule(
    "Give the number of shops and seeds, and call a difference under 1% no effect",
    "The headline paired runs rest on one seed and twelve shops.",
    "F T",
    "A1 UNK-2 A3 UNK-1",
    "A3:UNK-1",
    notes="WP-00 repeats the runs on more seeds.",
)
rule(
    "Say what no audit has checked",
    "Whether the code is right, whether hidden truth can leak to a model, and how the parts work together were outside the audits.",
    "T F",
    "A1 UNK-5 UNK-6 A2 UNAUDITED-1 UNAUDITED-2 UNAUDITED-3 UNAUDITED-4 A3 UNK-8",
    "A3:UNK-8 A2:UNAUDITED-3",
)
rule(
    "Link the mechanisms that exist before adding new ones, and end every retailer talk with 'what have I not asked about'",
    "The audits find more missing connections than missing parts.",
    "T",
    "A2 Q-LAST Q-J4 A3 DONOT-1",
    "A3:DONOT-1",
)


def new(number, wp, title, statement, dec, direction, mechanism):
    """A gap that no audit names, from `02-newly-found-issues.md`. The number is that file's own."""
    ISSUES.append(
        dict(
            key=f"NF-{number}",
            wp=wp,
            title=title,
            statement=statement,
            dec=dec,
            direction=direction,
            mechanism=mechanism,
            src="",
            ev="",
            sev=None,
            why=None,
            code=None,
            ask=None,
            notes=f"Line N-{number} of `02-newly-found-issues.md`. No audit names it, so it has no entry and no priority."
            + (" That file puts it among those that come first." if number in COME_FIRST else ""),
            disposition="newly-found",
        )
    )


# The lines that file says change a decision the product makes.
COME_FIRST = ("01", "02", "05", "06", "30", "50", "54", "57")

new(
    "01",
    "WP-09",
    "A bank balance below zero costs a shop nothing",
    "No interest, no limit and no bounced bill. A shop that starts 28,600 in the red trades on for 90 days.",
    "P R",
    "Under-charges any policy that spends money the shop does not have.",
    "A fee, a limit or a refused payment below zero.",
)
new(
    "02",
    "WP-04",
    "Gross margin is high for the trade",
    "The middle shop keeps 56.7% of its takings after the cost of goods. US and Canadian shoe and clothing shops keep 47.5 to 51%.",
    "M R F",
    "Makes every policy look more profitable, and favours deep stock, because a lost sale costs more here than in life.",
    "Draw cost and price so that the margin meets the trade's.",
)
new(
    "03",
    "WP-12",
    "Under a simple buying rule the owner's own plan looks back 28 days",
    "The owner's own habit of looking back is not used when a simple buying rule is on.",
    "R",
    "With advice, the number an owner pulls towards is not quite that owner's.",
    "Use the owner's own look-back days.",
)
new(
    "04",
    "WP-05",
    "Whether a day is busy can only be read off the day's requests",
    "No part of the runtime knows how many people were on the floor.",
    "W",
    "Anything that should get worse on a stretched floor leans on a stand-in.",
    "Know who works and who comes in each hour.",
)
new(
    "05",
    "WP-03",
    "Nobody asks for what the shop does not carry",
    "Every wish is for an item of the shop's own catalog. A real want book is mostly brands, widths and colours the shop never had.",
    "S D",
    "A request log can only say more of what you have, and never carry this.",
    "Let some shoppers ask for a brand, width or style outside the catalog.",
)
new(
    "06",
    "WP-12",
    "A simple buying rule beats the simulated owner without trying",
    "Six weeks of stock is better in 7 shops of 12 at cost, and sells 9.9% more units.",
    "R F",
    "Any assistant will look good beside this owner.",
    "Set the owner's skill against a real one.",
)
new(
    "10",
    "WP-06",
    "Sales-tax holidays are missing",
    "In US states that have one, shoe purchases rise 45 to 98% in those days.",
    "D S O",
    "Misses a peak that is known a year ahead.",
    "A state for each shop, and its holiday.",
)
new(
    "11",
    "WP-06",
    "Easter moves, and sales do not move with it",
    "When Easter fell in March, one family shoe chain's March rose 13.0% and its April fell 9.9%.",
    "D S",
    "A model that learns March learns the wrong thing every few years.",
    "Tie spring demand to the date of Easter.",
)
new(
    "12",
    "WP-06",
    "Tax refunds move no sales",
    "When refunds came late in February 2017, sales moved with them.",
    "D",
    "Misses a shift of some weeks early in the year.",
    "A rise in the weeks refunds are paid.",
)
new(
    "13",
    "WP-02",
    "A sale sign means the same however many shoes carry one",
    "In life it means less the more shoes carry one.",
    "M K",
    "Flatters marking down a large part of the shop.",
    "Let the pull of a markdown fall with the share on sale.",
)
new(
    "14",
    "WP-10",
    "Children's trips are not linked buys",
    "A child needs a new size every 2 to 6 months up to the age of six, more than half of parents buy two pairs for school, and a party of four is one sale.",
    "D S R",
    "Demand for sizes and pairs comes out too even.",
    "Families that buy together and come back a size up.",
)
new(
    "15",
    "WP-05",
    "How often staff offer something else is not in the world",
    "In real shops they do in only about one conversation in five.",
    "R W",
    "Overstates how many missed sales are rescued by another shoe.",
    "A share of conversations in which nothing is offered.",
)
new(
    "20",
    "WP-08",
    "The share bought before the season does not depend on the brand",
    "Real brands differ from about half to more than nine tenths, so one share whatever the brand is wrong.",
    "S",
    "Makes in-season refills look possible for brands that hardly have them.",
    "A preseason share for each brand.",
)
new(
    "21",
    "WP-08",
    "Small orders pay no surcharge, and freight is never free",
    "At one boot group a pair costs 5 extra and five pairs 15, and nothing from six. Freight is free only above 500 to 750.",
    "R O",
    "Flatters many tiny orders.",
    "A surcharge and a free-freight line for each brand.",
)
new(
    "22",
    "WP-09",
    "A late payment costs little supply",
    "In life shipments stop, open orders are cancelled and the discount is gone.",
    "P O",
    "Paying late looks nearly free.",
    "Cancel open orders and take the discount away.",
)
new(
    "23",
    "WP-08",
    "Brands never drop shops",
    "One brand cut about half its accounts. A shop that bought 350,000 a year was dropped without a reason.",
    "S O",
    "Hides the risk of leaning on one brand.",
    "A small yearly chance, higher for small accounts.",
)
new(
    "24",
    "WP-08",
    "A delivery claim has no deadline",
    "Real ones have 3 to 60 days. A box that nobody checked loses the claim as well as the record.",
    "C P",
    "Checking a box late costs nothing.",
    "A last day for each brand's claims.",
)
new(
    "25",
    "WP-08",
    "An order has no day after which it cannot be changed",
    "Real brands allow changes up to 14 to 45 days before shipping.",
    "S R",
    "Late changes to season orders are not priced.",
    "A last day for changes for each brand.",
)
new(
    "30",
    "WP-09",
    "Sales tax is counted as the shop's money",
    "It builds up in the bank and leaves in one lump, monthly or quarterly.",
    "P R S",
    "A bank balance read as money for stock is wrong by that much.",
    "Hold the tax and pay it on its day.",
)
new(
    "31",
    "WP-09",
    "Rent never jumps by more than a tenth",
    "In one year 41% of Canadian retailers who rent saw rises of 6 to 29%, and 10% saw 30% or more.",
    "P",
    "Hides a shock that closes shops.",
    "A chance of a large rise when a lease ends.",
)
new(
    "32",
    "WP-09",
    "Most real debt is not a credit line",
    "79% of US retailers owe something and only 38% use a line. A cash advance cost 94% a year in one sample.",
    "P",
    "Leaves out the dearest kind of debt.",
    "More kinds of debt, one of them very dear.",
)
new(
    "33",
    "WP-01",
    "No evidence stands behind a flat holding cost of 20 to 30% a year",
    "It should be built from the cost of money, ageing by kind of goods, and room.",
    "K R F",
    "A flat rate charges every kind of goods alike.",
    "Build it from its parts, inside the run.",
)
new(
    "40",
    "WP-11",
    "The meaning of a column never changes partway through a history",
    "In real shops a cost rule, a tax setting or a stock definition does.",
    "C F T",
    "A reader that trusts a column for the whole history is never caught out.",
    "Change a definition on a date.",
)
new(
    "41",
    "WP-11",
    "The till's price plan does not decide which records exist",
    "Stock history is a paid extra on one common system, so what is missing is not missing at random.",
    "C F T",
    "Missing records look like chance.",
    "Give each shop a plan that decides several records together.",
)
new(
    "42",
    "WP-11",
    "An edited order never keeps the removed line",
    "In one real export it does, unmarked, and a size swap looks like two sales.",
    "C D T",
    "Sales are never counted twice for this reason.",
    "Keep the removed line in the export.",
)
new(
    "43",
    "WP-11",
    "A refund and a restock are one act",
    "In life they are two. A refund typed as an amount moves no stock.",
    "C",
    "A cause of wrong stock is missing.",
    "Refunds that move no stock.",
)
new(
    "44",
    "WP-11",
    "SKU always means one size",
    "In one shoe-shop system it means a style, and in others a size.",
    "C T",
    "An importer is never tested on it.",
    "Exports of both kinds.",
)
new(
    "45",
    "WP-11",
    "Exporting never changes the file",
    "A spreadsheet destroys barcodes. One system sends any export of more than 50 orders by email, to the store owner as well.",
    "T",
    "An importer is never tested on it.",
    "Files that went through a spreadsheet.",
)
new(
    "46",
    "WP-05",
    "Counting never adds errors",
    "In one agency about four fifths of the mismatches came from the correcting itself.",
    "C",
    "Every count looks worth making.",
    "A chance that a count is itself wrong.",
)
new(
    "47",
    "WP-05",
    "Record errors lean no way",
    "In life about six wrong records in ten show more stock than the shelf holds.",
    "C R",
    "Too few empty shelves that the system calls full.",
    "Lean the errors by that much.",
)
new(
    "50",
    "none",
    "The till price is never below the tag, and the owner is not told",
    "Small shops gave a discount to 46 of 100 who asked, 10% in the middle, and staff asked a manager in 6 cases of 751.",
    "M C",
    "Hides money that leaves at the counter.",
    "Discounts given at the till, recorded or not.",
)
new(
    "51",
    "WP-12",
    "Nobody orders less than advised just after a stock-out",
    "In life people do, because the low sales look like low demand.",
    "R",
    "An adviser's hardest case is missing.",
    "An owner who trusts advice less after a stock-out.",
)
new(
    "52",
    "WP-05",
    "Nobody is missing or late for a shift",
    "In small hourly businesses 8% of shifts were missed and 18% began late.",
    "W",
    "Every plan for the floor holds.",
    "Missed and late shifts.",
)
new(
    "53",
    "WP-12",
    "One visible mistake does not cost an adviser its trust",
    "In life trust falls at once, and the next four decisions suffer too.",
    "R F",
    "An adviser can be wrong at no price.",
    "Trust that falls at once and comes back slowly.",
)
new(
    "54",
    "WP-12",
    "A shopper who walks out is in no count of missed sales",
    "With `floor_staff` or `stock_costs` a request is taken out of the day before it is served and written to a hidden table of its own. The answer key and the paired tool's count of missed wishes never read that table.",
    "W R F",
    "A policy that loses shoppers to a thin floor or a full stock room looks as if it missed fewer.",
    "Count who walked out as a missed first choice, with a reason of its own.",
)
new(
    "55",
    "WP-12",
    "The answer key takes every missed first choice for an empty shelf",
    "With a pair that is there and not found, that is false.",
    "F D C",
    "Ran out during the day is counted too often, and a forecaster is told of demand that a recount would have served.",
    "A reason of its own: there, and not found.",
)
new(
    "56",
    "WP-01",
    "A pair nobody finds costs the owner nothing later",
    "The recount it can trigger always finds the pair, so no record goes wrong because of a full stock room.",
    "C R",
    "A full stock room has no lasting cost.",
    "Let a count miss a pair that is there, more often when the room is full.",
)
new(
    "57",
    "WP-02",
    "More than half of what is sold at a cut is core stock, which loses nothing by waiting",
    "52% in a shoe shop and 70% in a clothes shop. What makes markdowns lose is the owner's rule of what to mark down, and not the shoppers.",
    "M K",
    "Every such cut gives money away, so never marking down wins whatever is done to seasonal stock.",
    "An owner who cuts what is left of a season and leaves core stock alone until it is truly dead.",
)
new(
    "58",
    "WP-02",
    "An old range drives nobody away",
    "A shopper who does not want last year's shoe moves to another shoe in the shop.",
    "M K D",
    "Ageing costs leftover pairs and almost no sales, so waiting is cheap.",
    "Let fewer people ask at all when the range is old.",
)
new(
    "59",
    "WP-12",
    "The scorecard may value last year's shoes too high",
    "It values what is left by the faster of the last 91 days and the whole run, and an aged shoe sold faster when it was new.",
    "K S R",
    "With ageing on, leftover stock is worth too much, which favours buying deep.",
    "Value an aged shoe by its pace since it aged.",
)
new(
    "60",
    "WP-12",
    "The tool that separates luck from skill does not know the price rule",
    "`audit/luck.py` rebuilds demand without the price rule. The file says that it leaves out stopped shoes too.",
    "F",
    "Its answers are not to be relied on with those settings on.",
    "Give the tool the prices of the day, or let it refuse a run it was not taught.",
)
new(
    "61",
    "WP-02",
    "A brand's price rise does opposite things on the two branches",
    "On one the list price of the day is the usual price, so nobody is lost. On the base the usual price is the shop's middle markup on a cost that does not move, so the rise loses shoppers as if the shop had put the tag up by itself.",
    "D M",
    "Neither is right. A rise that every shop passes on loses fewer shoppers than a shop's own, and more than none.",
    "Let the usual price follow a part of a rise that every shop passes on.",
)
new(
    "62",
    "WP-03",
    "Fewer than three requests for a size that was never in stock round to nothing",
    "The owner's pace is whole units over at least seven days, so one or two requests in a month add no unit.",
    "R D",
    "The size nobody stocks, where a request book is worth most, is the one it cannot speak for.",
    "Keep the pace as a fraction, or carry what was rounded away.",
)
new(
    "63",
    "WP-12",
    "The scorecard left card fees and credit line interest out of every result",
    "Everything billed by the bank was taken for financing. Card fees are 1.0 to 3.3% of takings, the size of the effects that were being reported.",
    "R M P",
    "Every table made before the mend is wrong by about that much.",
    "Place every bill by its name, and stop at a name that is not known.",
)
new(
    "64",
    "WP-12",
    "A shop that closed could score better than one that traded all year",
    "Three of the four results kept its stock at cost. With ten times the stock a shop that closed on Mar 10 scored 4.1% better.",
    "R S P",
    "Flatters any plan that risks closing.",
    "Value the stock of a closed shop at what a bulk buyer pays, in every result.",
)
new(
    "65",
    "WP-02",
    "No shoe ever takes a sale from another",
    "The chance that a visitor buys rose by all that a cheaper shoe won. With 10 styles of 21 at 40% off the full-price rest was asked for exactly as often.",
    "M K D",
    "Every markdown and offer is all gain.",
    "Draw the share of a cheaper shoe's new buyers who are new to the shop, and take the rest from the shoes beside it.",
)
new(
    "66",
    "WP-12",
    "An owner who follows half the advice follows nearly all of it within a week",
    "New dice were thrown every evening, and a rule repeats what was not ordered. 98 lines of 100 were followed within a week.",
    "R W",
    "Every result with `advice_adoption` measured near-obedience.",
    "Let an owner's answer to the advice for one size stand for some weeks.",
)
new(
    "67",
    "WP-12",
    "An owner who meets the advice half way gets all the way in days",
    "Half of 12, then half of the missing 6, then of 3: 11 of 12 are bought.",
    "R W",
    "The same as NF-66, and it would have survived that mend.",
    "Remember the stock the owner settled on, and refill to that.",
)
new(
    "68",
    "WP-12",
    "Both assistant rules of the missed-demand test were faulty, and both faults hid the worth of a request book",
    "The till rule took one pair in one week for four a month. The book rule took the higher of two paces, which reads a book as complete or as absent. Two claims about what requests are worth rested on these rules and are withdrawn.",
    "R D F",
    "What was measured was the rules and not the world.",
    "Work out the share of misses that gets written from the shop's own records, and start a size from the pace of its style.",
)
new(
    "69",
    "WP-12",
    "A diagnostic run could be exported like any other",
    "Its purchase orders are sized by every wish, which no shop can know.",
    "F T",
    "A dataset looks real and carries the answer.",
    "Mark such a store in the manifest and refuse to export the run.",
)
new(
    "70",
    "WP-12",
    "The adviser's trust rule rewards the wrong adviser",
    "A sale of a size in the 35 days after an order is a success whether the units had come or 40 were on the shelf. Trust in the real adviser fell to 0.05 to 0.20 in 4 shops of 4, and in one that adds a pack of what is overstocked it rose to 0.65 to 0.95.",
    "R F",
    "Any result with an adviser the owner may stop trusting is about the wrong thing.",
    "Judge an order by what the ordered units made possible, from the day they came.",
)
new(
    "71",
    "WP-12",
    "The arms of the base's missed-demand test do not differ in what they say they differ in",
    "The adviser that knows sales only is fed what the owner heard. The arm that knows every request also gives the owner perfect ears.",
    "R F",
    "A better adviser is mixed up with a better-informed owner.",
    "Give each adviser only what its name says, and leave the owner as in every other run.",
)
new(
    "72",
    "WP-02",
    "On the base's price rule a sale sign that never comes down is a money pump",
    "The bargain is worked out against the full tag for ever. 5% off for ever earns more gross profit in 95 shops of 100 by the rule alone.",
    "M",
    "Flatters any markdown policy on the base, and a permanent sale most.",
    "Let a price that stays become the usual one.",
)
new(
    "73",
    "WP-02",
    "Which price is right is a drawn constant with no tie to the shop's margin",
    "A 10% cut earned more in 55 shops of 100 by the rule alone. An owner could find out which kind of shop they have only by a deliberate test of 5 to 67 weeks.",
    "M",
    "Price advice is right or wrong by a draw nobody could know.",
    "Tie a shop's margin and its shoppers' price sense together when both are drawn.",
)
new(
    "74",
    "WP-10",
    "`returns_as_measured` does not give the measured rate",
    "The older fit rule and the returner types come on top. A shop drawn at 4.3% returns 7.2%, and a final-sale shop returns nothing while its manifest says 4.9%.",
    "D P F",
    "The return rate of every rebuilt run is above what the paper says.",
    "Draw the rate for everything together, and write the true one in the manifest.",
)
new(
    "75",
    "WP-03",
    "One miss is often heard and also sold",
    "12 to 65% of the lines heard were shoppers who then bought another shoe.",
    "R D",
    "A reader of the book counts some demand twice.",
    "None. A real want book has this too.",
)
new(
    "76",
    "WP-12",
    "Some tests could not fail",
    "The scorecard's tests passed with rent and wages left out, the price tests with markdowns that never reached a shopper, and the diagnostic's test with every wish counted three times.",
    "T",
    "Confidence that was not earned.",
    "Break the code on purpose and see that a test fails.",
)
new(
    "77",
    "WP-12",
    "Every simple rule aimed for six weeks of stock, so the missed-demand test judged depth and not information",
    "A rule that believes a higher pace orders deeper at the same number of weeks. On seed 42 the rules that believed a lower pace did better on money, whatever they read.",
    "R D F",
    "Which of two rules knows more could not be read from any table of that test.",
    "Make the depth a setting and compare each rule at its own best depth, chosen on one seed and judged on others.",
)
new(
    "78",
    "WP-12",
    "An owner's no to the adviser was a delay of five days, and a cut a delay of a day or two",
    "A skipped size came back to new dice. In three shops over 240 days the owners said yes to 19 to 31% of refill suggestions on the first ask and to 38 to 56% in the end; of 72 suggestions they cut, more was taken within ten days for 39.",
    "R W",
    "Trust said half of what an owner ends up following, so partial adoption was nearer full adoption than its number.",
    "An owner's yes, no or cut to a size stands for four weeks unless their trust has moved past it.",
)
new(
    "79",
    "WP-12",
    "Nine tests failed on the agreed base by itself",
    "At `e701fea`: three in `test_sim_world_first_buys_by_sales.py`, three pinned manifest fingerprints, two in `test_sim_world_replay.py`, one in `test_sim_world_supplier_bills.py`. They had not been told of newer settings.",
    "T",
    '"The tests pass" could not be said of the base.',
    "Run the whole suite on the joined version before anything is measured on it.",
)
new(
    "80",
    "WP-02",
    '"A plainly lower price pays in two shops of three" does not show in a run',
    "The sum behind it is by the price rule of one shoe. In a run a change to every tag goes through `new_buyers`: of the buyers a lower price wins, 0.45 to 0.75 are new, and a dearer price loses the whole reaction, so a shop's demand has a kink at its own tags.",
    "M",
    "One-sided downward: a lower level paid in no shop, and with the kink at a shop's own tags no shop could be priced too high. No level was a money pump.",
    "Measure a shoe's price against something from outside the shop (a brand's list price, or what the shops around ask), or give each shop a hidden distance from its best price. Run each price level in whole shops on more than one seed.",
)
new(
    "81",
    "WP-12",
    "The adviser does not know what an order costs, nor on which days the owner orders anyway",
    "`suggest` weighs a pack against the margin of the pairs it would save and nothing else. Obeyed in full it places 74 to 77% more orders and buys 9 to 11% more units for 4% more sold. The margin on goods is up in 7 shops and down in 5, and what is paid after it (shipments taken in, freight, keeping) is up in 12 of 12.",
    "R F",
    "Every adviser loses to the owner, the diagnosis that is told every miss too, so no run can say what knowing more is worth to an adviser.",
    "An adviser that puts its lines on the owner's next order to that supplier and counts what a shipment costs. A new rule: not before the stress tests are run again.",
)
new(
    "82",
    "WP-04",
    "A count of closed shops can be one shop",
    "On seed 42 `store-1` takes 104,000 in the year, loses 58% of that at cost and misses half of all first wishes, with `sound_shops` on. It stays open under its owner and closes in 10 of 13 changed runs, on day 352 in nine of them, whichever way the change goes.",
    "P T",
    '"Closed" reads as a consequence of the change and is the edge that one shop stands on.',
    "Say beside every count of closed shops which shops they are. The opening cash against the year's buying is on the world lane's list.",
)
new(
    "83",
    "WP-02",
    "On the first evening of a run the owner marks down a quarter to six tenths of what the shop holds",
    "The shop opens holding shoes that are out of season, and `reasoned_sales` takes each for a leftover. A shoe in season near its end is cut too: the pace is the units of the days the owner looks back on divided by 28, and one day has been sold. The owners look back 15 to 47 days and the rule divides by 28 for all of them. A classic's quiet days are counted from a launch before the run.",
    "M K",
    "Markdowns lose more than the rule itself would make them lose: these items sell a fifth of the year's marked-down pairs in the first three months and carry a fifth to a third of the loss in four shops.",
    "A first cut waits for the days the owner looks back on; what the shop opens with for a season to come is no leftover; the pace is of the owner's own days; quiet days are counted from the first day.",
)
new(
    "84",
    "WP-02",
    "The owner cuts every pair of a shoe when a third of them are too many",
    "`reasoned_sales` cuts when the stock is over 1.0 to 2.0 times what would still sell before the season ends. At 1.5 two thirds of the pairs would sell at the full price by the rule's own sum. Outside the first evening 3,482 pairs sold at a markdown bring 1,112 pairs more, so 68 of 100 would have sold anyway.",
    "M K",
    "A part of why never marking down earns more in 11 shops of 12, and not the larger part (NF-85). With half of a sale kept and a quarter to a third off, a cut pays only when fewer than a third to a half would have sold.",
    "Ask a retailer what they wait for before a first cut. Until then run markdowns at a higher threshold beside the drawn one, and read never-marking-down as a result about this rule.",
)
new(
    "85",
    "WP-02",
    "No markdown policy tried so far pays, because a cleared pair is worth little",
    "Owners who make a first cut only on a shoe with more than 32 weeks of stock still earn less than owners who never cut, in 10 shops of 12. On such a shoe the markdown gains. About one extra pair in five is taken from a shoe at the full price, most of the extra pairs are bought again, and nothing pays a shop for the money and the room that clearing frees.",
    "M K P",
    '"Never mark down" is the right answer to this world, so no result about markdown timing or depth says anything about a shop.',
    "What gives a cleared pair its worth: a price on a bank below zero (NF-01), a shelf that can be too full, goods that lose value while they wait. Each is a new rule: not before the stress tests are run again.",
)
new(
    "86",
    "WP-02",
    "Three owners in ten buy more of a shoe they are clearing, at the lower tag",
    "`markdown_steps` draws what happens to the refills of a marked-down shoe, and three owners in ten refill it and keep the lower tag. That was drawn before owners marked down for a reason. With `reasoned_sales` such an owner cuts a shoe because too much is left and orders more of it the same month. Agent 3 names the reorder (RB-011). What is new is the count and that it meets `reasoned_sales`.",
    "M R",
    "A markdown clears little and turns into a lower price that is restocked: of 3,779 extra pairs that markdowns sold in four shops, 3,047 were bought again.",
    "The world lane's shares, on which the founders were asked. An owner who clears for a reason orders no more of the shoe until it is gone.",
)
new(
    "87",
    "WP-12",
    "An honest adviser cannot keep an owner's trust",
    "A followed suggestion that sold adds 0.03 to the owner's trust and one that did not takes 0.06, so an adviser has to be right two times in three, and the owner judges at 35 days. The adviser that is told every request is judged right 61% of the time.",
    "W R F",
    '"Owners stop listening" comes out of these constants and says nothing about owners.',
    "A longer look before the owner judges, and constants from what owners do after a bad suggestion. No measurement of either was found.",
)
new(
    "88",
    "WP-12",
    "A green test suite says little about whether a rule is connected",
    "33 of 61 lines broken one at a time were caught by no test in the files that guard them. Ten are wiring: floor staff never there, the back room never there, keeping stock never billed, `owner_time`, `sound_shops` and `sound_returns` ignored, the price level never reaching the shoppers, a reasoned markdown never reaching the tag, the storewide sale never starting, old notes never expiring. Three are in the scorecard, two in the paired tool, ten in the adviser.",
    "T",
    "Nothing today. A setting that is switched on and does nothing would pass.",
    "For every setting a test in a whole run that fails when the setting does nothing, and for every sum of the scorecard a hand sum.",
)
new(
    "89",
    "WP-09",
    "Three times the stock opens a shop with less than nothing in the bank",
    "With `stock_multiplier` and `stock_is_bought` the extra stock is taken out of the opening cash with no floor. 7 of 12 shops open below zero, down to minus 1.6 million, and all four that closed were among them.",
    "P T",
    '"Too much stock closes a shop" is partly built in. The five that opened above zero still lost 2.7 to 13.4%, so the direction holds.',
    "A stress test that buys the extra stock on the terms a shop would get, and a price on a bank below zero (NF-01).",
)
new(
    "90",
    "WP-06",
    "Every reasoned owner holds a storewide sale on the same two dates",
    "A storewide sale begins on exactly Nov 27 or Jul 15, in every shop and every year. Nov 27 is the Friday after Thanksgiving only in 2026. 59% of 2,000 drawn shops hold the November one and 20% the July one too.",
    "D M F",
    "Data pooled over shops has one spike that no real town has, and a run in a later year puts the sale midweek.",
    "The Friday after the fourth Thursday of November by the calendar, and a few days' spread between shops.",
)
new(
    "91",
    "WP-12",
    "The paired tool compares runs that do not belong together",
    "A 30-day run against a 60-day run prints a change with no warning, a shop that is in one file only is dropped, and a kept row does not say which settings or which code made it.",
    "T",
    "A stale or half-written file gives a clean wrong answer.",
    "Refuse rows that differ in days or shops, and keep the settings and the code revision in every row.",
)
new(
    "92",
    "WP-12",
    'A closed shop\'s result "at cost" is its sold-up value',
    "By design a shop that closes sells its shelves in bulk, so all four of its results use the sold-up value. One closing then moves the middle of an at-cost column by the whole value of a shop's shelves: +183 by hand at cost and minus 82,743 on the card in one shop.",
    "T P",
    'A reader takes "at cost" for one valuation and it is two.',
    "Name the shops that close beside every table, and print the count of closed shops beside every at-cost figure.",
)
new(
    "93",
    "WP-12",
    "What a price change earns in a year is not what the price rule says it earns",
    "By the rule alone, on the first morning and with every wish served, a twentieth off every tag raises the gross margin in 7 of seed 42's 12 shops and a twentieth on in 1. In whole runs of the same shops on the same rule it is 1 and 8 or 9.",
    "M T",
    'A count of "shops priced too high" made from the rule misstates the world, in the direction of lower prices paying.',
    "State a shop's best price from whole runs only. Test the reading that stock-outs explain the gap: the same levels with stock that never runs out.",
)
new(
    "94",
    "WP-08",
    "An owner learns that a supplier will not deliver only on the day the delivery was due",
    "An order that will never come says nothing until its date, so the owner waits and orders nowhere else. One size in a four-shop sample: 8 pairs ordered on Mar 23 and answered with none on May 12, while its demand rose. RB-108 names the silence of a late supplier; this is the silence of one that will not deliver at all.",
    "R S",
    "A miss the owner knew of and acted on looks like one the owner ignored, and a test of a request record counts it as recoverable.",
    "Let a supplier answer an order within days where it cannot fill it, at a rate a retailer gives.",
)
new(
    "95",
    "WP-11",
    '"Count this size today" is not something an adviser can propose',
    "The brief lists reconciliation among the decisions. The owner's own habit counts a size after a time, and no adviser sets a line in the request book beside a record above zero. In a four-shop sample 14 of 100 missed first wishes were for a size the record showed in stock.",
    "D C",
    "An assistant that reads the till and the stock record is blind to these misses, so the missed-demand test understates what a request record could do where the brief's own example sits.",
    "An adviser's action that asks for a count of one size, at the cost of somebody's time, and a rule that proposes it where the book and the record disagree.",
)
new(
    "96",
    "WP-12",
    "Over a third of missed first wishes are for a size the owner has already ordered",
    "A miss is counted the same whether nothing was done, an order is on its way, the supplier has said no, or the record shows a pair. The assistants' rules and the missed-demand test treat every miss as news to the owner.",
    "D R",
    "The value of a request record is overstated where the owner already acted and understated where the record is wrong.",
    "Split the answer key by what the owner had done on the evening before each miss, and score a suggestion only against the misses it could have changed.",
)
new(
    "97",
    "WP-02",
    "With the price mend, an owner who puts every tag at the shop's middle markup times cost wins",
    "The mend measures a shoe's price against the shop's own middle markup times cost. The whole reaction above that line and the partial one below it both push every tag toward it, and the owner's own tags and costs give the point away.",
    "M",
    'One-sided: "flatten your markups" pays in every shop with the mend and in two shops of three before it. A model or an adviser would learn a property of the rule and of no shop.',
    "Do not join the mend. Give a dear shoe a reason to be dear: a price shoppers expect that comes from outside the shop's own tags.",
)
new(
    "98",
    "WP-02",
    "One price rise, two rules",
    "A rise that comes by a brand's new price list costs the shop the whole reaction, even below the usual price. The same rise by the owner's own price level costs only the share that is new. The usual price stays at the first cost for good, so list rises push shoes over the line.",
    "M",
    "A year with price rises loses shoppers that the same shop would keep had its owner raised the tags. Any comparison of an owner's rise with a brand's carries it.",
    "One rule for a rise whoever makes it, and a usual price that follows the cost of the day.",
)
new(
    "99",
    "WP-08",
    "Shops were planned for twice the shoppers they serve",
    "Stock, the number of shoes, rent and wages all went by the visits a shop was made for times how many ask for something. Shops sell about half of that. The middle shop held 40 weeks of stock where a founder says 13 to 20, and staff cost 26 to 41 of 100 dollars sold in four shops where the founders say 15 to 25.",
    "R M C",
    "Cutting staff and buying less pay in the simulator for a reason that no real shop has.",
    "An established shop knows what it sells, and its stock, range, rent and wages go by that.",
)
new(
    "100",
    "WP-07",
    "An owner had no time to order in the shop, and everyday shoes that sold stayed away",
    "The list, the orders and the bills had the evening only: under ten minutes for some 400 shoes in the shops that missed most. Another rule of the same world counts 4 to 14 hours of office work a week.",
    "R D",
    "An adviser looks good for finding what the owner would have seen on a quiet morning.",
    "Part of the quiet time on the floor goes to office work. A full day, or fewer people, leaves less of it.",
)
new(
    "101",
    "WP-09",
    "A wall without an end",
    "Every shoe that is there is seen. Five of nine shops had over 15% more shoes than on their first day for most of a year, and one 65% more.",
    "M T",
    "An old shoe that hangs costs nothing in the sale of a new one, which speaks against clearing it.",
    "Places for so many shoes. What does not fit waits in the back, where only who asks by name gets it.",
)
new(
    "102",
    "WP-09",
    "The owner's pay cannot be switched off without changing the first day's money",
    "With `owner_pay` the bank on the first day is the owner's cushion, in the place of every older rule. Switched off, the older rules give 7 to 12 shops of 12 more money, 1.2 to 3.8 times as much in the middle shop and 12 to 21 times in the small shops that close in most runs.",
    "P R",
    "A run read as the owner's pay left in the shop is mostly a run with fuller banks. Which small shops close follows the money they are drawn with on the first day.",
    "Keep the two apart in every test of cash: stop the pay with the rule on, and change the first day's money by itself. A retailer's figure for what a small shop has in the bank after the holidays.",
)
new(
    "103",
    "WP-09",
    "An owner bought every shoe of a fuller season as if nothing shared its shoppers",
    "What a size sells now set the buy for a season in which two or three times as many sizes hang. In four shops looked at the owners expected 1.3 to 2.4 times what was then wished for, and one went from 796 pairs to 2,400. A buyer who knows no seasons earned more in 29 of 48 shops.",
    "R M C",
    "Ignoring the seasons looks clever, and dead stock is too common for a reason no careful owner has.",
    "Most owners set what hangs now beside what will hang then. One in five never thinks of it, and the others allow for a part.",
)
new(
    "104",
    "WP-12",
    "The first half-year of every run is a run-in",
    "On day 1 a shop holds less than its owner refills to, and orders nothing for the spring that it should have ordered in the autumn. It buys about 159 pairs for 100 sold in the first year and about 117 in the second. What the shelves lack lies in the bank, so nobody is poorer, but the buying is not that of a settled shop.",
    "R D",
    "A model would learn that shops buy twice what they sell every spring.",
    "Older shops run two years and the first is cut off: no label and no score from the first 52 weeks. A feature may look back into them, as into a real shop's past. A new opening keeps its first day.",
)
new(
    "105",
    "WP-12",
    "The plain rules that a model has to beat were wrong for new shoes",
    "The rule for demand and the list of slow shoes went by 91 days, also for a shoe a week old: 4 sold in its first week became 4 for the next 13. Five more of the sixteen calculators failed on a small case each.",
    "D T",
    "A model would look good against a rule that no careful person would use.",
    "Every rule goes by the days a shoe was on sale, with the failing case as a test.",
)
