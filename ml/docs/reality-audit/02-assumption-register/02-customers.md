# Register part 02: customers

Prefix in this part: **CUST** (who walks in, what they ask for, what they do when it is not there, what they bring back).

How to read an entry is in `00-README.md`. File paths are under `ml/src/jambo_ml/simulate/`. What makes one *product* more wanted than another is in part 03 (DEM).

"In the 128 shops" means the 128 audited shops, built in memory for this audit and read, not run.

---

## The short version

A customer in this world is a single anonymous visit. The program rolls dice for each visitor in this order:

1. Do they come at all today? (Footfall, part 01. In some shops, a share stay home because the shop has let people down lately: CUST-020.)
2. Which size do they wear? (One size, from the shop's fixed size mix.)
3. Do they want to buy anything? (The shop's one "conversion" number, pushed up by discounts and by a wider range.)
4. Which exact item, in that size, is their first choice? (By how wanted each item is today.)
5. Would they take something else if it is gone? (Up to three other items in the same size, or the next size of the same shoe.)
6. Will they bring it back, and when? (Decided on the day they buy.)

Everything else in this part is an add-on to those six steps. Nothing here knows what is on the shelf, with one exception (CUST-019).

---

### CUST-001 · A customer is one anonymous visit

- **Assumes:** Nobody is a regular. Each visitor exists for one visit, and the shop never meets them again as the same person.
- **How it works:** Every visitor gets an ID made of the day and a running number ("visit 37 of 14 March"). All their dice are thrown from that ID. Tomorrow's visit 37 is a different person with different dice.
- **Numbers:** None.
- **Variation:** Four add-ons keep a person in mind for a short while: someone who waits for a markdown (CUST-021), someone who comes again for a missing size (CUST-022), someone who exchanges a size (CUST-027) and someone whose shoe ran small (CUST-018). Each remembers only what that person asked for, for days or weeks.
- **Over time:** Never changes.
- **Basis:** Structural. The code says it in so many words: "A visitor comes once and nobody knows them again" (`world/shopper_types.py`, opening note).
- **Where:** `assembly.py` · `WorldDemand._shoppers`, `_visit_id`; `world/choice.py` · `Offers.choose`.
- **Example:** Mrs Patel buys school shoes for her children every August and tells her neighbours about your shop. In the simulator she does not exist. Each August brings new strangers in the numbers the calendar says.
- **May be unrealistic:** Independent shops often live on regulars. An owner who knows a third of the faces would not recognise this.
- **Cannot represent:** Loyalty, repeat buying when shoes wear out, a family that buys together, a customer's history, a customer lost for good to a competitor, word of mouth from one named person to another.
- **If wrong, affects:** Anything about customer retention, clienteling, "call this customer" suggestions, and the long-run cost of disappointing a regular.
- **Validate:** High.
- **Ask:** "Out of ten sales, how many are to people you have sold to before? Do you keep any list of them?"
- **Status:** Active (it is how the program is built).

### CUST-002 · Each shop has one number for "how many visitors want to buy"

- **Assumes:** A fixed share of the people who walk in want to buy something from this shop. It is the same share every day of the run, before discounts and range changes.
- **How it works:** One number, "conversion", is drawn per shop. For each visitor a die is thrown against it. A visitor who fails it "only looked around" and asks for nothing.
- **Numbers:** Drawn evenly between 5% and 65%. In the 128 shops: lowest 6.1%, middle 36.1%, highest 64.6%. With baskets on (CUST-016) the number is divided by (1 + the shop's second-wish share), so that the shop wants the same number of units in total.
- **Variation:** Between shops only. It does not depend on whether the shop sells shoes or clothes, how busy it is, or where it is.
- **Over time:** The base number never changes. Two things move the day's chance: discounts (CUST-007) and how much wider or narrower the range is than on day one (DEM-013).
- **Basis:** Engineering judgement. The founders' answer "7 of 10 who try on leave" (Shop A) falls inside the range and was used only to check that.
- **Where:** `world/shopper.py` · `preferences`; `world/choice.py` · `prepare_kinds` (the line that works out `chance`).
- **Example:** A shop with 600 visitors a week and a conversion of 36% has about 216 people a week who ask for something. Whether they get it depends on stock.
- **May be unrealistic:** The same conversion on a wet Tuesday and on the Saturday before school starts. No effect of staff, service, the window, or how full the shop looks. "Wanting to buy" is decided before the customer sees the stock.
- **Cannot represent:** A browser turned into a buyer by a good salesperson. A buyer put off by a queue. Tourists who convert differently from locals.
- **If wrong, affects:** Every demand estimate. This number, times footfall, is the ceiling on what a shop can sell.
- **Validate:** High.
- **Ask:** "Of every ten people who walk in, how many buy? Does that change much between a weekday and a Saturday?"
- **Status:** Active.

### CUST-003 · A customer wears one size, and shops for themselves

- **Assumes:** Each buyer wants exactly one size, drawn from the shop's size mix. There are 7 shoe sizes (6 to 12) or 5 clothing sizes (XS to XL).
- **How it works:** After the conversion die, the size is drawn using the shop's fixed size weights (SHOP-008). All the items the customer considers are in that size.
- **Numbers:** Sizes "6", "7", "8", "9", "10", "11", "12" for footwear and "XS", "S", "M", "L", "XL" for apparel. No half sizes, no widths, no separate men's, women's or children's runs. A search of the code finds no "gender", "women", "kids", "half size" or "category".
- **Variation:** The size mix differs by shop. In a third of shops it is flat, in a third it has one peak, and in a third it has two (SHOP-008).
- **Over time:** Never changes.
- **Basis:** Structural (the size labels are fixed in `world/catalog.py` · `catalog`). The mix is engineering judgement.
- **Where:** `world/choice.py` · `Offers.choose`; `world/catalog.py` · `catalog` (the `labels`).
- **Example:** A woman who wears a 7 considers every shoe the shop has ever launched in a 7: the work boot, the child's sandal and the running shoe alike, because the simulator does not know they are different kinds of shoe.
- **May be unrealistic:** A real shoe shop has men's 7 to 13, women's 5 to 11, half sizes and often widths, so 20 to 30 sizes per style, not 7. That changes how thin stock is spread and how often "your size" is missing.
- **Cannot represent:** Half sizes, widths, children's sizes, a parent buying for a child, a gift bought in someone else's size.
- **If wrong, affects:** Size-curve advice, minimum stock per size, how often a size is out, and any model of "broken size runs".
- **Validate:** High.
- **Ask:** "How many sizes does one style come in for you, counting halves and widths? How many of those do you actually buy?"
- **Status:** Active.

### CUST-004 · The first choice is any item in the shop's range, in the customer's size

- **Assumes:** A buyer picks one exact item (style, colour, size) as their first choice. All items that have gone on sale by today compete for them, weighted by how wanted each is today.
- **How it works:** For the customer's size, the program lists every item whose launch day has passed. It does not look at stock: an item with none left is still on the list. Each has a weight (part 03). The first choice is drawn by weight. With "price replay" on, as in the audited set, each visitor has a fixed private taste for each item, so the same visitor would pick the same thing if asked twice.
- **Numbers:** None of its own. The weights are in part 03.
- **Variation:** The list is the shop's whole launched range. Items the owner has dropped are still on it unless the shop's shoppers "choose from the wall" (CUST-019).
- **Over time:** The list grows when a collection arrives. Weights move with age, season, trends and discounts.
- **Basis:** Structural.
- **Where:** `world/choice.py` · `prepare_kinds`, `SizeMenu.rank`, `Offers.choose`; `assembly.py` · `WorldDemand._prepare`.
- **Example:** The shop sold out of a white trainer in March and never reordered. In July, people still "come in for it" at the same rate as if it were on the shelf, and each one is counted as a customer whose first wish was missed (unless CUST-019 applies in that shop).
- **May be unrealistic:** Most walk-in customers do not arrive wanting a named item. They want "a black work shoe under $120" and choose from what they see.
- **Cannot represent:** A need-based request ("something waterproof"), a customer steered by staff, a choice shaped by what is displayed in the window.
- **If wrong, affects:** The count of "missed demand", which is the truth every lost-sales estimate is tested against. If real customers choose from the wall, the simulator overstates how much demand an empty shelf loses.
- **Validate:** High.
- **Ask:** "How many customers ask for a specific shoe by name or photo, and how many say 'show me what you have'?"
- **Status:** Active.

### CUST-005 · A discount cannot bring an extra person through the door

- **Assumes:** How many people walk in does not depend on prices, markdowns or sales. A discount works only on the people who came anyway.
- **How it works:** Footfall is worked out from the calendar, the weather, the shop's good and bad spells, and two add-ons (CUST-020 and the owner's own rescue effort, part FIN). No price or discount is an input.
- **Numbers:** None.
- **Variation:** None.
- **Over time:** Never changes.
- **Basis:** Structural. Checked in `assembly.py` · `WorldDemand._traffic`: its only inputs are the calendar, the lasting loss, the new-shop ramp and the traffic rules.
- **Where:** `assembly.py` · `WorldDemand._traffic`, `requests_for`.
- **Example:** The shop puts "50% off everything" in the window for a week. The door counter shows a normal week. More of the people who come in buy.
- **May be unrealistic:** Real sales are advertised to pull people in. Black Friday footfall is partly made by the offers.
- **Cannot represent:** A sale sign, an email to the customer list, a social media post, a "sale" banner that fills the shop.
- **If wrong, affects:** Markdown and promotion advice: the simulator understates what a visible sale can do for footfall, and so understates the best case of a markdown.
- **Validate:** High.
- **Ask:** "When you run a sale, does the number of people coming in change, or only how many of them buy?"
- **Status:** Active (as an absence).

### CUST-006 · Whether a customer accepts a substitute is one number per shop

- **Assumes:** If the first choice is gone, some customers would take something else. In half of shops, the ordinary customer never does.
- **How it works:** One number per shop, "substitution". For each buyer a die is thrown against it. If it passes, the customer has up to three other items in mind, in order, all in their own size. At the till the customer gets the first of these that is physically there (RUN-009). If none is, they leave with nothing.
- **Numbers:** Half of shops: 0. The other half: drawn evenly between 10% and 95%. In the 128 shops: zero in 58, and in the others the middle value is 50%.
- **Variation:** Between shops. Inside a shop, "easy" and "bargain" customers substitute more and "exact" customers never do (CUST-010 to CUST-013).
- **Over time:** Never changes.
- **Basis:** Engineering judgement. The founders' answer for Shop A ("size missing: 3 to 4 of 10 take another shoe, about 2 wait, the rest leave") falls inside the range.
- **Where:** `world/shopper.py` · `preferences`; `world/choice.py` · `Offers.choose` (the `alternatives`); `inventory/checkout.py` · `checkout`.
- **Example:** In a shop with substitution 50%, ten people ask for a boot that is out in their size. Five walk out. Five each have up to three other items in mind and buy the first one that is in stock in their size.
- **May be unrealistic:** That 58 of 128 shops have ordinary customers who never take anything else. That the substitutes are picked before the customer has seen the shelf, so they can all be out of stock too. That a good salesperson makes no difference.
- **Cannot represent:** Staff suggesting an alternative, a customer choosing between two things that are both in front of them, a substitute at a different price point being refused.
- **If wrong, affects:** How costly a stockout is, and therefore how deep Jambo should advise buying. Also any model that infers lost demand from "sold a neighbour instead".
- **Validate:** High.
- **Ask:** "When you don't have the shoe someone asked for, how many out of ten leave with a different one? Does that depend on who is serving?"
- **Status:** Active.

### CUST-007 · In most shops, the ordinary customer does not respond to a discount at all

- **Assumes:** How strongly customers respond to money off is a trait of the shop. Two separate dice decide it, and both must allow a response.
- **How it works:** (1) The shop's customers have a "markdown response" number: zero in half of shops. (2) The shop's products have a "response shape": none, straight-line, levelling-off or threshold, each in a quarter of shops. An item's weight is multiplied by a lift that depends on both. The lift does two things at once: it makes that item more likely to be the first choice, and it raises the share of visitors who want to buy anything.
- **Numbers:** Markdown response `s`: 0 in half of shops, otherwise drawn evenly between 0.2 and 4. Lift at a discount `d` (as a fraction): straight-line `1 + s × d`; levelling-off `1 + s × d / (1 + 4d)`, which is `s/8` extra at 25% off and never more than `s/5` extra; threshold: nothing below the shop's threshold (10%, 20% or 30% off, each equally likely), the straight-line lift at or above it; none: always 1. The day's chance of buying is the shop's conversion times (sum of lifted weights ÷ sum of unlifted weights), capped at 100%.
- **Variation:** In the 128 shops: markdown response is zero in 59; the others have a middle value of 2.37. Shapes: threshold 38, straight-line 37, none 30, levelling-off 23. **Putting both together, the ordinary customer responds to a discount in only 51 of the 128 shops.** By the code's own count, 37.5% of shops are expected to respond.
- **Over time:** Never changes.
- **Basis:** Engineering judgement. The code calls these "stress-test assumptions". The founders' answer "markdown 40 to 60% off" describes what owners do, not how customers respond.
- **Where:** `world/shopper.py` · `preferences`; `world/product.py` · `product_rules`, `ProductRules.multiplier`; `world/choice.py` · `_lift`, `prepare_kinds`; `world/markdown.py` · `markdown_profile`.
- **Example:** Conversion 36%, response 2.37, straight-line shape. One style that normally gets 10% of the wishes in a size goes to 30% off. Its lift is 1.71. It now gets 16% of the wishes in that size, and the share of visitors in that size who want to buy rises from 36% to 38.6%. In 77 of the 128 shops the same markdown changes nothing for the ordinary customer.
- **May be unrealistic:** That a 50%-off sale moves nobody in six shops out of ten (bargain hunters aside, CUST-011). Real retailers treat markdowns as their main tool for clearing stock precisely because they work.
- **Cannot represent:** A discount that works on some products and not others in the same shop. A "was/now" ticket working differently from a quiet price cut. Customers who buy two because it is cheap.
- **If wrong, affects:** Every markdown recommendation and its expected result. A model trained here learns that markdowns usually do nothing.
- **Validate:** High.
- **Ask:** "When you take 30% off a slow style, how much faster does it sell: not at all, a bit, double, more? Is there a level below which a discount does nothing?"
- **Status:** Active.

### CUST-008 · A shop's own price level does not change how many people buy

- **Assumes:** Dear shops and cheap shops convert the same. Raising every price loses no customers.
- **How it works:** The conversion number (CUST-002) is drawn without looking at prices. Price enters a customer's choice in two ways only: a discount against the item's own full price (CUST-007), and a regional "price mood" that shifts wishes between cheaper and dearer items inside the shop without changing how many people buy (DEM-010).
- **Numbers:** None.
- **Variation:** None.
- **Over time:** Brands raise prices during the run (part 04). Whether that is felt by customers is recorded there.
- **Basis:** Structural. Verified in `world/choice.py` · `prepare_kinds`: the chance of buying is conversion × (lifted ÷ unlifted) × range pull, and the price factor is in both the top and the bottom of that fraction.
- **Where:** `world/choice.py` · `prepare_kinds`; `world/lifecycle.py` · `weight`.
- **Example:** Two identical shops, one with every shoe at $80 and one with every shoe at $160. They sell the same number of pairs.
- **May be unrealistic:** Price is the first thing a real customer weighs. There is no "too expensive, I'll look elsewhere".
- **Cannot represent:** Price resistance, a price point ($99 against $105), a competitor's price, the effect of a price rise on volume.
- **If wrong, affects:** Any pricing advice. The simulator cannot be used to test whether a price is too high.
- **Validate:** High.
- **Ask:** "When a brand raised its prices last year, did you sell fewer pairs of it?"
- **Status:** Active (as an absence).

### CUST-009 · Every customer knows every discount

- **Assumes:** A markdown works from the first minute on everyone who walks in. Nobody has to notice it.
- **How it works:** The day's discounts are applied to the weights before any visitor chooses. There is no awareness step. The one exception is a customer who went home to wait for a markdown: they have a daily chance of noticing it (CUST-021).
- **Numbers:** None.
- **Variation:** None.
- **Over time:** A discount works as strongly on its fortieth day as on its first.
- **Basis:** Structural.
- **Where:** `world/choice.py` · `prepare_kinds` (`deals`).
- **Example:** A red sticker goes on at 9:00. The 9:05 customer is already moved by it as much as anyone ever will be.
- **May be unrealistic:** Markdowns usually have a burst and a fade: the first weekend clears the easy sizes.
- **Cannot represent:** A sale rack at the back that nobody sees, a markdown that "goes stale".
- **If wrong, affects:** The timing advice for markdowns (how long to leave one before going deeper).
- **Validate:** Medium.
- **Ask:** "Does a markdown sell most in its first week, or steadily for as long as it is on?"
- **Status:** Active (as an absence).

### CUST-010 · Up to five kinds of customer share a shop

- **Assumes:** In most shops, customers are a mix of an "ordinary" kind and four special kinds: bargain hunters, customers who want one exact shoe, easy-going customers, and customers who return a lot.
- **How it works:** Each shop draws its mix once. Each visitor's kind is drawn from the mix, whatever is on offer and at whatever price. Each kind then uses its own version of the shop's rules (CUST-011 to CUST-014).
- **Numbers:** 15% of shops have only the ordinary kind. In the others the ordinary share is drawn evenly between 20% and 90%, and the rest is split among the four special kinds at random, in a way that often leaves one of them large. In the 128 shops: 15 have one kind only; middle shares are ordinary 61%, bargain 8%, exact 5%, easy 6%, returner 7%.
- **Variation:** Between shops. A visitor's kind is not linked to the day, the season or the price.
- **Over time:** The mix never changes.
- **Basis:** Engineering judgement for every number. That kinds of customer should exist at all was a decision of both founders (28 Dec 2026, `ml/docs/world/SHOPPER-TYPES.md`). The file says: "Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset."
- **Where:** `world/shopper_types.py` · `shopper_types`, `ShopperTypes.policies`, `MixedOffers.kind`.
- **Example:** A shop draws 55% ordinary, 30% bargain hunters, 5% exact, 5% easy, 5% returners. Every day, about three visitors in ten are bargain hunters, sale or no sale.
- **May be unrealistic:** The kinds are fixed shares of footfall. In reality a sale changes who comes. Here it cannot (CUST-005); it only changes how many of the bargain hunters already in the shop buy.
- **Cannot represent:** A shop whose customer mix changes with the season, a new customer group after a nearby shop closes, any link between kind and product.
- **If wrong, affects:** Markdown advice (who a sale actually reaches) and the realism of return rates.
- **Validate:** Medium.
- **Ask:** "Would you say you have 'sale customers' who only buy on markdown? Roughly what share of your customers?"
- **Status:** Active in some shops (113 of 128 have more than one kind).

### CUST-011 · Bargain hunters

- **Assumes:** Some visitors rarely buy at full price, respond strongly to a discount, and readily take another bargain if theirs is gone.
- **How it works:** A bargain hunter's chance of wanting anything at full price is the shop's conversion times a "full price" factor. Their discount response is their own "pull", used in place of the shop's. They respond even in a shop whose products were drawn as "no response" (then with the straight-line formula). Their substitution is their own "swaps" number.
- **Numbers:** Full-price factor 10% to 60% of the shop's conversion. Pull 2 to 4 (same units as CUST-007). Swaps 60% to 100%. All drawn evenly, once per shop.
- **Variation:** Between shops. In a "threshold" shop they still need the discount to reach the threshold.
- **Over time:** Never changes.
- **Basis:** Engineering judgement ("OUR ASSUMPTION").
- **Where:** `world/shopper_types.py` · `ShopperTypes.policies` (the `BARGAIN` line); `world/choice.py` · `_lift`.
- **Example:** Shop conversion 36%, full-price factor 0.3, pull 3. On a normal day 10.8% of bargain hunters who walk in want something. With everything at 40% off, that is 10.8% × 2.2 = 23.8%.
- **May be unrealistic:** Even at 40% off, the bargain hunter in this example buys less often than the ordinary customer does at full price.
- **Cannot represent:** Bargain hunters who come only when there is a sale, or who buy several pairs at once.
- **If wrong, affects:** The measured effect of a markdown in the many shops where only this kind responds.
- **Validate:** Medium.
- **Ask:** "On a sale weekend, are the buyers your usual customers or different people?"
- **Status:** Active in some shops.

### CUST-012 · Customers who want one exact shoe

- **Assumes:** Some customers want one item, at any price, and nothing else.
- **How it works:** Same conversion as the shop. Discount response zero. Substitution zero. If the shop's shoppers choose from the wall (CUST-019), this kind always asks for their shoe by name while they still remember it.
- **Numbers:** No numbers of their own.
- **Variation:** Their share differs by shop (CUST-010). They can still take the next size of the same shoe (CUST-017).
- **Over time:** Never changes.
- **Basis:** Engineering judgement.
- **Where:** `world/shopper_types.py` · `ShopperTypes.policies` (the `EXACT` line); `world/on_the_wall.py` · `what_they_ask` (`certain`).
- **Example:** Someone comes for the grey 990 in a 9. It is gone. They leave, whatever else is on offer.
- **May be unrealistic:** Nothing obvious. This is the customer shoe retailers describe for sought-after models.
- **Cannot represent:** That such customers cluster on particular products (a hyped release). Here they are spread evenly over the whole range.
- **If wrong, affects:** How concentrated lost demand is on a few hot items.
- **Validate:** Low.
- **Ask:** "Which of your styles do people come in for by name?"
- **Status:** Active in some shops.

### CUST-013 · Easy-going customers

- **Assumes:** Some customers readily take something else when their first choice is gone.
- **How it works:** As the ordinary customer, except their substitution number is the shop's "swaps" value.
- **Numbers:** Swaps 60% to 100% (the same draw the bargain hunters use).
- **Variation:** By shop.
- **Over time:** Never changes.
- **Basis:** Engineering judgement.
- **Where:** `world/shopper_types.py` · `ShopperTypes.policies` (the `EASY` line).
- **Example:** In a shop whose ordinary customers never substitute, the easy-going 6% still mostly leave with something.
- **May be unrealistic:** Nothing obvious.
- **Cannot represent:** A customer who is easy about colour and firm about style, or the other way round.
- **If wrong, affects:** Substitution estimates in shops where the ordinary customer has none.
- **Validate:** Low.
- **Ask:** (Covered by the question in CUST-006.)
- **Status:** Active in some shops.

### CUST-014 · Customers who return a lot

- **Assumes:** Some customers bring back a large share of what they buy.
- **How it works:** As the ordinary customer, except their chance of returning a purchase is the shop's "brings back" number.
- **Numbers:** Brings back 30% to 80% of purchases, drawn evenly, once per shop.
- **Variation:** By shop. In a shop that takes nothing back (CUST-026) they return nothing.
- **Over time:** Never changes.
- **Basis:** Engineering judgement.
- **Where:** `world/shopper_types.py` · `ShopperTypes.policies` (the `RETURNER` line).
- **Example:** A shop with 7% returners at 55% and an ordinary return rate of 18% has an overall return rate of about 20.5%.
- **May be unrealistic:** Habitual returners are an online-shopping pattern. In a shop where shoes are tried on, an owner may not recognise them.
- **Cannot represent:** A returner the owner learns to refuse.
- **If wrong, affects:** Net sales and the stock that comes back.
- **Validate:** Low.
- **Ask:** "Do you have customers who bring back much of what they buy?"
- **Status:** Active in some shops.

### CUST-015 · Some visitors try something on with no intention of buying

- **Assumes:** Among visitors who do not want to buy, a share still try an item on. It is not a sale and not missed demand.
- **How it works:** For each visitor who failed the conversion die, a second die is thrown against the shop's "tries" number. If it passes, an item in their size is picked by weight and written to a hidden table. Nothing else happens: no stock moves and no box is mixed up (the wrong-box mechanism in part REC goes by requests only).
- **Numbers:** 25% of shops: nobody does. Others: 5% to 60% of non-buyers, drawn evenly. In the 128 shops: none in 34, and the middle of the others is 37%.
- **Variation:** By shop.
- **Over time:** Never changes.
- **Basis:** Engineering judgement.
- **Where:** `world/shopper_types.py` · `MixedOffers.tries_on`; `assembly.py` · `WorldDemand._shoppers`.
- **Example:** Of 100 visitors, 64 do not want to buy. In a shop at 37%, 24 of them try something on and leave.
- **May be unrealistic:** The founders' Shop A answer was "7 of 10 who try on leave". Here trying on and deciding to buy are separate dice, so nobody is ever *persuaded or put off* by trying a shoe on.
- **Cannot represent:** The try-on as the moment the sale is won or lost. Staff time spent on try-ons. A try-on that reveals the size is wrong (that is CUST-018, and only for certain styles).
- **If wrong, affects:** Any future use of try-on counts as a demand signal. Today it changes no sale.
- **Validate:** Medium.
- **Ask:** "Of ten people who try a shoe on, how many buy that shoe, a different shoe, or nothing?"
- **Status:** Active in some shops (94 of 128). It has no effect on sales or stock.

### CUST-016 · Some customers want two things

- **Assumes:** A share of buyers have a second wish in the same visit. Usually they only ask for it if they got the first.
- **How it works:** After the first choice, a die decides whether there is a second wish. It is a different item in the same size (never one of their own substitutes), or, in clothes shops only, sometimes the same item again. It has its own substitution and return dice. It is asked for only if the first wish was met, unless the "anyway" die says it stands on its own. Both are on one receipt. To keep the shop's total wanted units the same, the shop's conversion is divided by (1 + second-wish share).
- **Numbers:** Second-wish share: footwear 0% to 30%, likeliest 10%; apparel 5% to 75%, likeliest 40%. Same item again: footwear never, apparel 0% to 30% of second wishes. Stands on its own: 0% to 50% of second wishes. In the 128 shops the middle second-wish share is 20% and the highest 72%.
- **Variation:** By shop and by what it sells.
- **Over time:** Never changes.
- **Basis:** Founder: estimate for how many (Ishnoor, 29 Dec 2026, "a guide and no fixed value": of 100 buyers, 10 to 18 take two things in most shoe shops and 35 to 55 in most clothes shops). The shoe range already held that. The clothes range was 5% to 50% with 20% likeliest and was moved to 5% to 75% with 40% likeliest after the answer (`ml/docs/world/BASKETS.md`). Engineering judgement for the mechanism and the other numbers.
- **Where:** `world/baskets.py` · `baskets`, `second_wish`, `Baskets.buyers`; `core/store_run.py` · `_serve`.
- **Example:** A customer wants a boot and, if she gets it, a sandal. The boot is out in her size and she has no substitute. In half or more of shops she leaves without mentioning the sandal, so one empty shelf cost two sales.
- **May be unrealistic:** The second item is another full-priced shoe or garment in the same size. There are no socks, laces, insoles or care products: a search finds none of those words. In a real shoe shop those are the usual "second item".
- **Cannot represent:** Accessories and add-on sales, a second pair for another family member, "buy two, get 10% off".
- **If wrong, affects:** The cost of a stockout and average basket size.
- **Validate:** Medium.
- **Ask:** "How often does one customer buy two pairs? What is the usual add-on, and do you track it?"
- **Status:** Active.

### CUST-017 · A few customers take the next size of the same shoe

- **Assumes:** When their size is gone, a minority will take the size above or below in the same style and colour, before considering any other shoe.
- **How it works:** A die per customer against the shop's "takes it" number. If it passes, a second die picks up or down. That size goes to the front of their list of substitutes. If the shop's range does not include that size of that shoe, nothing changes. This applies to every kind of customer, the "exact" kind included, and whether or not they would substitute otherwise.
- **Numbers:** Takes it: footwear 0% to 25%, apparel 0% to 50%, drawn evenly. Goes up: 50% to 95% of those. In the 128 shops the middle "takes it" is 16%.
- **Variation:** By shop.
- **Over time:** Never changes.
- **Basis:** Engineering judgement ("Our shoes come in whole sizes only, and few feet fit two of those").
- **Where:** `world/next_size.py` · `next_size`, `makes_do`, `sizes_beside`; `assembly.py` · `WorldDemand._makes_do`.
- **Example:** The 9 is gone. One customer in six tries the 10 (more often than the 8) and buys it if it is there. The till shows a 10 sold. Nothing records that a 9 was wanted.
- **May be unrealistic:** With half sizes, as in a real shoe shop, taking the neighbouring size is much more common than with whole sizes only. The range is set for a world without half sizes.
- **Cannot represent:** Half sizes, a thicker sock or an insole to make a size work.
- **If wrong, affects:** Size-level demand estimates: sales of a size include people who wanted its neighbour.
- **Validate:** Medium.
- **Ask:** "When someone's size is out, how often do they take the half size up or down?"
- **Status:** Active.

### CUST-018 · Some styles run small or large

- **Assumes:** A quarter of shoe styles (a third of clothing styles) fit a size off. Many customers of such a style need the neighbouring size. Most find out in the shop, and some only at home.
- **How it works:** Each style is drawn once as true to size, small or large, with a share of its customers who "need the other size". A customer who needs it and finds out in the shop simply asks for the other size. One who does not find out buys their own size, and a share of those come back for the other size within two weeks. That comeback replaces their ordinary return plan, and it only happens if the shop takes returns and the pair is sellable.
- **Numbers:** Off-size styles: 25% of footwear, 35% of apparel. Of those, 70% run small. Share of a style's customers who need the other size: 30% to 90%, drawn evenly per style. Find out in the shop: 50% to 95%, per shop. Come back if they did not: 50% to 100%, per shop, within 1 to 14 days.
- **Variation:** By style and by shop.
- **Over time:** A style's fit never changes.
- **Basis:** Founder: estimate for how many shoe styles run small or large (Ishnoor, 30 Dec 2026: "2 to 3 of 10 styles"). Engineering judgement for clothes and for every other number; the builders' paper says "no founder has seen the other numbers" (`ml/docs/world/RUNS-SMALL.md`).
- **Where:** `world/runs_small.py` · `fits`, `fitting`, `asks_for`; `assembly.py` · `WorldFits`, `WorldDemand._that_fits`.
- **Example:** A loafer runs small and 60% of its customers need a size up. In a shop where 80% find out when trying it on, the loafer sells mostly 8 to 12 while every other style sells 7 to 11. The owner sees only that pattern, and a few 9s coming back with a 10 sold minutes later.
- **May be unrealistic:** That fit is all-or-nothing by one whole size. That nobody tells the owner (a real owner hears "these run small" on day one and orders accordingly).
- **Cannot represent:** A supplier or sales rep warning about fit, the owner learning a brand's fit from experience and carrying it to the next style.
- **If wrong, affects:** Size-curve advice per style, and the reading of size-related returns.
- **Validate:** Medium.
- **Ask:** "How quickly do you learn that a style runs small? Do you change the sizes you order for it?"
- **Status:** Active.

### CUST-019 · When a shoe is gone in every size, most customers stop asking for it

- **Assumes:** A shoe with no pair left in any size is "not on the wall". Some customers still ask for it by name, fewer as the days pass. The rest choose from what they can see, or leave without a word.
- **How it works:** Each morning, after the boxes are in, the program lists every launched shoe (style and colour) with no unit in any size, and for how many days. For a customer whose first choice is such a shoe: (1) with a chance that halves with time, they ask for it anyway and are told no; (2) otherwise, if one of their substitutes is a shoe that is on the wall, they ask for that; (3) otherwise, with the shop's "finds" chance, they pick something on the wall by how wanted it is; (4) otherwise they leave unheard. This is the only place where what customers ask for depends on stock.
- **Numbers:** Asks by name on the first day: 5% to 100%, drawn evenly per shop ("exact" customers: always). Half-life of remembering: 7 to 365 days, short ones likelier. Finds something: 30% to 100%. In the 128 shops, middle values: by name 47%, half-life 50 days, finds 70%.
- **Variation:** By shop. A shoe with one odd pair left in one size counts as fully "on the wall" for every size.
- **Over time:** The chance of asking by name falls the longer the shoe is gone.
- **Basis:** Engineering judgement.
- **Where:** `world/on_the_wall.py` · `what_they_ask`; `assembly.py` · `WorldWall.who_asks`, `_gone_days`; `core/store_run.py` · `_who_asks`, `_leave_unheard`.
- **Example:** A sandal sold out 50 days ago in a shop with by-name 47% and half-life 50 days. Of ten people who would have wanted it, two or three still ask. The others look at the wall. Those who leave unheard are written to a hidden table and count nowhere the owner or the shop's reputation can see.
- **May be unrealistic:** "On the wall" means "has at least one pair somewhere". Real display is its own decision: a shop shows a sample of each style it wants to sell, and may show styles it has no stock of or hide ones it has.
- **Cannot represent:** Display space, window displays, a sample shoe left out for a style that is being reordered, the owner choosing what to show.
- **If wrong, affects:** How much missed demand exists for sold-out styles, which is what decides whether to reorder a style that has gone.
- **Validate:** High.
- **Ask:** "When a style is completely sold out, do you take it off display? Do people still ask for it, and for how long?"
- **Status:** Active.

### CUST-020 · In two thirds of shops, letting people down keeps others away

- **Assumes:** A shop that often sends customers away empty-handed gets a name for it, and fewer people come. The name wears off.
- **How it works:** The shop keeps a hidden running memory of how many customers asked for something and how many of them left with nothing at all. Old days count for less. Each morning, every would-be visitor (browsers included) stays home with a chance equal to the shop's "strength" times that share. People who stayed home count as "asked" and not as "disappointed", so the name recovers even while nobody comes.
- **Numbers:** A third of shops: strength 0. Others: 0 to 1, drawn evenly. Half-life of the memory: 14 to 90 days. The memory starts as if the shop had already had about half-life ÷ 0.69 days of normal trade with nobody let down. In the 128 shops: zero in 40; the middle of the others is 0.56.
- **Variation:** By shop.
- **Over time:** Moves every day with the shop's recent record.
- **Basis:** Engineering judgement.
- **Where:** `world/lost_shoppers.py` · `lost_shoppers`, `stays_away`, `after_a_day`, `first_memory`; `assembly.py` · `WorldMemory`; `core/store_run.py` · `_who_comes`, `_remember`, `_serve` (what counts as disappointed).
- **Example:** Strength 0.56. Over the last weeks 30% of people who asked for something left with nothing. Tomorrow, 17 of every 100 people who would have come stay home. The door counter is down 17% and the owner is not told why.
- **May be unrealistic:** The effect is quick and large, and it falls on everyone equally, including people who have never been in the shop. A customer who took a substitute counts as satisfied. A customer who saw an empty wall and left without asking does not count at all.
- **Cannot represent:** A reputation built by service, price or range. Online reviews. One angry customer mattering more than ten quiet ones.
- **If wrong, affects:** The long-run value of holding stock. This is the mechanism that makes under-buying expensive beyond the single lost sale, so it bears directly on how deep Jambo advises buying.
- **Validate:** High.
- **Ask:** "If you were out of sizes a lot for a month, would you expect fewer people through the door the month after? How would you know?"
- **Status:** Active in some shops (88 of 128).

### CUST-021 · In two thirds of shops, some customers learn to wait for a markdown

- **Assumes:** The more of a shop was marked down lately, the more customers hold off buying at full price. They come back if the item they wanted is marked down while they still want it. Otherwise the sale is lost.
- **How it works:** The shop's customers carry a hidden memory of what share of the range was on markdown lately. A customer whose first choice is at full price today, and who responds to discounts at all, goes home with a chance equal to "strength" times that share. They wait a random number of days. On each day their item is marked down by at least a minimum, they notice with a daily chance, and then come back asking for that one item and nothing else. It goes by published prices and never by stock.
- **Numbers:** A third of shops: nobody waits. Others: strength 0 to 0.5. Memory half-life 14 to 90 days. Wait: 1 day up to the shop's longest (14 to 120 days), any number equally likely. Minimum markdown to come back: 5% to 30% off. Chance of noticing per day: 5% to 50%. In the 128 shops: zero in 39; the middle strength of the others is 0.27.
- **Variation:** By shop.
- **Over time:** Moves with the shop's recent markdowns.
- **Basis:** Engineering judgement.
- **Where:** `world/patient_shoppers.py` · `patient_shoppers`, `one_day`; `assembly.py` · `WorldPatience.who_waits`, `_back_for_it`.
- **Example:** Strength 0.27, and lately a third of the range has been on markdown. Nine in a hundred full-price buyers go home instead. If the owner never marks down the item they wanted, they never return.
- **May be unrealistic:** Customers wait for the exact item, in a shop without regulars (CUST-001), and they judge by the share of the whole range marked down, not by the calendar (real customers wait for the end-of-season sale because it happens every year).
- **Cannot represent:** Waiting for a known sale date, buying elsewhere meanwhile at a competitor's price.
- **If wrong, affects:** The hidden cost of frequent markdowns, and so how readily Jambo should recommend them.
- **Validate:** Medium.
- **Ask:** "Do you have customers who you know are waiting for your sale? Does marking down early in the season hurt full-price sales later?"
- **Status:** Active in some shops (89 of 128).

### CUST-022 · In two thirds of shops, some customers come back for a size that was gone

- **Assumes:** Some customers who left with nothing look in again after a while, without knowing whether it has come in. In half of shops, staff take some customers' names and call them when a box brings it.
- **How it works:** At the close, each customer who left with nothing at all throws a die for "comes again" and one for "left a name". Without a name they come back after a random gap, ask for the same thing (with the same substitutes), and may try again up to a limit. With a name they come within four days of the day a box brings that exact item. Everyone gives up after a while. It goes by who left empty-handed and what boxes came, never by the shelf.
- **Numbers:** A third of shops: nobody comes again. Others: 0% to 60% of the empty-handed. Names: none in half of shops; otherwise 0% to 80% of those who would come again. Gap before looking in again: 1 day up to the shop's longest (3 to 21 days). Still wants it for: 1 day up to the shop's longest (7 to 60 days). Asks again at most 1 to 3 times. In the 128 shops: nobody comes again in 36; the middle of the others is 34%; no names are taken in 64.
- **Variation:** By shop.
- **Over time:** Never changes.
- **Basis:** Engineering judgement. The founders' Shop A answer ("about 2 in 10 wait") falls inside the range.
- **Where:** `world/comes_again.py` · `comes_again`, `this_morning`, `tonight`; `assembly.py` · `WorldHope`; `core/store_run.py` · `_who_comes_again`, `_let_hope`.
- **Example:** A customer wanted a boot in an 8 and left. In a shop that takes names, the 8 arrives twelve days later and she is back within four days of it, if she still wants it by then.
- **May be unrealistic:** The call is automatic and never forgotten. The name list is invisible to the owner: it never causes an order. A search finds no "special order", "deposit" or "layaway" in the code, so a customer cannot ask the shop to get a pair in for them.
- **Cannot represent:** Special orders, deposits, a customer paying now for a pair that arrives later, the owner reordering *because* three people asked.
- **If wrong, affects:** Whether an out-of-stock is a lost sale or a delayed one, and the value of Jambo's "what customers asked for" capture, which in real shops is tied to exactly these name lists and special orders.
- **Validate:** High.
- **Ask:** "When you don't have a size, how often do you take a name or place a special order? How many of those people actually come back and buy?"
- **Status:** Active in some shops (92 of 128; names in 64).

### CUST-023 · Whether a purchase will be returned is decided at the till

- **Assumes:** Each shop has a return rate. For every sale a die decides, on the day of the sale, whether and when it comes back.
- **How it works:** One number per shop. The die and the day of the return are fixed when the customer chooses, before they have the item. On the planned day (or the next day the shop is open) they walk in at a random moment of the opening hours and are refunded what they paid (RUN-012).
- **Numbers:** Return rate drawn evenly between 0% and 40% of sales. In the 128 shops: lowest 0.6%, middle 18%, highest 39.9%.
- **Variation:** By shop. Not by product, price, discount, season or size (except CUST-018). The "returner" kind has its own higher rate (CUST-014).
- **Over time:** Never changes.
- **Basis:** Engineering judgement. No reason for 0 to 40% is recorded in the code.
- **Where:** `world/shopper.py` · `preferences`, `return_delay`; `world/choice.py` · `Offers.choose`; `core/store_run.py` · `_return_of`, `_take_back`; `troubles.py` · `DrawnTroubles.return_visit`.
- **Example:** A shop at 18% sells 200 pairs a week and gets about 36 back, spread over the following weeks.
- **May be unrealistic:** A middle return rate of 18% and a top of 40% look like online retail. A shop where shoes are tried on before buying usually has far fewer. Marked-down goods are returned as readily as full-price goods.
- **Cannot represent:** A product with a fault that drives its own returns, returns after Christmas (gifts), a return window the shop enforces, "sale items are final".
- **If wrong, affects:** Net sales, stock that reappears, and every forecast that must separate gross from net demand.
- **Validate:** High.
- **Ask:** "Out of 100 pairs sold, how many come back? Is that different for sale items or for gifts after Christmas?"
- **Status:** Active in some shops (91 of 128 take returns: CUST-026).

### CUST-024 · Most returns come within two to six weeks, a few much later

- **Assumes:** Each shop has its own pattern of how soon returns come.
- **How it works:** The shop draws a "most returns within" number of days, a skew that pulls returns earlier, and a share of late returns that trail off up to a hard limit.
- **Numbers:** Most returns within 14 to 45 days (middle of the 128 shops: 25.5). Skew 1 to 2.5 (1 is even spread, higher is earlier). Late share 0% to 15%, trailing off with an average of 10 to 40 more days. Nothing later than 120 days. A return due after the run ends does not happen.
- **Variation:** By shop.
- **Over time:** Never changes.
- **Basis:** Engineering judgement.
- **Where:** `world/shopper.py` · `return_delay`; `world/demand_habits.py` (`return_days_most`, `return_skew`, `late_return_share`, `late_return_days`, `LATEST_RETURN_DAYS`).
- **Example:** In a shop with "most within 25 days" and even spread, a pair sold on 1 March is as likely to come back on 2 March as on 26 March.
- **May be unrealistic:** There is no stated returns policy (14 days, 30 days, receipt needed). The shop accepts whatever comes whenever it comes.
- **Cannot represent:** A policy window, a refusal, a goodwill exception.
- **If wrong, affects:** How long a sale must be "aged" before it can be trusted as final.
- **Validate:** Low.
- **Ask:** "What is your returns window, and do you hold to it?"
- **Status:** Active.

### CUST-025 · A quarter of returned goods cannot be sold again, and are refunded in full anyway

- **Assumes:** Each shop has a share of returns that come back in sellable condition. The rest are worn or damaged, and the customer still gets all their money.
- **How it works:** One number per shop. A sellable return goes back on the shelf at once. An unsellable one is refunded and the pair leaves the world: it is not written off anywhere the owner sees except as "not restocked" on the return.
- **Numbers:** Sellable share 50% to 100%, drawn evenly (middle of the 128 shops: 73%). The reason on an unsellable return is "worn" or "damaged", each equally likely.
- **Variation:** By shop.
- **Over time:** Never changes.
- **Basis:** Engineering judgement. (Without the shop's own habits the code uses 90% and marks it INTERIM.)
- **Where:** `troubles.py` · `DrawnTroubles.return_visit`; `world/demand_habits.py` (`sellable_share`); `core/store_run.py` · `_take_back`.
- **Example:** A shop at 73% gets 36 pairs back in a week. It refunds all 36 in full and can resell 26.
- **May be unrealistic:** A real owner refuses a worn shoe, or sends a faulty one back to the supplier for credit. Here the shop always pays and always bears the loss.
- **Cannot represent:** Refusing a return, a partial refund, store credit in place of cash (a search finds no "store credit"), a faulty pair claimed back from the supplier.
- **If wrong, affects:** Margin and the money side of every shop. With a middle return rate of 18% and 27% of those unsellable, about 5% of all units sold are a total loss.
- **Validate:** High.
- **Ask:** "Of ten pairs that come back, how many can you put back on the shelf? What do you do with the rest?"
- **Status:** Active.

### CUST-026 · About three shops in ten take nothing back

- **Assumes:** Some shops are "final sale": no returns and no exchanges at all.
- **How it works:** Each batch of 32 shops draws its own share of such shops. A sale in one of them is never returned, whatever the customer had planned.
- **Numbers:** The share per batch is drawn between 20% and 40%. In the 128 shops: 37 take nothing back and 91 do.
- **Variation:** By shop, and the share by batch.
- **Over time:** Never changes.
- **Basis:** Founder: estimate. The code says "around the three in ten of a founder who knows shoe shops".
- **Where:** `world/operations.py` · `operation_rules`, `final_sale`.
- **Example:** In a final-sale shop, a customer who bought a loafer that runs small (CUST-018) and did not find out in the shop keeps the wrong size.
- **May be unrealistic:** "Exchange only, no refunds" is a common policy in independent shops and does not exist here: a shop either refunds everything or accepts nothing.
- **Cannot represent:** Exchange-only, store credit, final sale on marked-down goods only.
- **If wrong, affects:** Return rates across the population of shops.
- **Validate:** Medium.
- **Ask:** "Is your policy refund, exchange only, store credit, or final sale? Is it different for sale goods?"
- **Status:** Active.

### CUST-027 · Some returns are really a swap for another size

- **Assumes:** Part of what comes back unworn comes back because of the size, and many of those customers want the neighbouring size on the spot.
- **How it works:** When a sellable return is refunded, two dice decide whether it was for the size and whether the customer wants another. If so they ask at that moment for the size above or below in the same shoe. If it is on the shelf they buy it at today's price, as a new sale. If not, they just have their money. Nobody exchanges twice.
- **Numbers:** For the size: footwear 20% to 80%, apparel 10% to 60% of sellable returns. Too small (so a size up): 50% to 90% of those. Takes another: 30% to 100%. In the 128 shops the middle "for the size" is 43%.
- **Variation:** By shop and by what it sells.
- **Over time:** Never changes.
- **Basis:** Engineering judgement.
- **Where:** `world/exchanges.py` · `exchanges`, `asks_instead`; `assembly.py` · `WorldExchanges`; `core/store_run.py` · `_exchange`.
- **Example:** The records show a 9 sold on Monday, a 9 refunded on Thursday and a 10 sold a moment later. Nothing in the records links the three.
- **May be unrealistic:** The swap is a full refund followed by a new sale at today's price. If the shoe has been marked down since Monday the customer pays less, and if the markdown has ended they pay more.
- **Cannot represent:** An even exchange rung up as one transaction, an exchange for a different style.
- **If wrong, affects:** The reading of returns by size, and net demand per size.
- **Validate:** Medium.
- **Ask:** "How do you ring up a size exchange: as a return and a new sale, or as one exchange line?"
- **Status:** Active.

### CUST-028 · The order in which the day's customers are assembled

- **Assumes:** The add-ons above are applied in a fixed order each morning, before anybody is served.
- **How it works:** (1) The day's visitors and their wishes are made from the calendar alone. (2) Those who stay home because of the shop's name are taken out (CUST-020). (3) Extra visitors won by the owner's own effort are added (part FIN). (4) Those whose shoe is not on the wall change what they ask or leave unheard (CUST-019). (5) Those who decide to wait for a markdown are taken out, and those who waited and noticed one are added (CUST-021). (6) Those who come again for a missing size are added (CUST-022). Customers added in steps 5 and 6 skip the earlier steps.
- **Numbers:** None.
- **Variation:** None.
- **Over time:** Never changes.
- **Basis:** Structural.
- **Where:** `core/store_run.py` · `_shoppers_and_close`.
- **Example:** A customer who comes back for an 8 is never sent home to wait for a markdown and never turned away by an empty wall on that visit: she asks for her 8.
- **May be unrealistic:** All of it is settled at the opening. Nothing that happens during the day (a delivery at noon, a sell-out at 2 pm) changes who comes or what they ask for later that day.
- **Cannot represent:** A customer who sees the last pair sold to the person in front of them and picks something else.
- **If wrong, affects:** Little by itself. It matters for reading the hidden tables correctly.
- **Validate:** Low.
- **Ask:** (None.)
- **Status:** Active.

### CUST-029 · A non-buyer never buys, and a buyer never buys more than planned

- **Assumes:** Nothing that happens in the shop changes a visitor's mind. The only "found something" case is a customer whose first choice was off the wall (CUST-019).
- **How it works:** The conversion die is thrown before the visitor is "in" the shop. There is no step in which a visitor sees something and decides to buy on impulse, and none in which staff sell a second item.
- **Numbers:** None.
- **Variation:** None.
- **Over time:** Never changes.
- **Basis:** Structural. A search finds no "employee", "commission", "upsell" or "impulse" in the code.
- **Where:** `world/choice.py` · `Offers.choose`; `core/store_run.py` · `_serve`.
- **Example:** A shop moves its best seller to the front and trains staff to offer a second pair. In the simulator neither changes a single sale.
- **May be unrealistic:** Independent shops compete on exactly this: service and persuasion.
- **Cannot represent:** Impulse purchases, staff skill, visual merchandising, a busy shop losing sales because nobody is free to serve.
- **If wrong, affects:** Any advice on staffing levels and their effect on sales. The Schedule page's "coverage" cannot be validated against this world.
- **Validate:** High.
- **Ask:** "On a Saturday when you are short-staffed, do you sell less? How much less?"
- **Status:** Absent.

### CUST-030 · What a customer is not

- **Assumes:** A customer has a size, a kind, a first choice, substitutes, a possible second wish and a return plan. Nothing else.
- **How it works:** Verified by searching every file of the simulator. No file contains: gender, women, kids, category, loyalty, coupon, gift card, store credit, word of mouth, social, marketing, newsletter, competitor, online, queue. "Gift" appears once, in a comment about bank credit. "Email" appears twice, about messages from suppliers.
- **Numbers:** None.
- **Variation:** None.
- **Over time:** Never changes.
- **Basis:** Structural.
- **Where:** The whole of `ml/src/jambo_ml/simulate/`.
- **Example:** There is no difference between a teenager buying trainers with birthday money in August and a nurse replacing work shoes in February.
- **May be unrealistic:** Age, income, occasion and gift-buying shape what sells and when (school, weddings, work, Christmas).
- **Cannot represent:** Customer segments by age, sex or income. Gifts and gift returns. Loyalty schemes. Customers who checked the price online. Customers sent by a friend. Groups and families.
- **If wrong, affects:** Seasonal forecasts for specific kinds of product, and any feature of Jambo that reasons about who the customer is.
- **Validate:** Medium.
- **Ask:** "Who are your three main kinds of customer, and what does each come for?"
- **Status:** Absent.
