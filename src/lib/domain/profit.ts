/**
 * Profit and loss: what came in over the last 30 full days, what went out, and
 * what is left, against the 30 days before. Also gross profit by week, which
 * styles made the most and the least, and the bills behind the cash outlook.
 *
 * Everything here is pure. The page's query hands over the rows it read, and
 * these functions do all the adding up. `null` always means "not known", never
 * zero.
 *
 * Sales and the margin come from `buildKpis`, the same function the cards on
 * Today use, so the two pages always show the same number.
 */
import { addDays, daysBetween, weekdayOf } from "../time/calendar-day.ts";
import type { ExpenseCategory } from "./catalog-enums.ts";
import {
  buildKpis,
  kpiRanges,
  type CashOutlook,
  type CashPoint,
  type DailyMetrics,
  type DayRange,
} from "./kpis.ts";
import { stoppedOn, type Missing, type UnevenRent } from "./profit-records.ts";
import type { Bill } from "./suppliers.ts";

// ---------------------------------------------------------------------------
// What goes in
// ---------------------------------------------------------------------------

/** One row of `expenses`. */
export type Expense = {
  category: ExpenseCategory;
  /** A calendar day in the store's time zone. */
  day: string;
  amountCents: number;
  /** "Rent for the store". */
  note: string | null;
};

/** What this page needs of a bill. */
export type DueBill = Pick<
  Bill,
  "id" | "payee" | "kind" | "amountCents" | "dueOn" | "paidOn"
>;

export type StyleCost = { id: string; name: string; unitCostCents: number };

/** One row of `style_weekly_sales`. */
export type StyleWeek = {
  styleId: string;
  /** The first of the seven days. */
  weekStart: string;
  units: number;
  salesCents: number;
};

// ---------------------------------------------------------------------------
// Which days
// ---------------------------------------------------------------------------

/** The days on the statement, and the days each line is compared with. */
export const profitRanges = (today: string) => kpiRanges("month", today);

/** The days a query must read for everything here but the styles and the cash. */
export function profitHistoryRange(today: string): DayRange {
  const { current, previous } = profitRanges(today);
  return { from: previous.from, to: current.to };
}

// ---------------------------------------------------------------------------
// The statement
// ---------------------------------------------------------------------------

/** Whether a change helps the store. Less than half a percent is "same". */
export type Verdict = "better" | "worse" | "same";

export type Change = {
  /** Now minus before. */
  cents: number;
  /** A whole percent: 8 is 8% more. `null` when there was nothing before. */
  pct: number | null;
  /**
   * `null` where more is neither good nor bad by itself: the cost of the goods,
   * which rises when more is sold (the margin says whether that went well), and
   * the owner's pay.
   */
  verdict: Verdict | null;
};

export type StatementLine = {
  cents: number;
  /** `null`: there is nothing fair to compare with. */
  change: Change | null;
};

export type ExpenseLine = StatementLine & {
  category: ExpenseCategory;
  /** What the category is made of, largest first. */
  parts: { note: string; cents: number }[];
};

export type Statement = {
  range: DayRange;
  comparedWith: DayRange;
  /** How many of the 30 days have sales recorded. */
  daysWithSales: number;
  /**
   * What was recorded regularly and stopped before yesterday. Those lines, and
   * every line they are part of, are not compared with the days before.
   */
  missing: Missing[];
  /** When rent fell in one of the two periods more often than in the other. */
  unevenRent: UnevenRent | null;
  sales: StatementLine;
  costOfGoods: StatementLine;
  grossProfit: StatementLine;
  /** `null` when nothing was sold: there is no margin then. */
  margin: {
    /** The same whole percent as Today's card: 46. */
    wholePct: number;
    /** In percentage points, to one decimal. */
    changePoints: number | null;
    verdict: Verdict | null;
  } | null;
  /** The rest is `null` when no expense is recorded for these days. */
  running: {
    /** Everything but the owner's pay, largest first. */
    lines: ExpenseLine[];
    /** The lines together, so without the owner's pay. */
    total: StatementLine;
    /** Gross profit less the running costs: what the store made for its owner. */
    beforeOwnerPay: StatementLine;
    /** `null`: none is recorded, so nothing is known about it. */
    ownerPay: StatementLine | null;
    /** After the owner's pay too. Below zero is a loss. */
    left: StatementLine;
  } | null;
};

const sum = (values: readonly number[]) => values.reduce((a, b) => a + b, 0);

/** Rounds halves away from zero, as the cards on Today do. */
const roundEvenly = (value: number) =>
  Math.sign(value) * Math.round(Math.abs(value)) + 0;

const within = (day: string, { from, to }: DayRange) =>
  day >= from && day <= to;

/** Which way is good for a line. */
type GoodWhen = "up" | "down" | "depends";

function verdictOf(change: number, goodWhen: GoodWhen): Verdict | null {
  if (goodWhen === "depends") return null;
  if (change === 0) return "same";
  return change > 0 === (goodWhen === "up") ? "better" : "worse";
}

function lineOf(
  cents: number,
  before: number | null,
  goodWhen: GoodWhen,
): StatementLine {
  if (before === null) return { cents, change: null };
  const change = cents - before;
  // From a loss to a profit has no percentage that means anything.
  const pct = before > 0 ? roundEvenly((change * 100) / before) : null;
  return {
    cents,
    change: {
      cents: change,
      pct,
      // Calling $219 less on $153,000 "worse" would be noise.
      verdict: verdictOf(pct ?? change, goodWhen),
    },
  };
}

/**
 * How far into the earlier period the first recorded expense may lie. Wages are
 * paid at least every two weeks, so a later start means the records began
 * part-way, and comparing with them would show costs growing when they did not.
 */
const LATEST_FIRST_EXPENSE_DAYS = 14;

/** `null` when no sales are recorded for the last 30 days. */
export function buildStatement({
  today,
  days,
  expenses,
}: {
  today: string;
  /** May hold more days than are needed, in any order. */
  days: readonly DailyMetrics[];
  expenses: readonly Expense[];
}): Statement | null {
  const { current, previous } = profitRanges(today);
  const kpisOn = (day: string) =>
    buildKpis({
      period: "month",
      today: day,
      days,
      cash: null,
      // The statement does not judge against the target.
      grossMarginTargetPct: 0,
    });
  const now = kpisOn(today);
  if (!now.sales) return null;
  // Thirty days ago, "the last 30 days" were the ones we compare with.
  const before = kpisOn(
    addDays(today, daysBetween(current.from, previous.from)),
  );
  const missing = missingRecords(days, expenses, current.to);
  const isMissing = (what: Missing["what"]) =>
    missing.some((one) => one.what === what);
  // Today's card has the rule for when two periods can be compared at all.
  const salesBefore =
    now.sales.changePct === null || isMissing("sales")
      ? null
      : (before.sales?.salesCents ?? null);
  const rentIn = (range: DayRange) =>
    expenses.filter(
      ({ category, day }) => category === "rent" && within(day, range),
    ).length;
  const rent = { now: rentIn(current), before: rentIn(previous) };
  const unevenRent =
    rent.now !== rent.before && rent.before > 0 && !isMissing("rent")
      ? rent
      : null;

  const cogsIn = (range: DayRange) =>
    sum(days.filter(({ day }) => within(day, range)).map((d) => d.cogsCents));
  const sales = now.sales.salesCents;
  const cogs = cogsIn(current);
  const cogsBefore = salesBefore === null ? null : cogsIn(previous);
  const grossBefore =
    salesBefore === null || cogsBefore === null
      ? null
      : salesBefore - cogsBefore;

  const changePoints =
    salesBefore !== null && now.grossMargin && before.grossMargin
      ? roundEvenly(
          (now.grossMargin.marginPct - before.grossMargin.marginPct) * 10,
        ) / 10
      : null;

  return {
    range: current,
    comparedWith: previous,
    daysWithSales: days.filter(({ day }) => within(day, current)).length,
    missing,
    unevenRent,
    sales: lineOf(sales, salesBefore, "up"),
    costOfGoods: lineOf(cogs, cogsBefore, "depends"),
    grossProfit: lineOf(sales - cogs, grossBefore, "up"),
    margin: now.grossMargin && {
      wholePct: now.grossMargin.marginWholePct,
      changePoints,
      verdict: changePoints === null ? null : verdictOf(changePoints, "up"),
    },
    running: runningCosts({
      expenses,
      current,
      previous,
      grossProfit: sales - cogs,
      grossBefore,
      isUnfair: (category) =>
        isMissing(category) || (category === "rent" && unevenRent !== null),
    }),
  };
}

/** Everything that stopped before `until`, the sales first. */
function missingRecords(
  days: readonly DailyMetrics[],
  expenses: readonly Expense[],
  until: string,
): Missing[] {
  const byCategory = Map.groupBy(expenses, ({ category }) => category);
  const records: [Missing["what"], readonly { day: string }[]][] = [
    ["sales", days],
    ...byCategory,
  ];
  return records.flatMap(([what, rows]) => {
    const lastDay = stoppedOn(
      rows.map(({ day }) => day),
      until,
    );
    return lastDay === null ? [] : [{ what, lastDay }];
  });
}

function runningCosts({
  expenses,
  current,
  previous,
  grossProfit,
  grossBefore,
  isUnfair,
}: {
  expenses: readonly Expense[];
  current: DayRange;
  previous: DayRange;
  grossProfit: number;
  grossBefore: number | null;
  /** Whether a category cannot be compared, because records are missing. */
  isUnfair: (category: ExpenseCategory) => boolean;
}): Statement["running"] {
  const now = expenses.filter(({ day }) => within(day, current));
  if (now.length === 0) return null;
  const before = expenses.filter(({ day }) => within(day, previous));
  const isFair = before.some(
    ({ day }) => daysBetween(previous.from, day) < LATEST_FIRST_EXPENSE_DAYS,
  );
  const totalOf = (rows: readonly Expense[]) =>
    sum(rows.map(({ amountCents }) => amountCents));
  const inCategory = (rows: readonly Expense[], category: ExpenseCategory) =>
    rows.filter((row) => row.category === category);

  // `null` when the two periods cannot be compared. One category that is not
  // complete is enough to spoil every sum it is part of.
  const beforeIn = (rows: (from: readonly Expense[]) => readonly Expense[]) =>
    isFair &&
    !rows([...before, ...now]).some(({ category }) => isUnfair(category))
      ? totalOf(rows(before))
      : null;
  const without = (rows: readonly Expense[]) =>
    rows.filter(({ category }) => category !== "owner_pay");
  const leftOf = (cost: number, costBefore: number | null) =>
    lineOf(
      grossProfit - cost,
      costBefore === null || grossBefore === null
        ? null
        : grossBefore - costBefore,
      "up",
    );

  // A cost that was there before and is gone now is a line too: $0.
  const categories = new Set(
    [...now, ...(isFair ? before : [])].map(({ category }) => category),
  );
  const lineFor = (category: ExpenseCategory) =>
    lineOf(
      totalOf(inCategory(now, category)),
      beforeIn((rows) => inCategory(rows, category)),
      "down",
    );
  const lines = [...categories]
    .filter((category) => category !== "owner_pay")
    .map((category) => ({
      category,
      ...lineFor(category),
      parts: partsOf(inCategory(now, category)),
    }));
  const total = totalOf(without(now));
  const totalBefore = beforeIn(without);

  return {
    lines: lines.toSorted(
      (a, b) => b.cents - a.cents || a.category.localeCompare(b.category),
    ),
    total: lineOf(total, totalBefore, "down"),
    beforeOwnerPay: leftOf(total, totalBefore),
    ownerPay: categories.has("owner_pay")
      ? // What the owner takes is neither good nor bad for the store.
        lineOf(
          totalOf(inCategory(now, "owner_pay")),
          beforeIn((rows) => inCategory(rows, "owner_pay")),
          "depends",
        )
      : null,
    left: leftOf(
      totalOf(now),
      beforeIn((rows) => rows),
    ),
  };
}

function partsOf(rows: readonly Expense[]): ExpenseLine["parts"] {
  const byNote = new Map<string, number>();
  for (const { note, amountCents } of rows) {
    const name = note ?? "Without a note";
    byNote.set(name, (byNote.get(name) ?? 0) + amountCents);
  }
  return [...byNote]
    .map(([note, cents]) => ({ note, cents }))
    .toSorted((a, b) => b.cents - a.cents || a.note.localeCompare(b.note));
}

// ---------------------------------------------------------------------------
// Gross profit by week
// ---------------------------------------------------------------------------

export const PROFIT_WEEKS = 8;

export type ProfitWeek = {
  range: DayRange;
  /** How many of its seven days have sales on record. */
  daysRecorded: number;
  /** `null`: not known for every day the store was open. */
  grossProfitCents: number | null;
};

/** How often a weekday must come by without sales to count as a closed day. */
const WEEKS_TO_KNOW_CLOSED = 3;

/**
 * The weekdays without sales because the store does not open then: no sales on
 * most of them, over at least three weeks. Anything less may be a hole in the
 * records.
 */
function closedWeekdays(
  recorded: ReadonlySet<string>,
  { from, to }: DayRange,
): ReadonlySet<number> {
  const all = Array.from({ length: daysBetween(from, to) + 1 }, (_, index) =>
    addDays(from, index),
  );
  const byWeekday = Map.groupBy(all, weekdayOf);
  return new Set(
    [...byWeekday].flatMap(([weekday, own]) =>
      own.length >= WEEKS_TO_KNOW_CLOSED &&
      own.filter((day) => recorded.has(day)).length < own.length / 2
        ? [weekday]
        : [],
    ),
  );
}

/**
 * The last 8 full weeks, oldest first. They are counted back from yesterday, so
 * the last one is always over. A week with a day missing is `null`: part of a
 * week would look like a bad one.
 */
export function weeklyGrossProfit(
  days: readonly DailyMetrics[],
  today: string,
): ProfitWeek[] {
  const recorded = new Set(days.map(({ day }) => day));
  const firstDay = [...recorded].toSorted()[0] ?? today;
  const closed = closedWeekdays(recorded, {
    from: firstDay,
    to: addDays(today, -1),
  });
  return Array.from({ length: PROFIT_WEEKS }, (_, index) => {
    const from = addDays(today, -7 * (PROFIT_WEEKS - index));
    const range = { from, to: addDays(from, 6) };
    const inWeek = days.filter(({ day }) => within(day, range));
    const isKnown =
      inWeek.length > 0 &&
      firstDay <= from &&
      Array.from({ length: 7 }, (_, day) => addDays(from, day)).every(
        (day) => recorded.has(day) || closed.has(weekdayOf(day)),
      );
    return {
      range,
      daysRecorded: inWeek.length,
      grossProfitCents: isKnown
        ? sum(inWeek.map((day) => day.salesCents - day.cogsCents))
        : null,
    };
  });
}

// ---------------------------------------------------------------------------
// What made the most and the least
// ---------------------------------------------------------------------------

export const STYLE_PROFIT_WEEKS = 4;
const STYLES_SHOWN = 5;

export type StyleProfit = {
  id: string;
  name: string;
  units: number;
  salesCents: number;
  /** Sales less what those units cost, at today's cost price. */
  grossProfitCents: number;
};

export type StyleProfits = {
  /** The days the weeks cover. They are not the statement's 30 days. */
  range: DayRange;
  weeks: number;
  most: StyleProfit[];
  /** Lowest first. Never a style that is also in `most`. */
  least: StyleProfit[];
};

type StyleSales = {
  styles: readonly StyleCost[];
  weeks: readonly StyleWeek[];
  today: string;
};

/**
 * What every style made over the newest full weeks on record, at most four. A
 * style without a row in those weeks is left out: nothing recorded is not the
 * same as nothing sold. `null` when there is no full week.
 */
function profitByStyle({
  styles,
  weeks,
  today,
}: StyleSales): { range: DayRange; weeks: number; rows: StyleProfit[] } | null {
  const starts = [...new Set(weeks.map(({ weekStart }) => weekStart))]
    .filter((start) => addDays(start, 6) < today)
    .toSorted()
    .slice(-STYLE_PROFIT_WEEKS);
  if (starts.length === 0) return null;

  const inWeeks = Map.groupBy(
    weeks.filter(({ weekStart }) => starts.includes(weekStart)),
    ({ styleId }) => styleId,
  );
  const rows = styles.flatMap(({ id, name, unitCostCents }) => {
    const own = inWeeks.get(id);
    if (!own) return [];
    const units = sum(own.map((row) => row.units));
    const salesCents = sum(own.map((row) => row.salesCents));
    const grossProfitCents = salesCents - units * unitCostCents;
    return [{ id, name, units, salesCents, grossProfitCents }];
  });
  return {
    range: { from: starts[0], to: addDays(starts[starts.length - 1], 6) },
    weeks: starts.length,
    rows,
  };
}

/** The styles that made the most and the least, or `null` without full weeks. */
export function styleProfits(input: StyleSales): StyleProfits | null {
  const all = profitByStyle(input);
  if (!all) return null;
  const ranked = all.rows.toSorted(
    (a, b) =>
      b.grossProfitCents - a.grossProfitCents || a.name.localeCompare(b.name),
  );
  const most = ranked
    .filter(({ grossProfitCents }) => grossProfitCents > 0)
    .slice(0, STYLES_SHOWN);
  return {
    range: all.range,
    weeks: all.weeks,
    most,
    least: ranked.slice(most.length).slice(-STYLES_SHOWN).toReversed(),
  };
}

export type StyleUnderTarget = {
  id: string;
  name: string;
  /** Whole percent. */
  marginPct: number;
  /** How much more it would have made at the store's target margin. */
  shortCents: number;
};

/**
 * The styles that pull the margin under the target, the one that pulls hardest
 * first. A style with a low margin that hardly sells does little harm, so it is
 * the dollars that count and not the percentage.
 */
export function stylesUnderTarget(
  input: StyleSales,
  targetPct: number,
): { range: DayRange; styles: StyleUnderTarget[] } | null {
  const all = profitByStyle(input);
  return (
    all && {
      range: all.range,
      styles: all.rows
        .map(({ id, name, salesCents, grossProfitCents }) => ({
          id,
          name,
          marginPct:
            salesCents === 0
              ? 0
              : roundEvenly((grossProfitCents * 100) / salesCents),
          shortCents: Math.round(
            (salesCents * targetPct) / 100 - grossProfitCents,
          ),
        }))
        .filter(({ shortCents }) => shortCents > 0)
        .toSorted(
          (a, b) => b.shortCents - a.shortCents || a.name.localeCompare(b.name),
        ),
    }
  );
}

// ---------------------------------------------------------------------------
// Cash
// ---------------------------------------------------------------------------

/** How many days of bills are listed when there is no outlook to follow. */
const DAYS_WITHOUT_OUTLOOK = 14;

export type BillDay = {
  day: string;
  bills: DueBill[];
  totalCents: number;
  /** The cash expected at the end of that day. `null`: no outlook for it. */
  balanceCents: number | null;
};

export type CashAhead = {
  /** The days the bills are listed for. They start today. */
  range: DayRange;
  /** `null` when the store has no outlook, or the last one has ended. */
  outlook: {
    /** The day it was worked out. */
    asOfDay: string;
    /** Whether that was before today. */
    isOld: boolean;
    horizonDays: number;
    /** The day `endCents` is expected for. */
    endDay: string;
    /** The same number as "Cash after bills due" on Today. */
    endCents: number;
    /** From today on. */
    points: CashPoint[];
    /** The lowest day ahead, the earliest on a tie. `null` without a day by day line. */
    lowest: CashPoint | null;
  } | null;
  /** Days with a bill, in order. */
  billDays: BillDay[];
  billsCents: number;
  /** Not paid, and due before today. */
  overdue: DueBill[];
};

/**
 * The cash outlook, and the unpaid bills of the days ahead. An outlook can be
 * some days old. The bills always go by the store's own today: one that was due
 * yesterday is overdue, whenever the outlook was worked out.
 */
export function cashAhead({
  today,
  cash,
  bills,
}: {
  today: string;
  cash: CashOutlook | null;
  bills: readonly DueBill[];
}): CashAhead {
  const range = {
    from: today,
    to: addDays(today, cash?.horizonDays ?? DAYS_WITHOUT_OUTLOOK),
  };
  const endDay = cash && addDays(cash.asOfDay, cash.horizonDays);
  const points = cash?.points.filter(({ day }) => day >= today) ?? [];
  const unpaid = bills
    .filter(({ paidOn }) => paidOn === null)
    .toSorted(
      (a, b) =>
        a.dueOn.localeCompare(b.dueOn) ||
        b.amountCents - a.amountCents ||
        a.payee.localeCompare(b.payee),
    );
  const inRange = unpaid.filter(({ dueOn }) => within(dueOn, range));
  const billDays = [...new Set(inRange.map(({ dueOn }) => dueOn))].map(
    (day) => {
      const due = inRange.filter(({ dueOn }) => dueOn === day);
      return {
        day,
        bills: due,
        totalCents: sum(due.map(({ amountCents }) => amountCents)),
        balanceCents:
          points.find((point) => point.day === day)?.balanceCents ?? null,
      };
    },
  );
  return {
    range,
    outlook:
      cash && endDay && endDay >= today
        ? {
            asOfDay: cash.asOfDay,
            isOld: cash.asOfDay < today,
            horizonDays: cash.horizonDays,
            endDay,
            endCents: cash.cashAfterBillsCents,
            points,
            lowest: points.reduce<CashPoint | null>(
              (lowest, point) =>
                lowest === null || point.balanceCents < lowest.balanceCents
                  ? point
                  : lowest,
              null,
            ),
          }
        : null,
    billDays,
    billsCents: sum(inRange.map(({ amountCents }) => amountCents)),
    overdue: unpaid.filter(({ dueOn }) => dueOn < today),
  };
}
