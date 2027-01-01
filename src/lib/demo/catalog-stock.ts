/** The demo catalogue's styles, sizes on the shelf and weekly sales. */
import { addDays } from "../time/calendar-day.ts";
import {
  diceFor,
  type MakeId,
  type Row,
  type RowWithId,
  spread,
  sum,
} from "./catalog-helpers.ts";
import { sizeRuns, type StylePlan, type SupplierPlan } from "./catalog-plan.ts";

/** How many full weeks of sales each style has. */
export const WEEKS = 12;

/**
 * The first day of each of the 12 weeks, oldest first. They are counted back
 * from yesterday and not from the store's own week, so the last one is always
 * full, whatever weekday the seed runs on.
 */
export const weekStarts = (seedDay: string) =>
  Array.from({ length: WEEKS }, (_, index) =>
    addDays(seedDay, -7 * (WEEKS - index)),
  );

export function buildSuppliers(
  plans: readonly SupplierPlan[],
  store_id: string,
  makeId: MakeId,
) {
  return plans.map(
    (plan) =>
      ({
        id: makeId("suppliers", store_id, plan.name),
        store_id,
        name: plan.name,
        lead_time_days: plan.leadTimeDays,
        payment_terms_days: plan.paymentTermsDays,
        minimum_order_cents:
          plan.minimumOrderDollars === null
            ? null
            : plan.minimumOrderDollars * 100,
        order_email: plan.orderEmail,
        notes: plan.notes,
      }) satisfies RowWithId<"suppliers">,
  );
}

/**
 * Units per style and week. Styles with fixed weeks keep them. The others are
 * their normal rate, a little up or down, scaled so that the whole store's
 * week comes to `targetCents[week]`.
 */
function unitsPerWeek(
  plans: readonly StylePlan[],
  seedDay: string,
  targetCents: readonly number[] | null,
): number[][] {
  const starts = weekStarts(seedDay);
  const unscaled = plans.map(({ name, sales }) => {
    if ("weeks" in sales) return sales.weeks;
    const [first, last] = sales.trend ?? [1, 1];
    return starts.map((start, week) => {
      const trend = first + ((last - first) * week) / (WEEKS - 1);
      const change = 0.85 + 0.3 * diceFor(`${name} ${start}`)();
      const left = week === WEEKS - 1 ? (sales.lastWeek ?? 1) : 1;
      return sales.perWeek * trend * change * left;
    });
  });
  if (!targetCents) return unscaled.map((weeks) => weeks.map(Math.round));

  const isFixed = plans.map(({ sales }) => "weeks" in sales);
  const scales = starts.map((_, week) => {
    const cents = (fixed: boolean) =>
      sum(
        plans.map((plan, index) =>
          isFixed[index] === fixed
            ? unscaled[index][week] * plan.priceDollars * 100
            : 0,
        ),
      );
    return (targetCents[week] - cents(true)) / cents(false);
  });
  return unscaled.map((weeks, index) =>
    weeks.map((units, week) =>
      isFixed[index] ? units : Math.round(units * scales[week]),
    ),
  );
}

/** Units per size, in the order of the size run. */
function onShelf({ sizes, stock }: StylePlan): number[] {
  const run = sizeRuns[sizes];
  if ("bySize" in stock) {
    return run.sizes.map((size) => stock.bySize[size] ?? 0);
  }
  const out = stock.out ?? [];
  return spread(
    stock.total,
    run.weights.map((weight, index) =>
      out.includes(run.sizes[index]) ? 0 : weight,
    ),
  );
}

export function buildStock({
  plans,
  seedDay,
  storeId: store_id,
  supplierIds,
  targetCents,
  makeId,
}: {
  plans: readonly StylePlan[];
  seedDay: string;
  storeId: string;
  supplierIds: ReadonlyMap<string, string>;
  /** What the whole store sold in each of the 12 weeks, or null to not scale. */
  targetCents: readonly number[] | null;
  makeId: MakeId;
}) {
  const starts = weekStarts(seedDay);
  const units = unitsPerWeek(plans, seedDay, targetCents);

  const styles = plans.map((plan) => {
    const supplier_id = supplierIds.get(plan.supplier);
    if (!supplier_id) throw new Error(`No demo supplier ${plan.supplier}`);
    return {
      id: makeId("styles", store_id, plan.name),
      store_id,
      supplier_id,
      name: plan.name,
      category: plan.category,
      price_cents: plan.priceDollars * 100,
      unit_cost_cents: plan.costDollars * 100,
      first_stocked_on: addDays(seedDay, -plan.stockedDaysAgo),
      last_sold_on: addDays(seedDay, -plan.lastSoldDaysAgo),
    } satisfies RowWithId<"styles">;
  });

  const variants = plans.flatMap((plan, index) => {
    const style_id = styles[index].id;
    const { sizes, weights } = sizeRuns[plan.sizes];
    // The last four weeks are exactly the last 28 days.
    const sold = plan.soldBySize
      ? sizes.map((size) => plan.soldBySize?.[size] ?? 0)
      : spread(sum(units[index].slice(-4)), weights);
    const shelf = onShelf(plan);
    return sizes.map(
      (size, place) =>
        ({
          id: makeId("variants", style_id, size),
          store_id,
          style_id,
          size,
          sort_order: place + 1,
          on_hand: shelf[place],
          sold_last_28_days: sold[place],
        }) satisfies RowWithId<"variants">,
    );
  });

  const weeklySales = plans.flatMap((plan, index) =>
    starts.map(
      (week_start_date, week) =>
        ({
          id: makeId("style_weekly_sales", styles[index].id, week_start_date),
          store_id,
          style_id: styles[index].id,
          week_start_date,
          units: units[index][week],
          // Everything sells at full price: the demo store has no markdowns
          // yet, as the Today page says.
          sales_cents: units[index][week] * plan.priceDollars * 100,
        }) satisfies Row<"style_weekly_sales">,
    ),
  );

  return { styles, variants, weeklySales };
}
