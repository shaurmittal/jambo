import { describe, expect, test } from "vitest";
import { summarizeLabor } from "../domain/labor";
import type { MarkdownEvidence } from "../domain/recommendation-payloads";
import { addDays, daysBetween } from "../time/calendar-day";
import { businessDayOf, utcToZoned, weekBounds } from "../time/zoned";
import { idFor } from "../../../scripts/seed/ids";
import { demoStores } from "./accounts";
import { buildDemoCatalog, type DemoCatalog } from "./catalog";
import { addMonths, spread, sum } from "./catalog-helpers";
import { northsideWanted } from "./catalog-plan-orders";
import {
  buildDemoSchedule,
  type DemoStoreFacts,
  type DemoStoreKey,
  demoWeeks,
} from "./schedule";
import { buildDemoToday } from "./today";

// Proves that the demo catalogue tells the same story as Today and Schedule.
// The expected numbers come from docs/04-phase-1.md ("The demo store") and from
// the sums written next to them, never from running the code.

// ---------------------------------------------------------------------------
// The stores and the days
// ---------------------------------------------------------------------------

const hours = (
  [opensAt, closesAt]: [string, string],
  [sundayOpensAt, sundayClosesAt]: [string, string],
) =>
  [0, 1, 2, 3, 4, 5, 6].map((weekday) => ({
    weekday,
    opensAt: weekday === 0 ? sundayOpensAt : opensAt,
    closesAt: weekday === 0 ? sundayClosesAt : closesAt,
    isClosed: false,
  }));

const facts: Record<DemoStoreKey, DemoStoreFacts> = {
  northside: {
    storeId: demoStores.northside.storeId,
    timeZone: "America/New_York",
    weekStartsOn: 1,
    openingHours: hours(["10:00", "20:00"], ["11:00", "18:00"]),
  },
  lakeshore: {
    storeId: demoStores.lakeshore.storeId,
    timeZone: "America/Chicago",
    weekStartsOn: 1,
    openingHours: hours(["10:00", "19:00"], ["12:00", "17:00"]),
  },
};

/** Seven weekdays in a row, both clock changes, and two ends of a month. */
const SEED_DAYS = [
  "2027-01-02",
  "2027-01-03",
  "2027-01-04",
  "2027-01-05",
  "2027-01-06",
  "2027-01-07",
  "2027-01-08",
  "2027-01-31",
  "2027-03-01",
  "2027-03-14",
  "2027-11-07",
];
const SEED_DAY = SEED_DAYS[0];

function build(seedDay: string, key: DemoStoreKey = "northside") {
  // 2 or 3 PM in Columbus, 1 or 2 PM in Chicago.
  const now = new Date(`${seedDay}T19:00:00.000Z`);
  const store = facts[key];
  return {
    now,
    catalog: buildDemoCatalog(key, seedDay, now, store, idFor),
    today: buildDemoToday(key, seedDay, now, store),
    daysAgo: (day: string) => daysBetween(day, seedDay),
  };
}

function styleNamed(catalog: DemoCatalog, name: string) {
  const style = catalog.styles.find((row) => row.name === name);
  if (!style) throw new Error(`No style ${name}`);
  const ofStyle = (row: { style_id?: string | null }) =>
    row.style_id === style.id;
  const variants = catalog.variants.filter(ofStyle);
  return {
    style,
    variants,
    onHand: sum(variants.map((row) => row.on_hand)),
    sold28: sum(variants.map((row) => row.sold_last_28_days)),
    onHandIn: (size: string) =>
      variants.find((row) => row.size === size)?.on_hand,
    weeks: catalog.style_weekly_sales
      .filter(ofStyle)
      .toSorted((a, b) => a.week_start_date.localeCompare(b.week_start_date))
      .map((row) => row.units),
    requests: catalog.demand_requests.filter(ofStyle),
    orderLines: catalog.purchase_order_lines.filter(ofStyle),
  };
}

const supplierOf = (catalog: DemoCatalog, supplierId: string | null) =>
  catalog.suppliers.find((row) => row.id === supplierId);

const ordersWith = (catalog: DemoCatalog, styleName: string) => {
  const ids = styleNamed(catalog, styleName).orderLines.map(
    (line) => line.purchase_order_id,
  );
  return catalog.purchase_orders.filter((order) => ids.includes(order.id));
};

// ---------------------------------------------------------------------------
// The two stories on the recommendation cards
// ---------------------------------------------------------------------------

describe.each(SEED_DAYS)("seeding on %s", (seedDay) => {
  const { now, catalog, today, daysAgo } = build(seedDay);

  test("the Air Max 90 is out in the four sizes of the reorder", () => {
    const airMax = styleNamed(catalog, "Nike Air Max 90");
    expect(airMax.style.unit_cost_cents).toBe(9000);
    for (const size of ["8.5", "9", "9.5", "10"]) {
      expect(airMax.onHandIn(size), size).toBe(0);
    }
    const nike = supplierOf(catalog, airMax.style.supplier_id);
    expect(nike).toMatchObject({ name: "Nike", lead_time_days: 14 });
    // The suggested order is $1,080 and must be one Nike accepts.
    expect(nike?.minimum_order_cents).toBeLessThanOrEqual(108_000);

    // About 5 a week until it sold out 6 days ago, in the week of the last
    // 7 days. Before that, 5 weeks of sales.
    expect(daysAgo(airMax.style.last_sold_on)).toBe(6);
    expect(airMax.weeks.filter((units) => units > 0)).toHaveLength(6);
    expect(sum(airMax.weeks.slice(6, 11)) / 5).toBe(5);
    // What came in is what was sold and what is left.
    const received = sum(airMax.orderLines.map((row) => row.received_quantity));
    expect(received).toBe(sum(airMax.weeks) + airMax.onHand);
    // Nothing is on its way, or the suggestion would make no sense.
    expect(airMax.orderLines.map((row) => row.quantity)).toEqual(
      airMax.orderLines.map((row) => row.received_quantity),
    );
  });

  test("the Air Max 90 requests are the ones on the reorder card", () => {
    const { requests } = styleNamed(catalog, "Nike Air Max 90");
    expect(requests).toHaveLength(7);
    const bySize = (size: string) =>
      requests.filter((row) => row.size === size).length;
    expect(["8.5", "9", "9.5", "10"].map(bySize)).toEqual([1, 3, 2, 1]);
    const outcomes = requests.map((row) => row.outcome);
    expect(outcomes.filter((outcome) => outcome === "left")).toHaveLength(4);
    expect(
      outcomes.filter((outcome) => outcome === "bought_other"),
    ).toHaveLength(3);
    for (const { requested_at } of requests) {
      const day = businessDayOf(
        new Date(requested_at),
        facts.northside.timeZone,
      );
      expect(daysAgo(day)).toBeLessThan(10);
    }

    // Priya's, at the very moment of the event in Today's activity.
    const event = today.activity.find((row) => row.kind === "demand_request");
    expect(requests.at(-1)).toMatchObject({
      requested_at: event?.occurred_at,
      size: "9",
      outcome: "bought_other",
      bought_instead: "Adidas Samba OG",
      logged_by_name: "Priya",
    });
  });

  test("the Fall Boots match the markdown card", () => {
    const boots = styleNamed(catalog, "Fall Boots");
    expect(boots.style.price_cents).toBe(12_000);
    expect(boots.onHand).toBe(31);
    expect(boots.sold28).toBe(0);
    expect(daysAgo(boots.style.last_sold_on)).toBe(41);

    const card = today.recommendations.find((row) => row.kind === "markdown");
    const evidence = card?.evidence as MarkdownEvidence;
    expect(boots.weeks.slice(-8)).toEqual(evidence.weeklyUnitsSold);
    expect(boots.weeks.slice(-8)).toEqual([6, 3, 1, 0, 0, 0, 0, 0]);
  });

  test("spring stock arrives in 5 weeks, on the day on Today's agenda", () => {
    const spring = catalog.purchase_orders.filter(
      (order) => order.expected_on === addDays(seedDay, 35),
    );
    expect(spring).toHaveLength(1);
    expect(spring[0]).toMatchObject({ status: "sent", received_on: null });
    expect(today.agenda[0].due_on).toBe(spring[0].expected_on);
  });

  test("12 pairs of Hoka Clifton 9 were received today, and are on the shelf", () => {
    const clifton = styleNamed(catalog, "Hoka Clifton 9");
    const [order, ...others] = ordersWith(catalog, "Hoka Clifton 9");
    expect(others).toEqual([]);
    expect(order).toMatchObject({ status: "received", received_on: seedDay });
    expect(sum(clifton.orderLines.map((line) => line.received_quantity))).toBe(
      12,
    );
    for (const line of clifton.orderLines) {
      expect(clifton.onHandIn(line.size)).toBeGreaterThanOrEqual(
        line.received_quantity,
      );
    }
  });

  test("4 customers are waiting for the Samba that came back in", () => {
    const samba = styleNamed(catalog, "Adidas Samba OG");
    const waiting = samba.requests.filter((row) => row.outcome === "will_wait");
    expect(waiting).toHaveLength(4);
    const [order] = ordersWith(catalog, "Adidas Samba OG");
    for (const { requested_at, size } of waiting) {
      const day = businessDayOf(
        new Date(requested_at),
        facts.northside.timeZone,
      );
      expect(day < (order.received_on ?? "")).toBe(true);
      expect(samba.onHandIn(size ?? "")).toBeGreaterThan(0);
    }
  });

  // -------------------------------------------------------------------------
  // The daily numbers
  // -------------------------------------------------------------------------

  test("weekly sales and their cost agree with the daily numbers", () => {
    const costOf = new Map(
      catalog.styles.map((row) => [row.id, row.unit_cost_cents]),
    );
    const starts = [
      ...new Set(catalog.style_weekly_sales.map((row) => row.week_start_date)),
    ];
    expect(starts).toHaveLength(12);
    let compared = 0;
    for (const start of starts) {
      const rows = catalog.style_weekly_sales.filter(
        (row) => row.week_start_date === start,
      );
      const sales = sum(rows.map((row) => row.sales_cents));
      const cost = sum(
        rows.map((row) => row.units * (costOf.get(row.style_id) ?? 0)),
      );
      // The daily numbers have margins of 45% to 49%.
      expect(1 - cost / sales).toBeGreaterThan(0.45);
      expect(1 - cost / sales).toBeLessThan(0.49);

      const days = today.dailyMetrics.filter(
        (row) =>
          row.business_date >= start && row.business_date < addDays(start, 7),
      );
      if (days.length < 7) continue;
      compared += 1;
      const recorded = sum(days.map((row) => row.sales_cents));
      const recordedUnits = sum(days.map((row) => row.units));
      expect(Math.abs(sales / recorded - 1)).toBeLessThan(0.08);
      expect(
        Math.abs(sum(rows.map((row) => row.units)) / recordedUnits - 1),
      ).toBeLessThan(0.08);
    }
    // 60 days of daily numbers hold 8 full weeks.
    expect(compared).toBe(8);
  });

  test("units sold in 28 days are the last four weeks, and dates agree", () => {
    for (const { name } of catalog.styles) {
      const { style, weeks, sold28 } = styleNamed(catalog, name);
      expect(sold28, name).toBe(sum(weeks.slice(-4)));
      // The last week with a sale is the one holding the last day sold.
      const weeksAgo = Math.floor((daysAgo(style.last_sold_on) - 1) / 7);
      expect(
        weeks.toReversed().findIndex((units) => units > 0),
        name,
      ).toBe(weeksAgo);
    }
  });

  test("the requests of each day are that day's missed demand", () => {
    for (let ago = 1; ago <= 30; ago += 1) {
      const day = addDays(seedDay, -ago);
      const metrics = today.dailyMetrics.find(
        (row) => row.business_date === day,
      );
      const requests = catalog.demand_requests.filter(
        (row) =>
          businessDayOf(
            new Date(row.requested_at),
            facts.northside.timeZone,
          ) === day,
      );
      expect(requests.length, day).toBe(metrics?.missed_demand_requests);
      expect(sum(requests.map((row) => row.value_cents ?? 0)), day).toBe(
        metrics?.missed_demand_cents,
      );
      if (ago === 1) {
        expect(requests).toHaveLength(9);
        expect(sum(requests.map((row) => row.value_cents ?? 0))).toBe(124_000);
      }
    }
  });

  test("a request is worth the price, for a size that was out, in open hours", () => {
    const priceOf = new Map(catalog.styles.map((row) => [row.id, row]));
    for (const row of catalog.demand_requests) {
      expect(new Date(row.requested_at) <= now).toBe(true);
      const style = row.style_id ? priceOf.get(row.style_id) : null;
      if (style) {
        expect(row.style_name).toBe(style.name);
        expect(row.value_cents).toBe(style.price_cents);
      }
      expect(row.bought_instead !== null).toBe(row.outcome === "bought_other");

      const { day, minutes } = utcToZoned(
        new Date(row.requested_at),
        facts.northside.timeZone,
      );
      if (day !== seedDay) {
        expect(minutes).toBeGreaterThanOrEqual(10 * 60);
        expect(minutes).toBeLessThan(20 * 60);
      }
      if (!style) continue;
      // Either there is still none, or an order brought some in since.
      const { onHandIn, style: asked } = styleNamed(catalog, style.name);
      const cameInSince = ordersWith(catalog, asked.name).some(
        (order) => order.received_on !== null && order.received_on > day,
      );
      expect(
        onHandIn(row.size ?? "") === 0 || cameInSince,
        `${asked.name} ${row.size} on ${day}`,
      ).toBe(true);
    }
  });

  test("no style but the Air Max is asked for as often with no order coming", () => {
    for (const { name } of catalog.styles) {
      if (name === "Nike Air Max 90") continue;
      const comingOrJustIn = ordersWith(catalog, name).some(
        (order) =>
          order.status !== "received" || daysAgo(order.received_on ?? "") < 10,
      );
      if (comingOrJustIn) continue;
      const recent = styleNamed(catalog, name).requests.filter(
        (row) => now.getTime() - Date.parse(row.requested_at) < 10 * 864e5,
      );
      expect(recent.length, name).toBeLessThan(7);
    }
  });

  // -------------------------------------------------------------------------
  // Money
  // -------------------------------------------------------------------------

  test("the bills of the next 14 days explain the cash outlook", () => {
    const points = today.cashOutlook[0].daily_points;
    const upcoming = catalog.bills.filter(
      (bill) => bill.due_on >= seedDay && bill.due_on <= addDays(seedDay, 14),
    );
    expect(
      upcoming
        .toSorted((a, b) => a.due_on.localeCompare(b.due_on))
        .map((bill) => [daysBetween(seedDay, bill.due_on), bill.kind]),
    ).toEqual([
      [3, "supplier"],
      [8, "rent"],
      [12, "wages"],
    ]);
    // On a day without a bill the balance rises by $400 to $800. Without its
    // bill, a day with one rises by as much.
    for (let day = 1; day <= 14; day += 1) {
      const change = points[day].balanceCents - points[day - 1].balanceCents;
      const due = upcoming.filter((bill) => bill.due_on === points[day].date);
      const rise = change + sum(due.map((bill) => bill.amount_cents));
      expect(rise, `day ${day}`).toBeGreaterThanOrEqual(40_000);
      expect(rise, `day ${day}`).toBeLessThanOrEqual(80_000);
    }
  });

  test("no bill is overdue, and a supplier's bill is for an order that came", () => {
    for (const bill of catalog.bills) {
      expect(bill.paid_on !== null, bill.payee).toBe(bill.due_on < seedDay);
      if (bill.kind !== "supplier") continue;
      const order = catalog.purchase_orders.find(
        (row) => row.id === bill.purchase_order_id,
      );
      const supplier = supplierOf(catalog, bill.supplier_id ?? null);
      expect(order?.supplier_id).toBe(supplier?.id);
      expect(bill.due_on).toBe(
        addDays(order?.received_on ?? "", supplier?.payment_terms_days ?? 0),
      );
      const lines = catalog.purchase_order_lines.filter(
        (line) => line.purchase_order_id === order?.id,
      );
      expect(bill.amount_cents).toBe(
        sum(lines.map((line) => line.received_quantity * line.unit_cost_cents)),
      );
    }
  });

  test("wages are what the seeded schedule costs", () => {
    const schedule = buildDemoSchedule("northside", seedDay, facts.northside);
    const { thisWeekStart } = demoWeeks(seedDay, 1);
    const { costCents } = summarizeLabor({
      shifts: schedule.shifts.map((row, index) => ({
        id: String(index),
        employeeId: row.employee_id,
        startsAt: new Date(row.starts_at),
        endsAt: new Date(row.ends_at),
        breakMinutes: row.break_minutes,
      })),
      employees: [],
      rates: Object.fromEntries(
        schedule.pay.map((row) => [row.employee_id, row.hourly_rate_cents]),
      ),
      forecastHours: [],
      period: weekBounds(thisWeekStart, facts.northside.timeZone),
    });
    // Priya 37.5 x $21 + Marcus 30 x $17 + Diego 30 x $17 + Sam 16 x $18
    // + Lena 18.5 x $16 + Aisha 14.5 x $16
    // = 787.50 + 510 + 510 + 288 + 296 + 232 = $2,623.50.
    expect(costCents).toBe(262_350);

    const wages = catalog.expenses.filter((row) => row.category === "wages");
    expect(wages).toHaveLength(60);
    for (const from of [7, 14, 60]) {
      const week = wages.filter(
        (row) =>
          daysAgo(row.spent_on) <= from && daysAgo(row.spent_on) > from - 7,
      );
      expect(sum(week.map((row) => row.amount_cents))).toBe(costCents);
    }
    // A payday covers two weeks.
    for (const bill of catalog.bills.filter((row) => row.kind === "wages")) {
      expect(bill.amount_cents).toBe(2 * costCents);
    }
  });

  test("the rent is the rent bill, once in each 30 days", () => {
    const rents = catalog.expenses.filter((row) => row.category === "rent");
    expect(rents.map((row) => Math.ceil(daysAgo(row.spent_on) / 30))).toEqual([
      1, 2,
    ]);
    for (const row of [
      ...rents,
      ...catalog.bills.filter((bill) => bill.kind === "rent"),
    ]) {
      expect(row.amount_cents).toBe(440_000);
    }
  });

  test.each([
    ["the last 30 days", 1, 30],
    ["the 30 days before them", 31, 60],
  ])("%s show a small profit: 5%% to 12%% of sales", (_name, from, to) => {
    const inside = (day: string) => daysAgo(day) >= from && daysAgo(day) <= to;
    const days = today.dailyMetrics.filter((row) => inside(row.business_date));
    const sales = sum(days.map((row) => row.sales_cents));
    const profit =
      sales -
      sum(days.map((row) => row.cogs_cents)) -
      sum(
        catalog.expenses
          .filter((row) => inside(row.spent_on))
          .map((row) => row.amount_cents),
      );
    expect(profit / sales).toBeGreaterThan(0.05);
    expect(profit / sales).toBeLessThan(0.12);
  });

  // -------------------------------------------------------------------------
  // Stock and orders
  // -------------------------------------------------------------------------

  test("five styles are slow, three are low in the middle, one is overstocked", () => {
    const names = (keep: (name: string) => boolean) =>
      catalog.styles.map((row) => row.name).filter(keep);
    expect(
      names(
        (name) => daysAgo(styleNamed(catalog, name).style.last_sold_on) >= 30,
      ),
    ).toEqual([
      "Nike Killshot 2",
      "Teva Hurricane",
      "Vans Sk8-Hi",
      "Fall Boots",
      "Rubber Rain Boots",
    ]);
    expect(
      names((name) => {
        const { onHandIn, onHand } = styleNamed(catalog, name);
        return onHand > 0 && onHandIn("9.5") === 0;
      }),
    ).toEqual([
      "Nike Air Max 90",
      "Adidas Gazelle",
      "New Balance 574",
      "Brooks Ghost 16",
    ]);
    const weeksOfStock = (name: string) => {
      const { onHand, sold28 } = styleNamed(catalog, name);
      return sold28 === 0 ? 0 : (onHand / sold28) * 4;
    };
    expect(names((name) => weeksOfStock(name) > 12)).toEqual([
      "Vans Old Skool",
    ]);
  });

  test("one order is late and one came in part", () => {
    const late = catalog.purchase_orders.filter(
      (order) => order.status !== "received" && order.expected_on < seedDay,
    );
    expect(late).toHaveLength(1);
    expect(supplierOf(catalog, late[0].supplier_id)?.name).toBe("Brooks");

    const part = catalog.purchase_orders.filter(
      (order) => order.status === "part_received",
    );
    expect(part).toHaveLength(1);
    const lines = catalog.purchase_order_lines.filter(
      (line) => line.purchase_order_id === part[0].id,
    );
    const received = sum(lines.map((line) => line.received_quantity));
    expect(received).toBeGreaterThan(0);
    expect(received).toBeLessThan(sum(lines.map((line) => line.quantity)));
  });
});

// ---------------------------------------------------------------------------
// The rest
// ---------------------------------------------------------------------------

test("the requests can be made for any seed day of the next 400 days", () => {
  // They must add up to the daily numbers exactly, and the builder throws when
  // it finds no such set.
  for (let day = 0; day < 400; day += 1) {
    expect(() => build(addDays(SEED_DAY, day))).not.toThrow();
  }
}, 30_000);

describe.each(["northside", "lakeshore"] as const)("%s", (key) => {
  const { catalog } = build(SEED_DAY, key);

  test("building twice gives the same rows, and no id appears twice", () => {
    expect(build(SEED_DAY, key).catalog).toEqual(catalog);
    const ids = Object.values(catalog).flatMap((rows) =>
      rows.map((row) => row.id),
    );
    expect(new Set(ids).size).toBe(ids.length);
  });

  test("every row is this store's, and every table fits in one request", () => {
    for (const [table, rows] of Object.entries(catalog)) {
      expect(rows.length, table).toBeGreaterThan(0);
      expect(rows.length, table).toBeLessThan(1000);
      for (const row of rows) expect(row.store_id).toBe(facts[key].storeId);
    }
  });

  test("order emails are at example.com, which belongs to nobody", () => {
    for (const { order_email } of catalog.suppliers) {
      if (order_email) expect(order_email).toMatch(/@example\.com$/);
    }
  });
});

test("Lakeshore's jackets, rain shells and bills match its Today page", () => {
  const { catalog, today, daysAgo } = build(SEED_DAY, "lakeshore");
  const jackets = styleNamed(catalog, "Canvas Jackets");
  expect(jackets.onHand).toBe(12);
  expect(jackets.weeks.slice(-8)).toEqual([4, 3, 2, 1, 0, 0, 0, 0]);
  expect(daysAgo(jackets.style.last_sold_on)).toBe(29);

  const [shells] = ordersWith(catalog, "Rain Shells");
  expect(shells.expected_on).toBe(today.agenda[0].due_on);
  expect(catalog.demand_requests).toHaveLength(1);

  // Drops of $1,700 on day 4 and $3,200 on day 9, plus the usual $300 a day.
  const upcoming = catalog.bills.filter((bill) => bill.paid_on === null);
  expect(
    upcoming.map((bill) => [-daysAgo(bill.due_on), bill.amount_cents]),
  ).toEqual([
    [4, 200_000],
    [9, 350_000],
  ]);
});

test("everything in the list of wanted things has a price", () => {
  const { catalog } = build(SEED_DAY);
  const carried = new Set(catalog.styles.map((row) => row.name));
  for (const { style, priceDollars } of northsideWanted) {
    expect(carried.has(style), style).toBe(priceDollars === undefined);
  }
});

describe("the helpers", () => {
  test("spread gives whole parts that add up", () => {
    expect(spread(10, [1, 1, 1])).toEqual([4, 3, 3]);
    expect(spread(5, [0, 2, 2, 1])).toEqual([0, 2, 2, 1]);
    expect(spread(0, [3, 4])).toEqual([0, 0]);
    expect(spread(4, [0, 0])).toEqual([0, 0]);
  });

  test("addMonths keeps the day, or takes the last one of a short month", () => {
    expect(addMonths("2027-01-10", -1)).toBe("2026-12-10");
    expect(addMonths("2027-03-31", -1)).toBe("2027-02-28");
    expect(addMonths("2027-12-31", 2)).toBe("2028-02-29");
    expect(addMonths("2027-05-15", 0)).toBe("2027-05-15");
  });
});
