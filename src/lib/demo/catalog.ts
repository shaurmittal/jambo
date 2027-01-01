/**
 * The demo stores' catalogue and money, as database rows: suppliers, styles,
 * sizes in stock, weekly sales, requests, purchase orders, bills and expenses.
 * The pages Stock and sizes, Missed demand, Purchasing, Profit and loss and
 * Suppliers show them.
 *
 * It tells the same story as Today and Schedule, because it starts from their
 * rows: the daily numbers and the activity come from today.ts, and the wages
 * from schedule.ts. catalog.test.ts proves that they agree.
 *
 * Every function is pure: the seed day and the moment are passed in, and the
 * same input always gives the same rows. `scripts/seed/catalog.ts` does the
 * writing. The seed script loads this with plain Node, so imports are relative
 * and end in ".ts".
 */
import { addDays } from "../time/calendar-day.ts";
import {
  type DemandRequestRow,
  type MakeId,
  type RowWithId,
  sum,
} from "./catalog-helpers.ts";
import {
  lakeshoreMoney,
  lakeshoreOrders,
  lakeshoreStyles,
  lakeshoreSuppliers,
} from "./catalog-lakeshore.ts";
import {
  buildBillsAndExpenses,
  buildOrders,
  northsideMoney,
  shiftsOfOneWeek,
  wagesByWeekday,
} from "./catalog-money.ts";
import { northsideSuppliers } from "./catalog-plan.ts";
import { northsideOrders, northsideWanted } from "./catalog-plan-orders.ts";
import { northsideStyles } from "./catalog-plan-styles.ts";
import { buildRequests } from "./catalog-requests.ts";
import { buildStock, buildSuppliers, weekStarts } from "./catalog-stock.ts";
import {
  buildDemoSchedule,
  type DemoStoreFacts,
  type DemoStoreKey,
} from "./schedule.ts";
import { buildDemoToday } from "./today.ts";

const plans = {
  northside: {
    suppliers: northsideSuppliers,
    styles: northsideStyles,
    orders: northsideOrders,
    money: northsideMoney,
  },
  lakeshore: {
    suppliers: lakeshoreSuppliers,
    styles: lakeshoreStyles,
    orders: lakeshoreOrders,
    money: lakeshoreMoney,
  },
};

/**
 * What the whole store sold in each of the 12 weeks. The daily numbers go back
 * 60 days, which is 8 full weeks. The 4 weeks before them get the average.
 */
function weeklyTargets(
  seedDay: string,
  salesCentsByDay: ReadonlyMap<string, number>,
): number[] {
  const weeks = weekStarts(seedDay).map((start) => {
    const days = Array.from({ length: 7 }, (_, index) =>
      salesCentsByDay.get(addDays(start, index)),
    );
    const known = days.filter((cents) => cents !== undefined);
    return known.length === 7 ? sum(known) : null;
  });
  const known = weeks.filter((cents) => cents !== null);
  return weeks.map((cents) => cents ?? sum(known) / known.length);
}

/**
 * One store's rows, by table. `seedDay` is a calendar day in the store's time
 * zone. `now` must be the same moment that was given to `buildDemoToday`,
 * because one request is also an event in Today's activity.
 */
export function buildDemoCatalog(
  storeKey: DemoStoreKey,
  seedDay: string,
  now: Date,
  store: DemoStoreFacts,
  makeId: MakeId,
) {
  const { storeId, timeZone } = store;
  const plan = plans[storeKey];
  const today = buildDemoToday(storeKey, seedDay, now, store);
  const salesCentsByDay = new Map(
    today.dailyMetrics.map((row) => [row.business_date, row.sales_cents]),
  );
  const shifts = shiftsOfOneWeek(
    buildDemoSchedule(storeKey, seedDay, store),
    timeZone,
  );
  const isNorthside = storeKey === "northside";

  const suppliers = buildSuppliers(plan.suppliers, storeId, makeId);
  const supplierIds = new Map(suppliers.map((row) => [row.name, row.id]));
  const { styles, variants, weeklySales } = buildStock({
    plans: plan.styles,
    seedDay,
    storeId,
    supplierIds,
    targetCents: isNorthside ? weeklyTargets(seedDay, salesCentsByDay) : null,
    makeId,
  });
  const { purchaseOrders, lines } = buildOrders({
    orders: plan.orders,
    plans: plan.styles,
    styles,
    seedDay,
    storeId,
    supplierIds,
    makeId,
  });
  const { bills, expenses } = buildBillsAndExpenses({
    plan: plan.money,
    seedDay,
    storeId,
    wages: wagesByWeekday(shifts),
    salesCentsByDay,
    suppliers,
    purchaseOrders,
    lines,
    makeId,
  });

  const event = today.activity.find((row) => row.kind === "demand_request");
  if (!event) throw new Error("Today's activity has no logged request");
  const requests = isNorthside
    ? buildRequests({
        wanted: northsideWanted,
        styles,
        metrics: today.dailyMetrics,
        shifts,
        today: event,
        seedDay,
        storeId,
        timeZone,
        makeId,
      })
    : [lakeshoreRequest(event, styles, seedDay, storeId, makeId)];

  return {
    suppliers,
    styles,
    variants,
    style_weekly_sales: weeklySales,
    demand_requests: requests,
    purchase_orders: purchaseOrders,
    purchase_order_lines: lines,
    bills,
    expenses,
  };
}

export type DemoCatalog = ReturnType<typeof buildDemoCatalog>;

/** "Jules logged a request for a medium rain shell." Lakeshore's only one. */
function lakeshoreRequest(
  event: { occurred_at: string; actor_name: string },
  styles: readonly RowWithId<"styles">[],
  seedDay: string,
  store_id: string,
  makeId: MakeId,
): DemandRequestRow {
  const style = styles.find((row) => row.name === "Rain Shells");
  if (!style) throw new Error("No demo style Rain Shells");
  return {
    id: makeId("demand_requests", store_id, seedDay, 0),
    store_id,
    requested_at: event.occurred_at,
    style_id: style.id,
    style_name: style.name,
    size: "M",
    outcome: "will_wait",
    bought_instead: null,
    value_cents: style.price_cents,
    logged_by_name: event.actor_name,
  };
}
