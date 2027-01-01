# The street: good and bad times, the shops around, the hours of a door, known dates, and bad luck

Five settings, each off by default: `economy`, `neighbours`, `opening_hours`, `known_dates` and `mishaps`. Ishnoor asked for them on 1 January 2027: a shop stands in an
economy with booms and recessions, similar shops open and close near it, and owners differ in when they are there. Before, a shop was alone. The audits
said so as well (no competitor exists; shops share no economy; opening hours are the same every day).

Who works in the shop, who is ill or leaves, and when the owner is away belong to the staff package (`PEOPLE.md`) and not here.

## What we found outside

| What | Number | Where | How sure |
| --- | --- | --- | --- |
| Slumps and good times in the United States since November 1945 | 12 slumps of 2 to 18 months, 12.7% of all months. Good times between them 12 to 128 months | NBER dates, series USREC on FRED, read 1 January 2027, counted by us | A fact about the country, not about shops |
| What US shoe shops took in | -4.9% in 2009, then +6.2% in 2010. The worst months of 2009 were 10 to 12% below the year before | US Census, monthly retail trade, series MRTSSM4482USN on FRED, read the same day, sums ours | A fact about all shoe shops, mostly chains. Closed shops are in it |
| All clothing and accessory shops | -2.5% in 2008, -5.2% in 2009, +4.3% in 2010 | The same, MRTSSM448USN | The same |
| A supercenter opens within a mile | -16% to -17% for a supermarket, mostly fewer visits | R6-095, and Arcidiacono and others (AEJ Applied) from a search extract | Grocery. The direction carries over, the size may not |
| A Walmart closes | Shops near by: -5% after a month, -17% after nine, -20% after a year. Those that had competed with it did better | R6-094 | 39 closings. Such places may have been in decline |
| A rival closes | Sales rose in the shops near it | R6-096, abstract | Direction only |
| Shops short of staff shorten their hours | 25% (Ireland, winter of 2021 to 2022), 40% would consider it (UK) | Search extracts of trade surveys | Weak. Two other countries, a pandemic and an energy crisis |
| Tax holidays | 18 American states in 2026, mostly three days in early August. Households buy 45% more shoes on them (another study: spending on children's shoes +98%). One study found no drop around them, New York's own said much was moved from other weeks | R4-059, R6-048, R6-050, Michigan's Ford School 2010 | Good for the days, open for the weeks around |
| Easter | In March 2005 a family shoe chain sold 13.0% more, in April 9.9% less. All chains together: about 1.5 points | R6-043, R6-044 | One chain |
| Refund weeks | Late refunds in 2017 moved February's shoe sales | R6-045, R6-046 | The companies' own reading |
| Street fairs and closed streets | From half the usual sales to nearly three times. In one survey 89 of 104 businesses said that a festival was not good for them | Merchant surveys in Pittsburgh, Sarasota and Hamilton, search extracts | Weak, and both ways |
| A repair in a shop | 1,100 to 1,300 dollars for a usual invoice | ServiceChannel, retail benchmark 2025, from a search extract | A seller of repair software, mostly chains |
| Water in the building | 34,600 dollars for a usual claim, about 22% of claims | EM-027, one insurer | Claims, not how often a shop has one. Most of it is insured |

**We looked and did not find:** how often a small shop is shut by something that broke, how often a similar shop opens or closes near an independent shoe shop, what a rival's sale takes from it for a week, and how
often an independent shop opens late.

## What each does

**`economy`.** One timeline of slumps and good times for all shops of a run, by the lengths above. In a slump a shop like others takes 4 to 18% less at the
worst, reached slowly, and is back 6 to 24 months later. A shop has 0.3 to 1.7 times that, and one shop in ten gains. Of what is lost, 50 to 90% is
people who stay away. The rest come and choose cheaper shoes. Canada has 0.5 to 1.2 times the slump of the United States. Beside it, 12 shops in 100 see
a large employer leave within two years, 8 see one come and 8 get new homes.

**`neighbours`.** Within two years a similar shop opens near 25 shops in 100. It takes 4 to 20%, more in its first 4 to 12 weeks, and people mind prices more
while it is there. Fifteen in 100 of these openings bring people to the street instead, and 40 in 100 shut again after 8 to 36 months. Where there is a
similar shop, one closes for 20 in 100: it sells out for 5 to 12 weeks, which takes people away, and then leaves 3 to 15% more to the others. A large
shop that draws people comes for 10 in 100 and goes for 12. Similar shops also hold sales, 3 to 14 days each.

**`opening_hours`.** Shorter Sundays in 55 shops of 100, shorter days in January and February in 30, and a door that opens late or shuts early on 0 to 20% of
days, most often in a shop whose owner is careless in other things too (`owner_types`). Of those who find it shut, 30 to 70% come at another hour.

**`known_dates`.** 35 American shops of 100 have a tax holiday: 10 to 90% more people for three days (a week in some), of whom up to 80% are taken from the two
weeks on each side. Up to 20% more in the 16 days before Easter, wherever it falls. Up to 12% more in five weeks from the middle of February in 60 American
shops of 100, two weeks later in 15 years of 100. Six shops of ten have one to three fairs a year, on the same weekend each year, with 0.55 to 2 times the
people. These dates are public, so a model may be told of them, and what they do to a shop it has to learn.

**`mishaps`.** A repair that nobody planned for 0.5 to 5 times a year, 250 to 4,000 dollars and never more than a month of rent. In 6 shops of 100 a year the
building cannot be used for 2 to 14 days, and 500 to 8,000 dollars of the damage stay with the owner. **No shop pays more in all:** a usual year of it comes off
the rent, since the middle shop already pays about 40% of its sales in running costs, as the trade does (37.9%, R4-011). Only the day is new.

**All numbers of this section that are not in the table above are our assumptions.** Ranges are wide on purpose.

## What it leaves out

- **All shops of a run have one economy.** A dataset made with one seed has seen one past. A dataset for training has to be made with many seeds, or a model
  learns that one slump by heart. This matters more than any number here.
- No costs move with the times: wages, rent and what suppliers ask do not know of a slump (`price_rises` and `other_costs` go by themselves).
- A supplier does not become strict in bad times, and an owner does not see a slump coming.
- An owner does not answer a new rival by themselves. They see fewer people, as with any loss.
- People compare this shop with no price of another shop. Only how much they mind a price moves. A price from outside is the world lane's (`goods.py`).
- Longer hours before the holidays: the hours on the door are the longest of the year, so there is no late evening in December.
- `mishaps`: no stock is ruined or stolen in one night, and an owner puts nothing aside for repairs beyond their usual cushion.
- `staff_roster` and the wages know nothing of a shorter Sunday.
- `lasting_loss` stays a setting of its own. With `neighbours` on as well, a shop can have both, which is more bad luck than either says.

## What a model may know

Nothing of it is in an observed table. What a shop drew is in the manifest, under `resolved`, which no export has. **Question for the founders:** a real owner
sees the new shop across the street and hears of a recession. May Jambo be told of it, from the day on? Then it needs an observed table of its own.

## Measured

12 shops of seed 101 for a year (`REBUILT` as it was at `d9771cc`, without the staff package), 1 January 2027, computed once. Middle change of a shop:

| Setting | Visits | Units sold | Earned, stock left valued at 26 weeks, in points of sales |
| --- | --- | --- | --- |
| `economy` | 0.0% | +0.1% | -0.1 (5 shops up, 7 down) |
| `neighbours` | -0.1% | 0.0% | 0.0 (2 up, 4 down, 6 the same) |
| `opening_hours` | -0.7% | -1.1% | -0.6 (4 up, 7 down) |
| `known_dates` | +0.8% | +1.2% | +0.5 (11 up, 1 down) |
| All four | -0.7% | -1.3% | -0.7 (5 up, 7 down) |

In a year without a slump the middle shop hardly notices, as it should be: these things happen to few shops, and hard. **It is one seed and one economy.** What
a slump does to a shop is tested on made-up dates (`tests/integration/test_sim_world_the_street.py`), and measured below.

## A year in a deep slump

20 shops of two economies (seeds 803 and 880) in 2026, each with and without `economy`, everything else the same, `REBUILT` at `44e1fd10`, computed once (`scripts/realism_rebuild/slump.py`). **The two
were picked because they are bad:** of 100 economies they are the deepest and the third deepest in that year, so this is what a hard slump does and not a usual one.

| | Middle shop | All together |
| --- | ---: | ---: |
| Visitors | -7.5% | -8.1% |
| Sales in money | -7.1% | -7.8% |
| Cash at the end | -11.1% | -9.3% |
| Earned, 26 weeks, points of sales | -3.8 | |

17 of 20 earned less, three did not, and one closed that would not have. Outside, US shoe shops took 5% less in 2009 than in 2008 and 10 to 12% less in the worst months. So these two are somewhat harder than 2009.
Costs, suppliers and wages still do not move with the times.
