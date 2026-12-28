# Shoppers who learn to wait for a markdown

Without this setting a markdown only ever brings more people. An owner who marks down half of the store all year loses
nothing at the full price. In a real shop the regulars notice, and stop paying it. The code is
`world/patient_shoppers.py`.

**Every number below is our assumption.** None was measured in a store, and none comes from a dataset.

**It is off by default.** No other file of the world uses it, so nothing changes until the runtime calls it.

## How it works

1. **People remember how much of the store was marked down lately.** It is the share of the variants on sale that carry a lower
   price, campaigns too. Older days count for less.
2. **Somebody who would ask for a shoe at the full price goes home instead** with a chance of that share times how much this
   store's shoppers mind. If the shoe is marked down today, they buy it today.
3. **Who is not moved by a discount never waits,** such as the shopper who wants one exact shoe at any price. A store where no
   discount moves anybody has nobody who waits.
4. **They want it for some days more.** When enough is off that shoe, a part of those who wait notices each day. So a markdown
   brings a wave that gets smaller. Who has waited too long is gone, and bought elsewhere.
5. **They come back for that one shoe in that size,** and take nothing else. If it is sold out by then, that is missed demand
   like any other.

It goes by the published prices. It is never told what is on the shelf.

## What a store draws

| What | Today | Range | Drawn | Why this range |
| --- | --- | --- | --- | --- |
| Who waits, if everything was marked down lately (`strength`) | Nobody | Nobody in one store of three. In the others 0 to 50% | Evenly | From a shop with few regulars to one whose customers know its habits |
| How long it is remembered (`half_life_days`) | | Half forgotten after 14 to 90 days | Evenly | As for [lost shoppers](LOST-SHOPPERS.md) |
| The longest that anybody waits (`longest_days`) | | 14 to 120 days. Each waits for any number of days up to it | Evenly | From two weeks to a whole season |
| The least that has to be off (`least_bps`) | | 5 to 30% | Evenly | |
| Who notices, of those who wait, on each day of the markdown (`notices`) | | 5 to 50% | Evenly | From a shop without a mailing list to one whose window everybody passes |

`strength` was first drawn up to 80%. In a first trial with 16 stores half of all full-price shoppers then went home in one store that has
three quarters of its range marked down. We found that too much for any shop and took 50%. No target was used for it.

## One trial

8 stores of each of the seeds 42, 7, 11 and 23 for 480 days from 5 January 2026, with every setting that was wired at `811361b` but
`one_back` and `pays_by_record`. A changed copy of the runtime did what the last section asks for. Computed once, by the
session that built this.

| 32 stores | Without | With |
| --- | ---: | ---: |
| Went home to wait | | 4,532 (0.9% of all who would ask, 1.3% of those at the full price) |
| Of those, who came back for a markdown | | 912 (20%) |
| Units sold | 443,361 | 439,825 |
| Sales | $46.3M | $45.8M |
| First choices missed, average store | 20.0% | 19.9% |
| Closed for good | 2 | 2 |

- **Most stores hardly notice.** In 22 of 32 nobody waits: 11 drew nobody, and in the others hardly any shopper is moved by a
  discount, or nothing is marked down for long enough.
- **Four stores lose 5 to 11% of their sales.** There 10 to 31% of those who would pay the full price go home.
- **Only one in five comes back.** The others wait for a shoe that is not marked down in time.

## What stays equal between two buying rules, and what does not

| Equal | Not equal |
| --- | --- |
| Who might come, when, and what they would ask for at the same prices | Who waits, because it goes by the owner's markdowns |
| Each shopper's throw. With fewer markdowns before, nobody waits who did not wait with more | The number of requests, and with it sales and returns |

As with lost shoppers, two markdown rules cannot be compared by the share of first choices missed. Compare units, margin or money.

## What it does not do

- **Nobody waits for a date.** People do not know that the sale before Christmas comes every year.
- **They do not look at other shops.** Who gives up is simply gone.
- **All shoes alike.** Nobody knows that this brand is never marked down.
- **Nobody comes in to look at the price first.** Who waits is not counted at the door on the day they stay away.
- **The owner does not know.** They see fewer sales, mark down sooner, and may teach more people to wait. That is on purpose.

## What the runtime has to change to switch it on

All of it is wired, as `--patient-shoppers`, but for the dice in point 8, which are the audit lane's to add. The queue is `WorldPatience` in `assembly.py`, the step is `_who_waits` in `core/store_run.py`, and the hidden table is `waiting_shoppers`. The names below are those of `core/store_run.py` and `assembly.py` at `811361b`.

1. **A setting `patient_shoppers`** in `WorldOptions`, off by default. It needs no other setting.
2. **The place: after `_who_comes`, so after `lost_shoppers`.** Before it, the same person can be counted as staying at home twice. It
   cannot be a `ShopperMemory` as that is now, because `check_who_comes` refuses a memory that brings somebody in.
3. **Each day that the store is open,** and no other, call `one_day` with
   - `wishes`: a `Wish` for each request that is left, with `moved=moved_by_a_discount(policy, products)` (in `world/choice.py`)
     for the policy of the shopper's kind, or the store's one policy without `shopper_types`,
   - `discounts`: today's published discounts, and `on_offer`: how many variants have been launched by today,
   - `known`: `Prices()` on the first day, and then `tonight` of the day before.
4. **Take out** the requests in `waits` and one visit for each. Keep the request.
5. **Bring in** one visit and one request for each of `comes`: the request that was kept, with a new id that names the day it comes, no
   alternatives, and the same time after the opening, or a minute before the close if the store shuts sooner today.
6. **Hidden truth.** A table of its own for who went home to wait: the day, the variant, and the day they came back or none. **It is not
   missed demand,** because the shoe was there. Whether it belongs in the demand that a forecast is scored against is for the
   checks lane to say. `resolved["patient_shoppers"]` holds the five numbers of the draw. None of it is ever a feature.
7. **Days in order,** as with lost shoppers.
8. **Papers.** The data card, and the dice in `simulate/audit/dice.py`: `patient-shoppers-v1/`, `patient-shopper-v1/` and
   `patient-shopper-comes-v1/`.
