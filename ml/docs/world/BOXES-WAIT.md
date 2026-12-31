# Boxes that wait until somebody has the time

Without this a delivery is on the shelf before the first shopper of the day. The code is `world/boxes_wait.py`, the setting is `boxes_wait`, and it needs
[`busy_floor`](BUSY-FLOOR.md).

**Every number below is our assumption.** The evidence lane looked for the time from the door to the shelf and found nothing usable (R1, section 2.7).
None comes from a dataset. **It is off by default.**

## How it works

1. **Opening, checking, tagging and shelving a box takes minutes,** more for more sizes and more pairs.
2. **It is done in the time that no shopper needs.** A part of the free time of everybody on the floor goes to boxes. On a full day there is none.
3. **The oldest box is first,** and work that has begun goes on the next day. After some days somebody opens it whatever happens.
4. **Until then the shoes are in the building and nobody can buy them.** The hidden table `waiting_boxes` has when each box landed and when it was on the
   shelf.
5. **The record says what the shop's habit says.** A third of the shops book a box in when it lands. Then the record has units that no shelf has, and
   a shopper leaves without a shoe that the system says is there. The others type it in as they unpack.
6. **The owner sees the boxes that stand there.** In a shop that types in later they count them with what is on order, and do not buy the same shoe twice.
   The bill is laid beside what came only once that is typed in.

## What a shop draws

| What | Range | Drawn | Why this range |
| --- | --- | --- | --- |
| Each size on the slip | 0.5 to 3 minutes | By ratio | |
| Each pair or piece | 0.4 to 2 minutes | By ratio | From a shoebox put on a shelf to a shirt that is steamed, tagged and hung |
| Free time that goes to boxes | 20 to 80% | Evenly | The rest is cleaning, the window and waiting for the next shopper |
| Books a box in at the door | 35% of shops | | |
| Waits at most | 5 to 21 days | Evenly | |

## What it does not do

- **Nobody comes in early or stays late to unpack.** In life that is what many shops do before a holiday.
- **Nobody opens the box with the hit first.** They are opened in the order they came.
- **A shopper is not told that it is in the back.** In a small shop somebody may go and look.
- **The code knows a box for each size and not one carton with many sizes,** so a delivery of twelve sizes is twelve small boxes that wait in a row.
