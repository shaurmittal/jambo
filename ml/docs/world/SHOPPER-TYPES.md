# Shoppers of different kinds, and people who only try a shoe on

Without this setting all shoppers of a store follow one rule: the same pull of a discount, the same chance of taking
another shoe, the same chance of bringing it back. In half of the stores **nobody** takes another shoe, and in six of ten
**no discount** moves anybody. No shop is like that. Both founders decided on 28 December 2026 that this is built
for the first dataset. The code is `world/shopper_types.py`.

**Every number below is our assumption.** None was measured in a store, and none comes from a dataset.

**It is off by default.** No other file of the world uses it, so nothing changes until the runtime calls it.

## What a store draws

| What | Range | Drawn | Why this range |
| --- | --- | --- | --- |
| Only the usual shopper | 15% of stores | | A small shop with one kind of customer is real |
| The usual share in the others | 20 to 90% | Evenly | From a mixed crowd to nearly one kind |
| The rest | Split between the four kinds below | Any split as likely as any other | So one kind is often large and another nearly missing |

| Kind | What is different from the store's usual shopper |
| --- | --- |
| **Bargain hunter** | Buys 10 to 60% as often at the full price. A discount pulls them strongly (2 to 4, where a usual shopper has 0 to 4 and often 0), also in a store whose product rules say that no discount moves anybody. 60 to 100% take another shoe |
| **Wants one exact shoe** | No discount moves them, and they take nothing else |
| **Takes something else easily** | 60 to 100% take another shoe |
| **Brings a lot back** | 30 to 80% of what they buy, where the usual shopper brings back 0 to 40% |

**Who only tries on.** Of the visitors who ask for nothing, 5 to 60% try a shoe on in a size and leave, to buy it
online or not at all. In one store in four nobody does. They want the same shoes and sizes as everybody else.

**Regular customers are not a kind.** A visitor comes once and nobody knows them again, so there is nobody to be loyal.
Real customers with a memory would mean making shoppers, returns and all checks again.

## What it changes

Counted over 3,000 stores (seed 42, once):

| Share of stores | Without | With |
| --- | ---: | ---: |
| Nobody takes another shoe | 50% | **8%** |
| No discount moves anybody, with `store_product_rules` | 64% | **10%** |

**Corrected on 29 December 2026.** This paper said 8% for the last row, which holds only without `store_product_rules`. With
them it was 32%: in a quarter of the stores no discount does anything, and that silenced the bargain hunters too, who then
only bought less at the full price. Now a discount moves them everywhere. The trial below was made before.

## One trial

16 stores of each of the seeds 42, 7, 11 and 23 for a year from 5 January 2026, with every setting that was wired but
`fixed_costs`, `lost_shoppers` and `pays_by_record`, and without `level_shelves`. A changed copy of the runtime did what the
last section asks for. Computed once, by the session that built this.

| 64 stores | Without | With |
| --- | ---: | ---: |
| Requests | 1,022,000 | 949,000 |
| Who only tried on | | 344,000 |
| First choices missed, average store | 14.9% | 14.4% |
| Of those, who took another shoe or size | 27% | 37% |
| Who left with nothing, of all who asked | 10.9% | 9.0% |
| Units sold | 910,000 | 863,000 |
| Sales | $71.1M | $67.6M |

- **More people take something else,** and fewer leave with nothing.
- **Sales fall by 5%,** because bargain hunters buy less at the full price and a discount is rare.
- **More is brought back:** 18.5% of what is sold. In the same stores with cancelled orders instead of kinds it is 16.1%.

## What stays equal between two buying rules

Who comes, when, of what kind, and what they would ask for at the same prices. Everybody has a throw of their own.
A usual shopper asks for what they would without the other kinds beside them.

## What it does not do

- **A till does not see it.** The kind of a shopper and who only tried on are hidden truth, never a feature.
- **Who tries on takes nobody's time.** A real one keeps a busy seller from the next customer.
- **The kinds do not differ by hour or season.** That bargain hunters wait for a markdown is a
  setting of its own, [`patient_shoppers`](PATIENT-SHOPPERS.md).
- **The owner does not know.** Their expected sales are made from the store's one rule, and with this setting about 6%
  fewer ask at the full price. The owner's own guess is off by more than that.
- **Kinds are drawn apart from the price level.** An expensive shop has as many bargain hunters as a cheap one.

## What the runtime has to change to switch it on

1. **A setting `shopper_types`** in `WorldOptions`, off by default. It needs no other setting.
2. **`WorldDemand`.** With `types = shopper_types(seed, store_id)`, call
   `prepare_kinds(..., types.policies(self.policy), ...)` in place of `prepare(..., self.policy, ...)`, with the same
   other arguments, and wrap it: `offers = MixedOffers(types, ...)`. `offers.choose(visit_id)` stays as it is.
3. **Who only tried on.** Where `choose` gives None, ask `offers.tries_on(visit_id)`, and write the visit and the item
   into a **hidden** table (proposed name `tried_on`). Never a request, a sale or missed demand.
4. **Hidden truth.** Write `offers.kind(visit_id)` beside each request, so that the audit can look for a way to guess it.
5. **Whoever works the menu out again** (`choice.prepare` in the audit or in `realism/`) needs the kinds too.
6. **Papers.** The data card and the list of dice in `simulate/audit/dice.py`: `shopper-types-v1/`, `shopper-type/` and
   `tries-on/`.
