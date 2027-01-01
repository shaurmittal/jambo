/** The demo catalogue's purchase orders, bills and expenses. */
import type { BillKind, ExpenseCategory } from "../domain/catalog-enums.ts";
import { shiftCostCents } from "../domain/labor.ts";
import { paidMinutes } from "../domain/shifts.ts";
import { addDays, daysBetween, weekdayOf } from "../time/calendar-day.ts";
import { utcToZoned } from "../time/zoned.ts";
import {
  addMonths,
  type MakeId,
  type Row,
  type RowWithId,
  spread,
  sum,
} from "./catalog-helpers.ts";
import { type OrderPlan, sizeRuns, type StylePlan } from "./catalog-plan.ts";
import type { DemoSchedule } from "./schedule.ts";

// ---------------------------------------------------------------------------
// Purchase orders
// ---------------------------------------------------------------------------

/** The number of the first order. The others count up from it. */
const FIRST_ORDER_NUMBER = 1041;

export function buildOrders({
  orders,
  plans,
  styles,
  seedDay,
  storeId: store_id,
  supplierIds,
  makeId,
}: {
  orders: readonly OrderPlan[];
  plans: readonly StylePlan[];
  styles: readonly RowWithId<"styles">[];
  seedDay: string;
  storeId: string;
  supplierIds: ReadonlyMap<string, string>;
  makeId: MakeId;
}) {
  const built = orders.map((order, index) => {
    const supplier_id = supplierIds.get(order.supplier);
    if (!supplier_id) throw new Error(`No demo supplier ${order.supplier}`);
    const number = `PO-${FIRST_ORDER_NUMBER + index}`;
    const purchaseOrder = {
      id: makeId("purchase_orders", store_id, number),
      store_id,
      supplier_id,
      number,
      status: order.status,
      ordered_on: addDays(seedDay, -order.orderedDaysAgo),
      expected_on: addDays(seedDay, order.expectedInDays),
      received_on:
        order.receivedDaysAgo === null
          ? null
          : addDays(seedDay, -order.receivedDaysAgo),
    } satisfies RowWithId<"purchase_orders">;

    const lines = order.lines.flatMap(({ style: name, units, arrived }) => {
      const at = plans.findIndex((plan) => plan.name === name);
      if (at < 0) throw new Error(`No demo style ${name}`);
      const { sizes, weights } = sizeRuns[plans[at].sizes];
      const quantities =
        typeof units === "number"
          ? spread(units, weights)
          : sizes.map((size) => units[size] ?? 0);
      const isHere = order.status !== "sent" && arrived !== false;
      return sizes.flatMap((size, place) => {
        const quantity = quantities[place];
        if (quantity === 0) return [];
        return [
          {
            id: makeId("purchase_order_lines", purchaseOrder.id, name, size),
            store_id,
            purchase_order_id: purchaseOrder.id,
            style_id: styles[at].id,
            size,
            quantity,
            received_quantity: isHere ? quantity : 0,
            unit_cost_cents: styles[at].unit_cost_cents,
          } satisfies Row<"purchase_order_lines">,
        ];
      });
    });
    return { purchaseOrder, lines };
  });
  return {
    purchaseOrders: built.map((order) => order.purchaseOrder),
    lines: built.flatMap((order) => order.lines),
  };
}

// ---------------------------------------------------------------------------
// Wages
// ---------------------------------------------------------------------------

/**
 * One week of the demo's shifts: who works on which weekday, when they start
 * (in minutes after midnight, store time), and what it costs at their own rate.
 * Every posted demo week is the same, so this is the week for any date.
 */
export function shiftsOfOneWeek(
  { shifts, employees, pay, scheduleWeeks }: DemoSchedule,
  timeZone: string,
) {
  const weekStart = scheduleWeeks[scheduleWeeks.length - 1].week_start_date;
  return shifts.flatMap((shift) => {
    const startsAt = new Date(shift.starts_at);
    const endsAt = new Date(shift.ends_at);
    const { day, minutes: startMinutes } = utcToZoned(startsAt, timeZone);
    const daysIn = daysBetween(weekStart, day);
    if (daysIn < 0 || daysIn > 6) return [];

    const person = employees.find((row) => row.id === shift.employee_id);
    const rate = pay.find((row) => row.employee_id === shift.employee_id);
    if (!person || !rate) throw new Error("A demo shift has nobody, or no pay");
    return [
      {
        weekday: weekdayOf(day),
        firstName: person.full_name.split(" ")[0],
        startMinutes,
        lengthMinutes: (endsAt.getTime() - startsAt.getTime()) / 60_000,
        costCents: shiftCostCents(
          paidMinutes({ startsAt, endsAt, breakMinutes: shift.break_minutes }),
          rate.hourly_rate_cents,
        ),
      },
    ];
  });
}

export type DemoShift = ReturnType<typeof shiftsOfOneWeek>[number];

/** What the shifts cost on each weekday, in cents: Sunday (0) to Saturday (6). */
export const wagesByWeekday = (shifts: readonly DemoShift[]): number[] =>
  Array.from({ length: 7 }, (_, weekday) =>
    sum(
      shifts
        .filter((shift) => shift.weekday === weekday)
        .map((shift) => shift.costCents),
    ),
  );

// ---------------------------------------------------------------------------
// Bills and expenses
// ---------------------------------------------------------------------------

/** A cost that comes back every month, and its bill if it comes with one. */
export type MonthlyCost = {
  category: ExpenseCategory;
  note: string;
  cents: number;
  /** When it is next due. Earlier ones were on the same day of the month. */
  nextInDays: number;
  bill?: { payee: string; kind: BillKind };
};

/** A cost that comes back every week. */
export type WeeklyCost = {
  category: ExpenseCategory;
  note: string;
  /** From the sales and the wages of the seven days before it. */
  cents: (week: { salesCents: number; wagesCents: number }) => number;
};

export type MoneyPlan = {
  /** How many days of expenses, ending yesterday. */
  days: number;
  /** Payday covers the two weeks before it, and comes every two weeks. */
  nextPaydayInDays: number | null;
  monthly: MonthlyCost[];
  weekly: WeeklyCost[];
};

/**
 * Weekly costs fall on these days ago: 3, 10, 17 and so on. Counted this way,
 * the last 30 days and the 30 days before them both hold exactly four.
 */
const WEEKLY_DAYS_AGO = [3, 10, 17, 24, 31, 38, 45, 52];

export function buildBillsAndExpenses({
  plan,
  seedDay,
  storeId: store_id,
  wages,
  salesCentsByDay,
  suppliers,
  purchaseOrders,
  lines,
  makeId,
}: {
  plan: MoneyPlan;
  seedDay: string;
  storeId: string;
  /** Cents per weekday, from `wagesByWeekday`. */
  wages: readonly number[];
  salesCentsByDay: ReadonlyMap<string, number>;
  suppliers: readonly RowWithId<"suppliers">[];
  purchaseOrders: readonly RowWithId<"purchase_orders">[];
  lines: readonly Row<"purchase_order_lines">[];
  makeId: MakeId;
}) {
  const bills: Row<"bills">[] = [];
  const expenses: Row<"expenses">[] = [];
  const addBill = (bill: Omit<Row<"bills">, "id" | "store_id" | "paid_on">) =>
    bills.push({
      id: makeId("bills", store_id, bill.kind, bill.payee, bill.due_on),
      store_id,
      ...bill,
      // Every bill is paid on the day it is due, so none is overdue.
      paid_on: bill.due_on < seedDay ? bill.due_on : null,
    });
  const addExpense = (
    category: ExpenseCategory,
    spent_on: string,
    amount_cents: number,
    note: string,
  ) =>
    expenses.push({
      id: makeId("expenses", store_id, category, spent_on, note),
      store_id,
      category,
      spent_on,
      amount_cents,
      note,
    });

  // A supplier sends one bill for an order, once all of it has arrived.
  for (const order of purchaseOrders) {
    const supplier = suppliers.find((row) => row.id === order.supplier_id);
    if (!order.received_on || !supplier) continue;
    addBill({
      kind: "supplier",
      payee: supplier.name,
      supplier_id: supplier.id,
      purchase_order_id: order.id,
      amount_cents: sum(
        lines
          .filter((line) => line.purchase_order_id === order.id)
          .map((line) => line.quantity * line.unit_cost_cents),
      ),
      due_on: addDays(order.received_on, supplier.payment_terms_days),
    });
  }

  if (plan.nextPaydayInDays !== null) {
    for (
      let inDays = plan.nextPaydayInDays;
      inDays >= -plan.days;
      inDays -= 14
    ) {
      addBill({
        kind: "wages",
        payee: "Payroll, two weeks",
        amount_cents: 2 * sum(wages),
        due_on: addDays(seedDay, inDays),
      });
    }
  }

  const firstDay = addDays(seedDay, -plan.days);
  for (const { category, note, cents, nextInDays, bill } of plan.monthly) {
    const next = addDays(seedDay, nextInDays);
    for (let month = 0; ; month -= 1) {
      const due_on = addMonths(next, month);
      if (due_on < firstDay) break;
      if (bill) addBill({ ...bill, amount_cents: cents, due_on });
      if (due_on < seedDay) addExpense(category, due_on, cents, note);
    }
  }

  // Wages are a cost on the day they are worked, not on payday.
  for (let day = firstDay; day < seedDay; day = addDays(day, 1)) {
    addExpense("wages", day, wages[weekdayOf(day)], "Shifts worked this day");
  }

  for (const daysAgo of WEEKLY_DAYS_AGO.filter((ago) => ago <= plan.days)) {
    const day = addDays(seedDay, -daysAgo);
    const salesCents = sum(
      Array.from(
        { length: 7 },
        (_, index) => salesCentsByDay.get(addDays(day, -1 - index)) ?? 0,
      ),
    );
    for (const { category, note, cents } of plan.weekly) {
      const amount = cents({ salesCents, wagesCents: sum(wages) });
      addExpense(category, day, Math.round(amount), note);
    }
  }
  return { bills, expenses };
}

/**
 * Northside's running costs. The amounts are made up, except three that must
 * agree with the rest of the demo: the wages come from the schedule, and the
 * rent and the payday explain the drops in Today's cash outlook.
 */
export const northsideMoney: MoneyPlan = {
  days: 60,
  nextPaydayInDays: 12,
  monthly: [
    {
      category: "rent",
      note: "Rent for the store",
      cents: 440_000,
      nextInDays: 8,
      bill: { payee: "Olentangy Properties", kind: "rent" },
    },
    {
      category: "utilities",
      note: "Electricity, gas and water",
      cents: 118_000,
      nextInDays: 17,
      bill: { payee: "City Power and Gas", kind: "utilities" },
    },
    {
      category: "other",
      note: "Property tax and upkeep charges from the landlord",
      cents: 620_000,
      nextInDays: 19,
      bill: { payee: "Olentangy Properties, charges", kind: "other" },
    },
    {
      category: "insurance",
      note: "Store insurance",
      cents: 98_000,
      nextInDays: 21,
      bill: { payee: "Buckeye Business Insurance", kind: "other" },
    },
    {
      category: "owner_pay",
      note: "The owner's salary",
      cents: 1_050_000,
      nextInDays: 23,
    },
    {
      category: "software",
      note: "POS, website and email",
      cents: 63_500,
      nextInDays: 20,
    },
    {
      category: "utilities",
      note: "Internet and phone",
      cents: 21_000,
      nextInDays: 24,
    },
    {
      category: "other",
      note: "Interest on the store loan",
      cents: 135_000,
      nextInDays: 22,
    },
    {
      category: "other",
      note: "Damaged and missing stock",
      cents: 240_000,
      nextInDays: 25,
    },
    {
      category: "other",
      note: "Bags, boxes and supplies",
      cents: 115_000,
      nextInDays: 18,
    },
    {
      category: "other",
      note: "Bookkeeper",
      cents: 95_000,
      nextInDays: 16,
    },
  ],
  weekly: [
    {
      category: "card_fees",
      note: "Card fees, 2.7% of the week's sales",
      cents: ({ salesCents }) => salesCents * 0.027,
    },
    {
      category: "freight",
      note: "Shipping from suppliers",
      cents: () => 130_000,
    },
    {
      category: "freight",
      note: "Sending online orders",
      cents: () => 45_000,
    },
    {
      category: "marketing",
      note: "Online ads and local sponsorship",
      cents: () => 110_000,
    },
    {
      category: "other",
      note: "Payroll taxes, 12% of the week's wages",
      cents: ({ wagesCents }) => wagesCents * 0.12,
    },
    {
      category: "other",
      note: "Cleaning and repairs",
      cents: () => 32_000,
    },
  ],
};
