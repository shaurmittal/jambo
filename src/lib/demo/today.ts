/**
 * What the demo stores' Today page shows, as database rows: the daily numbers,
 * the cash outlook, the weather, the recommendations, the activity and the
 * agenda.
 *
 * Every function here is pure: the day the seed runs and the moment it runs
 * are passed in, and the same input always gives the same rows. That lets unit
 * tests check the demo data without a database. `scripts/seed/today.ts` does
 * the writing.
 *
 * The numbers and sentences come from "The demo store" in
 * docs/04-phase-1.md. The demo's third recommendation, "Add Sam on Saturday",
 * is not here on purpose: the real staffing rule makes it from the schedule.
 *
 * The seed script loads this file with plain Node, so imports are relative and
 * end in ".ts". The people and the numbers are fictional.
 */
import {
  categoryOfKind,
  type WeatherCondition,
} from "../domain/recommendation-enums.ts";
import {
  markdownPrices,
  reorderTotals,
  type MarkdownEvidence,
  type MarkdownPayload,
  type RecommendationChip,
  type ReorderEvidence,
  type ReorderPayload,
} from "../domain/recommendation-payloads.ts";
import type { Database } from "../supabase/database.types.ts";
import { addDays, daysBetween, weekdayOf } from "../time/calendar-day.ts";
import { zonedTimeToUtc } from "../time/zoned.ts";
import type { DemoStoreFacts, DemoStoreKey } from "./schedule.ts";

type Tables = Database["public"]["Tables"];
type StoreFacts = Pick<DemoStoreFacts, "storeId" | "timeZone">;

const MINUTE_MS = 60 * 1000;
const HOUR_MS = 60 * MINUTE_MS;

// ---------------------------------------------------------------------------
// What each store's rows are made from
// ---------------------------------------------------------------------------

type DayNumbers = {
  salesCents: number;
  cogsCents: number;
  missedRequests: number;
  missedCents: number;
};

type SuggestionText = {
  title: string;
  summary: string;
  chip: RecommendationChip;
  reasonsFor: string[];
  reasonsAgainst: string[];
  /** The last part of the dedupe key: what it is about. */
  slug: string;
};
type ReorderPlan = SuggestionText & {
  kind: "reorder";
  arrivesInDays: number;
  payload: Omit<ReorderPayload, "arrivesOn">;
  evidence: ReorderEvidence;
};
type MarkdownPlan = SuggestionText & {
  kind: "markdown";
  payload: MarkdownPayload;
  evidence: MarkdownEvidence;
};

type ActivityPlan = {
  when: "20 minutes ago" | "1 hour ago" | "this morning";
  actor: string;
  verb: string;
  summary: string | null;
  kind: string;
};

type TodayPlan = {
  metrics: {
    /** How many days of history, ending yesterday. */
    days: number;
    /** Sales on a normal day, from Sunday (0) to Saturday (6). */
    normalTransactions: number[];
    averageSaleCents: number;
    /** About what one missed request was worth. */
    missedRequestCents: number;
    /** Days with fixed numbers, by how many days before the seed day. */
    fixedDays: Record<number, DayNumbers>;
  };
  /**
   * The expected balance in whole dollars, for the seed day and each day after
   * it. The last one is the headline, "cash after bills due".
   */
  cashDollars: number[];
  weather: {
    condition: WeatherCondition;
    now: number;
    high: number;
    low: number;
  };
  recommendations: (ReorderPlan | MarkdownPlan)[];
  activity: ActivityPlan[];
  agenda: { title: string; detail: string; inDays: number; kind: string }[];
};

const plans: Record<DemoStoreKey, TodayPlan> = {
  northside: {
    metrics: {
      days: 60,
      // The same normal days as the hourly forecast in schedule.ts, so the
      // history and the forecast tell one story.
      normalTransactions: [52, 50, 50, 50, 50, 54, 71],
      averageSaleCents: 9500,
      missedRequestCents: 13_500,
      fixedDays: {
        // Yesterday: a margin of 46.0%.
        1: {
          salesCents: 482_000,
          cogsCents: 260_280,
          missedRequests: 9,
          missedCents: 124_000,
        },
        // The same weekday a week earlier, so yesterday is up 8%. The spec
        // gives only its sales. The rest is made up: a margin of 47%.
        8: {
          salesCents: 446_300,
          cogsCents: 236_539,
          missedRequests: 7,
          missedCents: 94_500,
        },
      },
    },
    // Sales come in every day. The drops are a supplier's bill, the rent and
    // the wages.
    cashDollars: [
      23_100, 23_700, 24_200, 21_400, 22_000, 22_700, 23_500, 24_100, 20_300,
      20_900, 21_400, 22_000, 17_200, 17_800, 18_400,
    ],
    weather: { condition: "mostly_sunny", now: 42, high: 52, low: 36 },
    recommendations: [
      {
        kind: "reorder",
        slug: "nike-air-max-90",
        title: "Reorder Nike Air Max 90",
        summary:
          "Order 12 pairs from Nike for $1,080, in the four sizes you're out of.",
        // Red is for zero stock and lost sales (docs/02-design-system.md).
        chip: { text: "7 requests · High priority", tone: "danger" },
        reasonsFor: [
          "7 customers asked for sizes you're out of in the last 10 days, and 4 left without buying.",
          "It was selling about 5 pairs a week before it sold out 6 days ago.",
        ],
        reasonsAgainst: [
          "Ties up $1,080 for about three weeks.",
          "Jambo is still calibrating, so the size split is based on only 5 weeks of sales.",
        ],
        arrivesInDays: 14,
        payload: {
          style: "Nike Air Max 90",
          supplier: "Nike",
          unitCostCents: 9000,
          sizes: [
            { size: "8.5", quantity: 2 },
            { size: "9", quantity: 4 },
            { size: "9.5", quantity: 4 },
            { size: "10", quantity: 2 },
          ],
        },
        evidence: {
          sizes: [
            { size: "8.5", onHand: 0 },
            { size: "9", onHand: 0 },
            { size: "9.5", onHand: 0 },
            { size: "10", onHand: 0 },
          ],
          requests: {
            total: 7,
            days: 10,
            leftWithoutBuying: 4,
            boughtSomethingElse: 3,
            bySize: [
              { size: "8.5", count: 1 },
              { size: "9", count: 3 },
              { size: "9.5", count: 2 },
              { size: "10", count: 1 },
            ],
          },
        },
      },
      {
        kind: "markdown",
        slug: "fall-boots",
        title: "Mark down Fall Boots 25%",
        summary: "Lower the price from $120 to $90 on all 31 pairs.",
        // Mustard is for warnings: slow stock is a worry, not yet a loss.
        chip: { text: "Stale stock · 41 days idle", tone: "warning" },
        reasonsFor: [
          "31 pairs have not sold in 41 days.",
          "Spring stock arrives in about 5 weeks and needs the shelf space and the cash.",
        ],
        reasonsAgainst: [
          "You give up $30 a pair, $930 in total, on pairs that might have sold at full price.",
          "Jambo has no markdown history for this store yet, so 25% is a starting point. 15% may be enough.",
        ],
        payload: {
          style: "Fall Boots",
          percentOff: 25,
          originalPriceCents: 12_000,
          units: 31,
        },
        evidence: {
          daysWithoutSale: 41,
          unitsOnShelf: 31,
          // Eight weeks. 41 idle days make the last five whole weeks empty,
          // and the last sale falls in the week before them.
          weeklyUnitsSold: [6, 3, 1, 0, 0, 0, 0, 0],
          nextStockInWeeks: 5,
        },
      },
    ],
    activity: [
      {
        when: "20 minutes ago",
        actor: "Priya",
        verb: "logged a request for a size 9 Air Max.",
        summary: "The customer took the Samba instead.",
        kind: "demand_request",
      },
      {
        when: "1 hour ago",
        actor: "Diego",
        verb: "received 12 pairs of Hoka Clifton 9 by voice.",
        summary: null,
        kind: "stock_received",
      },
      {
        when: "this morning",
        actor: "4 customers",
        verb: "were texted that their size is back in.",
        summary: null,
        kind: "customers_texted",
      },
    ],
    agenda: [
      {
        title: "5 weeks",
        detail: "until spring stock arrives and needs the shelf.",
        inDays: 35,
        kind: "stock_arrival",
      },
    ],
  },
  // Only here so the tests can prove that stores cannot see each other, and
  // that staff cannot read what is for owners. Every number is made up, and
  // differs from Northside's so a mix-up would show.
  lakeshore: {
    metrics: {
      days: 14,
      // 5 sales an hour while the store is open, as in its forecast.
      normalTransactions: [25, 45, 45, 45, 45, 45, 45],
      averageSaleCents: 8000,
      missedRequestCents: 11_000,
      fixedDays: {},
    },
    cashDollars: [
      8400, 8700, 9000, 9300, 7600, 7900, 8200, 8500, 8800, 5300, 5500, 5700,
      5900, 6000, 6200,
    ],
    weather: { condition: "partly_cloudy", now: 31, high: 35, low: 24 },
    recommendations: [
      {
        kind: "markdown",
        slug: "canvas-jackets",
        title: "Mark down Canvas Jackets 20%",
        summary: "Lower the price from $100 to $80 on all 12 jackets.",
        chip: { text: "Stale stock · 28 days idle", tone: "warning" },
        reasonsFor: ["12 jackets have not sold in 28 days."],
        reasonsAgainst: [
          "You give up $20 a jacket, $240 in total, on jackets that might have sold at full price.",
        ],
        payload: {
          style: "Canvas Jackets",
          percentOff: 20,
          originalPriceCents: 10_000,
          units: 12,
        },
        evidence: {
          daysWithoutSale: 28,
          unitsOnShelf: 12,
          weeklyUnitsSold: [4, 3, 2, 1, 0, 0, 0, 0],
          nextStockInWeeks: 3,
        },
      },
    ],
    activity: [
      {
        when: "1 hour ago",
        actor: "Jules",
        verb: "logged a request for a medium rain shell.",
        summary: null,
        kind: "demand_request",
      },
    ],
    agenda: [
      {
        title: "3 weeks",
        detail: "until the new rain shells arrive.",
        inDays: 21,
        kind: "stock_arrival",
      },
    ],
  },
};

// ---------------------------------------------------------------------------
// The daily numbers
// ---------------------------------------------------------------------------

// What makes one day differ from the next. Each list repeats from its start
// when it runs out. The lengths (11, 5 and 9) share no factor with each other
// or with the 7 days of a week, so the days do not visibly repeat.

/** How far sales are above or below a normal day, in percent. Sums to 0. */
const SALES_CHANGE_PCT = [0, 4, -3, 6, -5, 2, -2, 5, -4, 1, -4];
/** What the goods cost, in percent of sales: margins of 45% to 49%. */
const COST_PCT = [52, 53, 51, 55, 52];
/** Requests that could not be met. Some days have none. */
const MISSED_REQUESTS = [4, 0, 6, 3, 8, 0, 5, 2, 7];

/** The day the lists above are counted from. Any day before the demo works. */
const COUNT_FROM = "2020-01-01";

/**
 * A day without fixed numbers. It depends on the calendar day and not on the
 * seed day, so history stays the same when the seed runs again tomorrow.
 */
function ordinaryDay(day: string, metrics: TodayPlan["metrics"]): DayNumbers {
  const dayNumber = daysBetween(COUNT_FROM, day);
  const pick = (list: number[]) => list[dayNumber % list.length];

  const normalCents =
    metrics.normalTransactions[weekdayOf(day)] * metrics.averageSaleCents;
  const salesCents = Math.round(
    (normalCents * (100 + pick(SALES_CHANGE_PCT))) / 100,
  );
  const missedRequests = pick(MISSED_REQUESTS);
  return {
    salesCents,
    cogsCents: Math.round((salesCents * pick(COST_PCT)) / 100),
    missedRequests,
    missedCents: missedRequests * metrics.missedRequestCents,
  };
}

/** Oldest day first, up to yesterday. The seed day has not finished yet. */
function buildDailyMetrics(
  { metrics }: TodayPlan,
  seedDay: string,
  store_id: string,
) {
  return Array.from({ length: metrics.days }, (_, index) => {
    const daysAgo = metrics.days - index;
    const business_date = addDays(seedDay, -daysAgo);
    const numbers =
      metrics.fixedDays[daysAgo] ?? ordinaryDay(business_date, metrics);
    const transactions = Math.round(
      numbers.salesCents / metrics.averageSaleCents,
    );
    return {
      store_id,
      business_date,
      sales_cents: numbers.salesCents,
      cogs_cents: numbers.cogsCents,
      transactions,
      // About one sale in five has a second item.
      units: Math.round(transactions * 1.2),
      missed_demand_cents: numbers.missedCents,
      missed_demand_requests: numbers.missedRequests,
      // Not known. Nothing reads it in Phase 1, and an invented number would
      // disagree with the schedule.
      labor_cost_cents: null,
    } satisfies Tables["daily_store_metrics"]["Insert"];
  });
}

// ---------------------------------------------------------------------------
// The rest of the page
// ---------------------------------------------------------------------------

function buildCashOutlook(
  { cashDollars }: TodayPlan,
  seedDay: string,
  store_id: string,
) {
  const daily_points = cashDollars.map((dollars, index) => ({
    date: addDays(seedDay, index),
    balanceCents: dollars * 100,
  }));
  return {
    store_id,
    as_of_date: seedDay,
    horizon_days: daily_points.length - 1,
    cash_after_bills_cents: daily_points[daily_points.length - 1].balanceCents,
    daily_points,
  } satisfies Tables["cash_outlook"]["Insert"];
}

/** What the action moves, and its payload with the dates filled in. */
function actionOf(plan: ReorderPlan | MarkdownPlan, seedDay: string) {
  if (plan.kind === "reorder") {
    const payload: ReorderPayload = {
      ...plan.payload,
      arrivesOn: addDays(seedDay, plan.arrivesInDays),
    };
    return { payload, impact_cents: reorderTotals(payload).costCents };
  }
  const { payload } = plan;
  return { payload, impact_cents: markdownPrices(payload).givenUpTotalCents };
}

function buildRecommendation(
  plan: ReorderPlan | MarkdownPlan,
  seedDay: string,
  store_id: string,
) {
  return {
    store_id,
    kind: plan.kind,
    category: categoryOfKind[plan.kind],
    title: plan.title,
    summary: plan.summary,
    metrics: { chip: plan.chip },
    reasons_for: plan.reasonsFor,
    reasons_against: plan.reasonsAgainst,
    evidence: plan.evidence,
    ...actionOf(plan, seedDay),
    confidence: "early" as const,
    status: "pending" as const,
    for_date: seedDay,
    // A seeded card does not run out.
    expires_at: null,
    dedupe_key: `${plan.kind}:${seedDay}:${plan.slug}`,
    generated_by: "seed" as const,
    generator_version: null,
  } satisfies Tables["recommendations"]["Insert"];
}

/**
 * The moment an event happened. "This morning" is 9 AM at the store. When that
 * is less than 2 hours ago, or still to come, it is 3 hours ago instead, so
 * the event is never in the future and stays the oldest of the three.
 */
function momentOf(
  when: ActivityPlan["when"],
  seedDay: string,
  now: Date,
  timeZone: string,
): Date {
  const before = (ms: number) => new Date(now.getTime() - ms);
  if (when === "20 minutes ago") return before(20 * MINUTE_MS);
  if (when === "1 hour ago") return before(HOUR_MS);
  const nineAm = zonedTimeToUtc(seedDay, "09:00", timeZone);
  return nineAm <= before(2 * HOUR_MS) ? nineAm : before(3 * HOUR_MS);
}

/**
 * One store's demo rows for the Today page, with the column names of the
 * database. No row has an id: the writer works those out.
 *
 * `seedDay` is a calendar day in the store's time zone. `now` is only used for
 * when the activity happened and when the weather was fetched.
 */
export function buildDemoToday(
  storeKey: DemoStoreKey,
  seedDay: string,
  now: Date,
  { storeId, timeZone }: StoreFacts,
) {
  const plan = plans[storeKey];
  const { condition, now: tempNow, high, low } = plan.weather;
  return {
    dailyMetrics: buildDailyMetrics(plan, seedDay, storeId),
    cashOutlook: [buildCashOutlook(plan, seedDay, storeId)],
    weather: [
      {
        store_id: storeId,
        forecast_date: seedDay,
        condition,
        temp_now_f: tempNow,
        temp_high_f: high,
        temp_low_f: low,
        fetched_at: now.toISOString(),
      } satisfies Tables["weather_daily"]["Insert"],
    ],
    recommendations: plan.recommendations.map((row) =>
      buildRecommendation(row, seedDay, storeId),
    ),
    activity: plan.activity.map(
      ({ when, actor, verb, summary, kind }) =>
        ({
          store_id: storeId,
          occurred_at: momentOf(when, seedDay, now, timeZone).toISOString(),
          actor_name: actor,
          verb,
          summary,
          kind,
        }) satisfies Tables["activity_events"]["Insert"],
    ),
    agenda: plan.agenda.map(
      ({ title, detail, inDays, kind }) =>
        ({
          store_id: storeId,
          title,
          detail,
          due_on: addDays(seedDay, inDays),
          kind,
        }) satisfies Tables["agenda_items"]["Insert"],
    ),
  };
}
