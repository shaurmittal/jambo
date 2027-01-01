/** What customers asked Northside for and could not get, for the last 30 days. */
import { addDays, weekdayOf } from "../time/calendar-day.ts";
import { timeOfMinutes, zonedTimeToUtc } from "../time/zoned.ts";
import {
  diceFor,
  type MakeId,
  pickWeighted,
  type Row,
  type RowWithId,
  sum,
} from "./catalog-helpers.ts";
import type { DemoShift } from "./catalog-money.ts";
import type { WantedPlan } from "./catalog-plan.ts";

/** How many days back the requests go. */
export const REQUEST_DAYS = 30;

const AIR_MAX = "Nike Air Max 90";
const SAMBA = "Adidas Samba OG";

/**
 * The six Air Max requests before today. Priya's, made today, is the seventh.
 * Together they are the ones on the reorder card: one 8.5, three 9, two 9.5
 * and one 10, where 4 left and 3 bought something else.
 */
const airMaxRequests = [
  { size: "9", outcome: "left", instead: null },
  { size: "9.5", outcome: "bought_other", instead: "Nike Air Force 1" },
  { size: "10", outcome: "left", instead: null },
  { size: "8.5", outcome: "left", instead: null },
  { size: "9", outcome: "bought_other", instead: "Nike Pegasus 41" },
  { size: "9.5", outcome: "left", instead: null },
] as const;

/** The six are spread over the last so many days, so all are within 10. */
const AIR_MAX_DAYS = 8;

/** How many customers were texted this morning that the Samba is back. */
const SAMBA_WAITING = 4;

/** One thing a customer may have asked for on a day. */
type Asked = {
  plan: WantedPlan;
  style: string;
  size: string;
  cents: number;
  weight: number;
};

type DayOfRequests = { daysAgo: number; count: number; cents: number };

/**
 * Picks `count` things whose prices add up to exactly `cents`. All but the last
 * two are picked freely. The last two are a pair that fills the rest, and if
 * there is no such pair it starts over.
 */
function pickForTotal(
  pool: readonly Asked[],
  count: number,
  cents: number,
  dice: () => number,
): Asked[] | null {
  if (count === 0) return cents === 0 ? [] : null;
  if (count === 1)
    return pool.filter((item) => item.cents === cents).slice(0, 1);
  for (let attempt = 0; attempt < 400; attempt += 1) {
    const free = Array.from({ length: count - 2 }, () =>
      pickWeighted(pool, (item) => item.weight, dice),
    );
    const rest = cents - sum(free.map((item) => item.cents));
    const pairs = pool.flatMap((first) =>
      pool
        .filter((second) => first.cents + second.cents === rest)
        .map((second) => [first, second]),
    );
    if (pairs.length === 0) continue;
    const pair = pickWeighted(
      pairs,
      ([first, second]) => first.weight * second.weight,
      dice,
    );
    return [...free, ...pair];
  }
  return null;
}

/** Which day each of the six Air Max requests falls on: days ago to how many. */
function placeAirMax(days: readonly DayOfRequests[]): Map<number, number> {
  const placed = new Map<number, number>();
  let left: number = airMaxRequests.length;
  // Never more than two a day, and always room for the two that fill up a day.
  for (const perDay of [1, 2]) {
    for (const { daysAgo, count } of days) {
      if (left === 0) return placed;
      const already = placed.get(daysAgo) ?? 0;
      if (daysAgo > AIR_MAX_DAYS || already >= perDay) continue;
      if (count - already < 3) continue;
      placed.set(daysAgo, already + 1);
      left -= 1;
    }
  }
  if (left > 0) throw new Error("No room for the Air Max requests");
  return placed;
}

/** What a customer may take instead. None of these run out of common sizes. */
const alternatives = {
  sneakers: ["Adidas Stan Smith", "New Balance 9060", "Nike Court Vision Low"],
  running: ["Brooks Adrenaline GTS", "Brooks Glycerin 22", "Hoka Bondi 9"],
  boots: ["Chelsea Boots", "UGG Neumel"],
};

/** What became of a customer, for the requests without a fixed outcome. */
function outcomeOf(
  { plan, style }: Asked,
  dice: () => number,
): Pick<Row<"demand_requests">, "outcome"> & { instead: string | null } {
  const roll = dice();
  if (roll < 0.3) {
    const options = alternatives[plan.like].filter((name) => name !== style);
    return {
      outcome: "bought_other",
      instead: options[Math.floor(dice() * options.length)],
    };
  }
  // Nobody waits for something the store does not carry.
  const waits = roll > 0.75 && plan.priceDollars === undefined;
  return { outcome: waits ? "will_wait" : "left", instead: null };
}

/**
 * The requests of the last 30 days, oldest first. For every day, how many
 * there are and what they add up to are exactly that day's
 * `missed_demand_requests` and `missed_demand_cents` in the daily metrics.
 * Each one is worth the price of what was asked for. Today has one request, the
 * one in Today's activity, at the same moment.
 */
export function buildRequests({
  wanted,
  styles,
  metrics,
  shifts,
  today,
  seedDay,
  storeId: store_id,
  timeZone,
  makeId,
}: {
  wanted: readonly WantedPlan[];
  styles: readonly RowWithId<"styles">[];
  metrics: readonly Row<"daily_store_metrics">[];
  /** One week of shifts, so that a request is logged by someone at work. */
  shifts: readonly DemoShift[];
  /** The "logged a request" event in Today's activity. */
  today: Pick<Row<"activity_events">, "occurred_at" | "actor_name">;
  seedDay: string;
  storeId: string;
  timeZone: string;
  makeId: MakeId;
}): RowWithId<"demand_requests">[] {
  const styleNamed = new Map(styles.map((style) => [style.name, style]));
  const airMax = styleNamed.get(AIR_MAX);
  if (!airMax) throw new Error(`No demo style ${AIR_MAX}`);

  const days = Array.from({ length: REQUEST_DAYS }, (_, index) => {
    const day = addDays(seedDay, -1 - index);
    const row = metrics.find((metric) => metric.business_date === day);
    if (!row) throw new Error(`No daily metrics for ${day}`);
    return {
      day,
      daysAgo: index + 1,
      count: row.missed_demand_requests,
      cents: row.missed_demand_cents,
    };
  });
  const airMaxOn = placeAirMax(days);
  let airMaxUsed = 0;
  let sambaWaiting = SAMBA_WAITING;

  // Newest day first, so that the customers still waiting for the Samba are
  // the last ones who asked.
  const perDay = days.map(({ day, daysAgo, count, cents }) => {
    const dice = diceFor(`requests ${day}`);
    const fixed = airMaxRequests
      .slice(airMaxUsed, airMaxUsed + (airMaxOn.get(daysAgo) ?? 0))
      .map((request) => ({
        ...request,
        style: AIR_MAX,
        cents: airMax.price_cents,
      }));
    airMaxUsed += fixed.length;

    const pool = wanted.flatMap((plan) =>
      daysAgo > plan.from || daysAgo < plan.to
        ? []
        : plan.sizes.map((size) => ({
            plan,
            style: plan.style,
            size,
            weight: plan.weight,
            cents:
              plan.priceDollars !== undefined
                ? plan.priceDollars * 100
                : (styleNamed.get(plan.style)?.price_cents ?? 0),
          })),
    );
    const picked = pickForTotal(
      pool,
      count - fixed.length,
      cents - sum(fixed.map((item) => item.cents)),
      dice,
    );
    if (!picked) {
      throw new Error(
        `No set of ${count} requests adds up to ${cents} cents on ${day}. Check the prices in catalog-plan.ts against the daily metrics in today.ts.`,
      );
    }

    const asked = [
      ...fixed,
      ...picked.map((item) => {
        if (item.style !== SAMBA) {
          return { ...item, ...outcomeOf(item, dice) };
        }
        sambaWaiting -= 1;
        return {
          ...item,
          outcome:
            sambaWaiting >= 0 ? ("will_wait" as const) : ("left" as const),
          instead: null,
        };
      }),
    ];

    const onFloor = shifts.filter(({ weekday }) => weekday === weekdayOf(day));
    return asked
      .map((item) => {
        const shift = onFloor[Math.floor(dice() * onFloor.length)];
        // Not in the first or the last quarter of an hour of the shift.
        const minutes = 15 + Math.floor(dice() * (shift.lengthMinutes - 30));
        return {
          ...item,
          by: shift.firstName,
          time: timeOfMinutes(shift.startMinutes + minutes),
        };
      })
      .sort((a, b) => a.time.localeCompare(b.time))
      .map(
        (
          { style, size, cents: value_cents, outcome, instead, by, time },
          place,
        ) =>
          ({
            id: makeId("demand_requests", store_id, day, place),
            store_id,
            requested_at: zonedTimeToUtc(day, time, timeZone).toISOString(),
            style_id: styleNamed.get(style)?.id ?? null,
            style_name: style,
            size,
            outcome,
            bought_instead: instead,
            value_cents,
            logged_by_name: by,
          }) satisfies RowWithId<"demand_requests">,
      );
  });

  const priyas = {
    id: makeId("demand_requests", store_id, seedDay, 0),
    store_id,
    requested_at: today.occurred_at,
    style_id: airMax.id,
    style_name: AIR_MAX,
    size: "9",
    outcome: "bought_other",
    bought_instead: SAMBA,
    value_cents: airMax.price_cents,
    logged_by_name: today.actor_name,
  } satisfies RowWithId<"demand_requests">;

  return [...perDay.reverse().flat(), priyas];
}
