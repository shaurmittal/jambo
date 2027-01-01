import { describe, expect, test } from "vitest";
import { addDays } from "@/lib/time/calendar-day";
import { buildKpis, type CashOutlook, type DailyMetrics } from "./kpis";
import {
  buildStatement,
  cashAhead,
  profitHistoryRange,
  styleProfits,
  stylesUnderTarget,
  weeklyGrossProfit,
  type DueBill,
  type Expense,
} from "./profit";

const TODAY = "2027-01-02";
const daysAgo = (count: number) => addDays(TODAY, -count);

/** Every day from `first` to `last` days ago with the same numbers. */
function recorded(
  first: number,
  last: number,
  salesCents: number,
  cogsCents: number,
): DailyMetrics[] {
  return Array.from({ length: first - last + 1 }, (_, index) => ({
    day: daysAgo(first - index),
    salesCents,
    cogsCents,
    missedDemandCents: 0,
    missedDemandRequests: 0,
  }));
}

const spent = (
  category: Expense["category"],
  ago: number,
  amountCents: number,
  note: string | null = null,
): Expense => ({ category, day: daysAgo(ago), amountCents, note });

// $1,000 a day now against $900 a day before. The margin goes from 50% to 46%.
const days = [
  ...recorded(60, 31, 900_00, 450_00),
  ...recorded(30, 1, 1000_00, 540_00),
];
const expenses = [
  spent("rent", 23, 4400_00, "Rent"),
  spent("rent", 53, 4400_00, "Rent"),
  spent("wages", 5, 3000_00),
  spent("wages", 20, 3000_00),
  spent("wages", 50, 5000_00),
  spent("marketing", 40, 250_00, "Ads"),
];

const statement = (
  over: Partial<Parameters<typeof buildStatement>[0]> = {},
) => {
  const built = buildStatement({ today: TODAY, days, expenses, ...over });
  if (!built) throw new Error("Expected a statement");
  return built;
};

test("reads 60 days, ending yesterday", () => {
  expect(profitHistoryRange(TODAY)).toEqual({
    from: "2026-11-03",
    to: "2027-01-01",
  });
});

describe("the statement", () => {
  test("goes from sales down to what is left", () => {
    const { sales, costOfGoods, grossProfit, margin, running } = statement();
    expect(sales.cents).toBe(30_000_00);
    expect(costOfGoods.cents).toBe(16_200_00);
    expect(grossProfit.cents).toBe(13_800_00);
    expect(margin?.wholePct).toBe(46);
    expect(running?.total.cents).toBe(10_400_00);
    expect(running?.left.cents).toBe(3_400_00);
  });

  test("compares each line with the 30 days before", () => {
    const { sales, costOfGoods, grossProfit, margin, running } = statement();
    expect(sales.change).toEqual({
      cents: 3000_00,
      pct: 11,
      verdict: "better",
    });
    // More cost of goods is neither good nor bad by itself.
    expect(costOfGoods.change).toEqual({
      cents: 2700_00,
      pct: 20,
      verdict: null,
    });
    expect(grossProfit.change).toEqual({
      cents: 300_00,
      pct: 2,
      verdict: "better",
    });
    expect(margin).toEqual({
      wholePct: 46,
      changePoints: -4,
      verdict: "worse",
    });
    expect(running?.total.change).toMatchObject({
      cents: 750_00,
      verdict: "worse",
    });
    expect(running?.left.change).toEqual({
      cents: -450_00,
      pct: -12,
      verdict: "worse",
    });
  });

  test("shows what is left before and after the owner's pay", () => {
    const { running } = statement({
      expenses: [
        ...expenses,
        spent("owner_pay", 7, 2000_00, "The owner's salary"),
        spent("owner_pay", 37, 1500_00, "The owner's salary"),
      ],
    });
    expect(running?.lines.map(({ category }) => category)).not.toContain(
      "owner_pay",
    );
    expect(running?.total.cents).toBe(10_400_00);
    expect(running?.beforeOwnerPay.cents).toBe(3_400_00);
    expect(running?.ownerPay).toEqual({
      cents: 2000_00,
      change: { cents: 500_00, pct: 33, verdict: null },
    });
    expect(running?.left.cents).toBe(1_400_00);
    expect(running?.left.change?.cents).toBe(-950_00);
  });

  test("without a record of the owner's pay, both are the same", () => {
    const { running } = statement();
    expect(running?.ownerPay).toBeNull();
    expect(running?.left).toEqual(running?.beforeOwnerPay);
  });

  test("puts the largest cost first and keeps one that has gone", () => {
    const lines = statement().running?.lines ?? [];
    expect(lines.map(({ category, cents }) => [category, cents])).toEqual([
      ["wages", 6000_00],
      ["rent", 4400_00],
      ["marketing", 0],
    ]);
    expect(lines[1].change).toEqual({ cents: 0, pct: 0, verdict: "same" });
    expect(lines[2].change).toEqual({
      cents: -250_00,
      pct: -100,
      verdict: "better",
    });
  });

  test("the lines add up to the total", () => {
    const { running } = statement();
    const added = running?.lines.reduce((sum, { cents }) => sum + cents, 0);
    expect(added).toBe(running?.total.cents);
  });

  test("says what a category is made of", () => {
    const { running } = statement({
      expenses: [
        spent("other", 3, 320_00, "Cleaning"),
        spent("other", 10, 320_00, "Cleaning"),
        spent("other", 8, 2400_00, "Damaged stock"),
        spent("other", 9, 5_00),
      ],
    });
    expect(running?.lines[0].parts).toEqual([
      { note: "Damaged stock", cents: 2400_00 },
      { note: "Cleaning", cents: 640_00 },
      { note: "Without a note", cents: 5_00 },
    ]);
  });

  test("shows the same sales and margin as Today's month", () => {
    const today = buildKpis({
      period: "month",
      today: TODAY,
      days,
      cash: null,
      grossMarginTargetPct: 48,
    });
    const { sales, margin } = statement();
    expect(sales.cents).toBe(today.sales?.salesCents);
    expect(sales.change?.pct).toBe(today.sales?.changePct);
    expect(margin?.wholePct).toBe(today.grossMargin?.marginWholePct);
  });

  test("a loss is below zero", () => {
    const { running } = statement({
      expenses: [spent("rent", 4, 20_000_00), spent("rent", 50, 1_00)],
    });
    expect(running?.left.cents).toBe(-6_200_00);
    expect(running?.left.change?.verdict).toBe("worse");
  });

  test("a change that rounds to nothing is neither better nor worse", () => {
    const { running } = statement({
      expenses: [spent("rent", 4, 4410_00), spent("rent", 50, 4400_00)],
    });
    expect(running?.total.change).toEqual({
      cents: 10_00,
      pct: 0,
      verdict: "same",
    });
  });

  test("there is no percentage when it starts from a loss", () => {
    const { running } = statement({
      expenses: [spent("rent", 4, 1_00), spent("rent", 50, 20_000_00)],
    });
    expect(running?.left.change?.pct).toBeNull();
    expect(running?.left.change?.verdict).toBe("better");
  });
});

describe("when something is missing", () => {
  test("no sales recorded: no statement", () => {
    expect(buildStatement({ today: TODAY, days: [], expenses })).toBeNull();
    // Only older days, which are not these 30 days.
    expect(
      buildStatement({
        today: TODAY,
        days: recorded(60, 31, 900_00, 450_00),
        expenses,
      }),
    ).toBeNull();
  });

  test("no expenses recorded: nothing is said about what is left", () => {
    const { grossProfit, running } = statement({
      expenses: [spent("rent", 50, 4400_00)],
    });
    expect(grossProfit.cents).toBe(13_800_00);
    expect(running).toBeNull();
  });

  test("too few days before: nothing is compared", () => {
    const { sales, grossProfit, margin, running, daysWithSales } = statement({
      days: [
        ...recorded(35, 31, 900_00, 450_00),
        ...recorded(30, 1, 1000_00, 540_00),
      ],
    });
    expect(daysWithSales).toBe(30);
    expect(sales.change).toBeNull();
    expect(grossProfit.change).toBeNull();
    expect(margin).toMatchObject({ changePoints: null, verdict: null });
    expect(running?.left.change).toBeNull();
    // The expenses go back far enough, so those can still be compared.
    expect(running?.total.change?.cents).toBe(750_00);
  });

  test("expenses recorded only from part-way: they are not compared", () => {
    const { sales, running } = statement({
      expenses: [spent("wages", 33, 100_00), spent("wages", 5, 3000_00)],
    });
    expect(sales.change).not.toBeNull();
    expect(running?.total).toEqual({ cents: 3000_00, change: null });
    expect(running?.left.change).toBeNull();
  });

  test("sales of zero have no margin", () => {
    expect(statement({ days: recorded(30, 1, 0, 0) }).margin).toBeNull();
  });
});

describe("records that stop before yesterday", () => {
  /** The same rows, looked at some days later. */
  const later = (count: number) => addDays(TODAY, count);
  const wages = recorded(60, 1, 0, 0).map(({ day }) => ({
    category: "wages" as const,
    day,
    amountCents: 100_00,
    note: null,
  }));
  const rent = [spent("rent", 23, 4400_00), spent("rent", 53, 4400_00)];

  test("up to date, everything is compared and nothing is missing", () => {
    const { missing, running } = statement({ expenses: [...wages, ...rent] });
    expect(missing).toEqual([]);
    expect(running?.left.change).not.toBeNull();
  });

  test("four days later, wages and sales are not called better or worse", () => {
    const { missing, sales, margin, running } = statement({
      today: later(4),
      expenses: [...wages, ...rent],
    });
    expect(missing).toEqual([
      { what: "sales", lastDay: daysAgo(1) },
      { what: "wages", lastDay: daysAgo(1) },
    ]);
    expect(sales.change).toBeNull();
    expect(margin?.changePoints).toBeNull();
    const lineOf = (name: string) =>
      running?.lines.find(({ category }) => category === name);
    expect(lineOf("wages")?.change).toBeNull();
    // The rent is up to date: it comes once a month.
    expect(lineOf("rent")?.change).not.toBeNull();
    expect(running?.total.change).toBeNull();
    expect(running?.beforeOwnerPay.change).toBeNull();
    expect(running?.left.change).toBeNull();
  });

  test("missing wages alone are enough to compare nothing that is left", () => {
    const { missing, sales, running } = statement({
      expenses: [...wages.filter(({ day }) => day < daysAgo(4)), ...rent],
    });
    expect(missing).toEqual([{ what: "wages", lastDay: daysAgo(5) }]);
    expect(sales.change).not.toBeNull();
    expect(running?.left.change).toBeNull();
  });

  test("a day the store is always closed is not missing", () => {
    // The seventh day of each week has no row, and that was yesterday.
    const isOpen = ({ day }: { day: string }) =>
      new Date(`${day}T00:00:00Z`).getUTCDay() !==
      new Date(`${daysAgo(1)}T00:00:00Z`).getUTCDay();
    expect(
      statement({
        days: days.filter(isOpen),
        expenses: [...wages.filter(isOpen), ...rent],
      }).missing,
    ).toEqual([]);
  });

  test("rent that fell in one of the periods only makes neither look better", () => {
    const { missing, unevenRent, running } = statement({
      expenses: [...wages, spent("rent", 31, 4400_00)],
    });
    expect(missing).toEqual([]);
    expect(unevenRent).toEqual({ now: 0, before: 1 });
    expect(
      running?.lines.find(({ category }) => category === "rent"),
    ).toMatchObject({ cents: 0, change: null });
    expect(running?.left.change).toBeNull();
  });
});

describe("gross profit by week", () => {
  test("covers the last 8 full weeks, ending yesterday", () => {
    const weeks = weeklyGrossProfit(days, TODAY);
    expect(weeks).toHaveLength(8);
    expect(weeks[0].range).toEqual({ from: daysAgo(56), to: daysAgo(50) });
    expect(weeks[7]).toEqual({
      range: { from: daysAgo(7), to: daysAgo(1) },
      daysRecorded: 7,
      grossProfitCents: 7 * 460_00,
    });
    expect(weeks[0].grossProfitCents).toBe(7 * 450_00);
  });

  test("a week the records do not fully cover is unknown, not low", () => {
    const weeks = weeklyGrossProfit(recorded(17, 1, 1000_00, 540_00), TODAY);
    expect(weeks.map((week) => week.grossProfitCents)).toEqual([
      ...Array(6).fill(null),
      7 * 460_00,
      7 * 460_00,
    ]);
  });

  test("a week that misses days is unknown, and says how many it has", () => {
    const weeks = weeklyGrossProfit(
      days.filter(({ day }) => day < daysAgo(6)),
      TODAY,
    );
    expect(weeks[7]).toMatchObject({ daysRecorded: 1, grossProfitCents: null });
    expect(weeks[6].grossProfitCents).toBe(7 * 460_00);
  });

  test("a new store's gaps are not taken for days it is closed", () => {
    const weeks = weeklyGrossProfit(
      [...recorded(8, 8, 1000_00, 540_00), ...recorded(1, 1, 1000_00, 540_00)],
      TODAY,
    );
    expect(weeks[7]).toMatchObject({ daysRecorded: 1, grossProfitCents: null });
  });

  test("a store that closes one day a week still has its weeks", () => {
    const open = days.filter((_, index) => index % 7 !== 0);
    const weeks = weeklyGrossProfit(open, TODAY);
    expect(weeks.every((week) => week.grossProfitCents !== null)).toBe(true);
  });
});

describe("what made the most and the least", () => {
  const styles = Array.from({ length: 8 }, (_, index) => ({
    id: `s${index}`,
    name: `Style ${index}`,
    unitCostCents: 50_00,
  }));
  /** Style n sells n pairs a week at $100, for six weeks. */
  const weeks = styles.flatMap(({ id }, index) =>
    [6, 5, 4, 3, 2, 1].map((ago) => ({
      styleId: id,
      weekStart: daysAgo(7 * ago),
      units: index,
      salesCents: index * 100_00,
    })),
  );

  test("takes the newest four full weeks and says which", () => {
    const result = styleProfits({ styles, weeks, today: TODAY });
    expect(result?.weeks).toBe(4);
    expect(result?.range).toEqual({ from: daysAgo(28), to: daysAgo(1) });
    expect(result?.most[0]).toEqual({
      id: "s7",
      name: "Style 7",
      units: 28,
      salesCents: 2800_00,
      grossProfitCents: 1400_00,
    });
  });

  test("never lists a style twice, and the lowest comes first", () => {
    const result = styleProfits({ styles, weeks, today: TODAY });
    expect(result?.most.map(({ id }) => id)).toEqual([
      "s7",
      "s6",
      "s5",
      "s4",
      "s3",
    ]);
    expect(result?.least.map(({ id }) => id)).toEqual(["s0", "s1", "s2"]);
  });

  test("a style sold under its cost is among the least, never the most", () => {
    const result = styleProfits({
      styles: [styles[0]],
      weeks: [
        { styleId: "s0", weekStart: daysAgo(7), units: 2, salesCents: 80_00 },
      ],
      today: TODAY,
    });
    expect(result?.most).toEqual([]);
    expect(result?.least[0].grossProfitCents).toBe(-20_00);
  });

  test("a style with nothing recorded is left out", () => {
    const result = styleProfits({
      styles,
      weeks: weeks.filter(({ styleId }) => styleId !== "s0"),
      today: TODAY,
    });
    expect(result?.least.map(({ id }) => id)).not.toContain("s0");
  });

  test("a week that is not over does not count", () => {
    const running = { styleId: "s1", units: 9, salesCents: 900_00 };
    expect(
      styleProfits({
        styles,
        weeks: [{ ...running, weekStart: daysAgo(3) }],
        today: TODAY,
      }),
    ).toBeNull();
  });
});

test("the styles under the target, by the dollars they are short", () => {
  const sold = (styleId: string, units: number, salesCents: number) => ({
    styleId,
    weekStart: daysAgo(7),
    units,
    salesCents,
  });
  const result = stylesUnderTarget(
    {
      styles: [
        { id: "a", name: "Low, sells little", unitCostCents: 90_00 },
        { id: "b", name: "A bit low, sells a lot", unitCostCents: 55_00 },
        { id: "c", name: "Above", unitCostCents: 40_00 },
        { id: "d", name: "Not sold", unitCostCents: 90_00 },
      ],
      weeks: [
        sold("a", 1, 100_00),
        sold("b", 50, 5000_00),
        sold("c", 10, 1000_00),
        sold("d", 0, 0),
      ],
      today: TODAY,
    },
    48,
  );
  expect(result?.styles).toEqual([
    {
      id: "b",
      name: "A bit low, sells a lot",
      marginPct: 45,
      shortCents: 150_00,
    },
    { id: "a", name: "Low, sells little", marginPct: 10, shortCents: 38_00 },
  ]);
});

describe("cash ahead", () => {
  const bill = (
    id: string,
    inDays: number,
    amountCents: number,
    paidOn: string | null = null,
  ): DueBill => ({
    id,
    payee: id,
    kind: "other",
    amountCents,
    dueOn: addDays(TODAY, inDays),
    paidOn,
  });
  const cash: CashOutlook = {
    asOfDay: TODAY,
    horizonDays: 14,
    cashAfterBillsCents: 18_400_00,
    points: [23_100_00, 19_000_00, 18_400_00].map((balanceCents, index) => ({
      day: addDays(TODAY, index * 7),
      balanceCents,
    })),
  };
  const bills = [
    bill("late", -2, 50_00),
    bill("payroll", 14, 900_00),
    bill("rent", 7, 4400_00),
    bill("power", 7, 600_00),
    bill("paid", 7, 70_00, TODAY),
    bill("far", 15, 80_00),
  ];

  test("puts the unpaid bills on their days, with the cash after them", () => {
    const ahead = cashAhead({ today: TODAY, cash, bills });
    expect(
      ahead.billDays.map(({ day, totalCents, balanceCents, bills: due }) => [
        day,
        due.map(({ id }) => id),
        totalCents,
        balanceCents,
      ]),
    ).toEqual([
      [addDays(TODAY, 7), ["rent", "power"], 5000_00, 19_000_00],
      [addDays(TODAY, 14), ["payroll"], 900_00, 18_400_00],
    ]);
    expect(ahead.billsCents).toBe(5900_00);
    expect(ahead.overdue.map(({ id }) => id)).toEqual(["late"]);
  });

  test("ends on the number Today shows, and knows the lowest day", () => {
    const { outlook } = cashAhead({ today: TODAY, cash, bills });
    expect(outlook?.endCents).toBe(cash.cashAfterBillsCents);
    expect(outlook?.lowest).toEqual(cash.points[2]);
  });

  describe("an outlook worked out four days ago", () => {
    const today = addDays(TODAY, 4);
    const ahead = cashAhead({
      today,
      cash,
      bills: [bill("Nike", 3, 3372_00), ...bills],
    });

    test("bills go by the store's own today", () => {
      expect(ahead.overdue.map(({ id }) => id)).toEqual(["late", "Nike"]);
      expect(ahead.range).toEqual({ from: today, to: addDays(today, 14) });
      expect(
        ahead.billDays.flatMap(({ bills: due }) => due.map(({ id }) => id)),
      ).toEqual(["rent", "power", "payroll", "far"]);
      // The outlook stops before this one.
      expect(ahead.billDays.at(-1)?.balanceCents).toBeNull();
    });

    test("it says which day it is from, and keeps to the days ahead", () => {
      expect(ahead.outlook).toMatchObject({
        asOfDay: TODAY,
        endDay: addDays(TODAY, 14),
        isOld: true,
        lowest: cash.points[2],
      });
      expect(ahead.outlook?.points).toEqual(cash.points.slice(1));
    });

    test("one that has ended says nothing about the days ahead", () => {
      const ended = cashAhead({ today: addDays(TODAY, 15), cash, bills });
      expect(ended.outlook).toBeNull();
    });
  });

  test("without an outlook the bills are still there, without a balance", () => {
    const ahead = cashAhead({ today: TODAY, cash: null, bills });
    expect(ahead.outlook).toBeNull();
    expect(ahead.billDays).toHaveLength(2);
    expect(ahead.billDays[0].balanceCents).toBeNull();
  });

  test("without a day by day line there is no lowest day", () => {
    const ahead = cashAhead({
      today: TODAY,
      cash: { ...cash, points: [] },
      bills,
    });
    expect(ahead.outlook?.lowest).toBeNull();
    expect(ahead.billDays[0].balanceCents).toBeNull();
  });
});
