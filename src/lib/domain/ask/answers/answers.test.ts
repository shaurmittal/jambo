import { describe, expect, test } from "vitest";
import { addDays } from "@/lib/time/calendar-day";
import { buildKpis, type DailyMetrics } from "../../kpis";
import type { DemandRequest } from "../../missed-demand";
import {
  buildStatement,
  cashAhead,
  styleProfits,
  stylesUnderTarget,
} from "../../profit";
import type { PurchaseOrder } from "../../purchasing";
import { stockTotals, type StockStyle } from "../../stock";
import { supplierSummaries } from "../../suppliers";
import { demoWeekInput } from "../../test-support/demo-week";
import type { Answer } from "./answer";
import { bestSupplierAnswer, onTheWayAnswer, supplierAnswer } from "./buying";
import {
  missedDemandAnswer,
  sizesAskedAnswer,
  whatToOrderAnswer,
} from "./demand";
import {
  bestStylesAnswer,
  cashAnswer,
  marginAnswer,
  profitAnswer,
  salesAnswer,
  worstStylesAnswer,
} from "./money";
import {
  sizesOutAnswer,
  slowStockAnswer,
  stockTotalAnswer,
  styleStockAnswer,
} from "./stock";
import { onNowAnswer, staffingAnswer } from "./team";

/** A Friday. */
const TODAY = "2027-01-01";
const store = {
  today: TODAY,
  currency: "USD",
  timeZone: "America/New_York",
};
const ago = (days: number) => addDays(TODAY, -days);
const valueOf = (answer: Answer, label: string) =>
  answer.numbers.find((number) => number.label === label)?.value;

const reorder = { title: "Reorder Nike Air Max 90", href: "/today" };

// ---------------------------------------------------------------------------
// Money
// ---------------------------------------------------------------------------

const days: DailyMetrics[] = Array.from({ length: 60 }, (_, index) => ({
  day: ago(60 - index),
  salesCents: index === 59 ? 4820_00 : index === 52 ? 4463_00 : 5000_00,
  cogsCents: 2650_00,
  missedDemandCents: 0,
  missedDemandRequests: 0,
}));
const kpis = (period: "today" | "week" | "month", rows = days, target = 48) =>
  buildKpis({
    period,
    today: TODAY,
    days: rows,
    cash: null,
    grossMarginTargetPct: target,
  });

describe("sales", () => {
  test("yesterday against the same weekday a week before", () => {
    const answer = salesAnswer(kpis("today"), store);
    expect(answer.text).toBe(
      "You sold $4,820 on Thu, Dec 31. That is 8% more than the Thursday before.",
    );
    expect(answer.numbers).toEqual([
      { label: "Thu, Dec 31", value: "$4,820" },
      { label: "Thu, Dec 24", value: "$4,463" },
      { label: "Change", value: "+8%" },
    ]);
  });

  test("asked about today, it says today isn't over", () => {
    expect(salesAnswer(kpis("today"), store, true).text).toMatch(
      /^Today isn't over yet, so this is yesterday\. You sold/,
    );
  });

  test("a month links to Today's month", () => {
    const answer = salesAnswer(kpis("month"), store);
    expect(answer.text).toContain("over Dec 2 – Dec 31");
    expect(answer.link.href).toBe("/today?period=month");
  });

  test("days without records are said, and one day has none to miss", () => {
    const half = days.slice(-14);
    expect(salesAnswer(kpis("month", half), store).text).toContain(
      "Sales are recorded for 14 of these 30 days.",
    );
    expect(salesAnswer(kpis("month"), store).text).not.toContain("recorded");
    expect(salesAnswer(kpis("today", half), store).text).not.toContain(
      "recorded",
    );
  });

  test("nothing recorded is said, and never shown as $0", () => {
    const answer = salesAnswer(kpis("today", []), store);
    expect(answer.text).toBe("No sales are recorded for Thu, Dec 31.");
    expect(answer.numbers).toEqual([]);
  });
});

const styleSales = {
  today: TODAY,
  styles: [
    { id: "a", name: "Low margin", unitCostCents: 60_00 },
    { id: "b", name: "High margin", unitCostCents: 30_00 },
    { id: "c", name: "Unsold", unitCostCents: 30_00 },
  ],
  weeks: [
    { styleId: "a", weekStart: ago(7), units: 10, salesCents: 1000_00 },
    { styleId: "b", weekStart: ago(7), units: 20, salesCents: 2000_00 },
    { styleId: "c", weekStart: ago(7), units: 0, salesCents: 0 },
  ],
};

describe("margin", () => {
  const answerFor = (target: number, rows = days) =>
    marginAnswer(
      {
        yesterday: kpis("today", rows, target),
        month: kpis("month", rows, target),
        under: stylesUnderTarget(styleSales, target),
      },
      store,
    );

  test("under the target, it names the styles that pull it down", () => {
    const answer = answerFor(48);
    expect(answer.text).toBe(
      "Your gross margin was 47% over the last 30 days. That is under your target of 48%. Yesterday alone it was 45%. Selling below that margin and pulling it down most: Low margin.",
    );
    expect(valueOf(answer, "Low margin")).toBe("40%, $80 short of target");
  });

  test("on target, it blames nothing", () => {
    const answer = answerFor(40);
    expect(answer.text).toContain("That meets your target of 40%.");
    expect(answer.numbers.map(({ label }) => label)).toEqual([
      "Last 30 days",
      "Yesterday",
      "Target",
    ]);
  });

  test("without sales there is no margin", () => {
    expect(answerFor(48, []).numbers).toEqual([]);
  });
});

describe("profit", () => {
  const spent = (
    category: "rent" | "owner_pay",
    amountCents: number,
    day = ago(5),
  ) => ({ category, day, amountCents, note: null });

  test("what is left, before and after the owner's pay", () => {
    const expenses = [spent("rent", 20_000_00), spent("owner_pay", 10_000_00)];
    const answer = profitAnswer(
      buildStatement({ today: TODAY, days, expenses }),
      store,
    );
    // 30 days: $149,283 of sales less $79,500 for the goods.
    expect(answer.text).toBe(
      "The store had $39,783 left over Dec 2 – Dec 31, after all costs on record and the owner's pay. Before the owner's pay it was $49,783.",
    );
    expect(answer.unknown).toContain("income tax");
    expect(answer.unknown).not.toContain("owner");
  });

  test("a loss is called a loss", () => {
    const answer = profitAnswer(
      buildStatement({
        today: TODAY,
        days,
        expenses: [spent("rent", 100_000_00)],
      }),
      store,
    );
    expect(answer.text).toMatch(/^The store lost \$30,217 over/);
    expect(answer.unknown).toContain("No pay for the owner is recorded.");
  });

  test("costs that stopped being recorded are said", () => {
    const wages = days.slice(0, -4).map(({ day }) => ({
      category: "wages" as const,
      day,
      amountCents: 100_00,
      note: null,
    }));
    expect(
      profitAnswer(
        buildStatement({ today: TODAY, days, expenses: wages }),
        store,
      ).text,
    ).toContain("nothing is recorded for wages after Dec 27");
  });

  test("days without records are said", () => {
    const expenses = [spent("rent", 1_000_00)];
    const half = days.slice(-14);
    expect(
      profitAnswer(
        buildStatement({ today: TODAY, days: half, expenses }),
        store,
      ).text,
    ).toContain("Sales are recorded for 14 of these 30 days.");
  });

  test("without running costs it doesn't say what is left", () => {
    const answer = profitAnswer(
      buildStatement({ today: TODAY, days, expenses: [] }),
      store,
    );
    expect(answer.text).toContain("can't say what is left");
    expect(valueOf(answer, "Left")).toBeUndefined();
  });

  test("without sales there is nothing to show", () => {
    expect(profitAnswer(null, store).numbers).toEqual([]);
  });
});

test("the styles that made the most, and those that sold nothing", () => {
  const answer = bestStylesAnswer(styleProfits(styleSales), store);
  expect(answer.text).toBe(
    "High margin made the most over Dec 25 – Dec 31: $1,400 of gross profit from 20 sales. Unsold sold nothing.",
  );
  expect(bestStylesAnswer(null, store).numbers).toEqual([]);
});

test("the styles that made the least come first when that was asked", () => {
  const answer = worstStylesAnswer(styleProfits(styleSales), store);
  expect(answer.text).toBe("Unsold sold nothing over Dec 25 – Dec 31.");
  expect(answer.numbers).toEqual([{ label: "Unsold", value: "$0" }]);
  const sold = worstStylesAnswer(
    {
      range: { from: ago(28), to: ago(1) },
      weeks: 4,
      most: [],
      least: [
        {
          id: "a",
          name: "Low",
          units: 3,
          salesCents: 90_00,
          grossProfitCents: -6_00,
        },
      ],
    },
    store,
  );
  expect(sold.text).toBe(
    "Low made the least over Dec 4 – Dec 31: -$6 of gross profit from 3 sales.",
  );
  expect(worstStylesAnswer(null, store).numbers).toEqual([]);
});

describe("cash", () => {
  const bill = (id: string, inDays: number, amountCents: number) => ({
    id,
    payee: id,
    kind: "other" as const,
    amountCents,
    dueOn: addDays(TODAY, inDays),
    paidOn: null,
  });
  const cash = {
    asOfDay: TODAY,
    horizonDays: 14,
    cashAfterBillsCents: 18_400_00,
    points: [
      { day: TODAY, balanceCents: 23_100_00 },
      { day: addDays(TODAY, 12), balanceCents: 17_200_00 },
      { day: addDays(TODAY, 14), balanceCents: 18_400_00 },
    ],
  };

  test("what is left, the next bill and the lowest day", () => {
    const answer = cashAnswer(
      cashAhead({
        today: TODAY,
        cash,
        bills: [bill("Rent", 8, 4400_00), bill("Nike", 3, 3372_00)],
      }),
      store,
    );
    expect(answer.text).toBe(
      "About $18,400 is expected to be left after the bills of the next 14 days. The next bill is Nike, $3,372, due Mon, Jan 4.",
    );
    expect(valueOf(answer, "Lowest, on Wed, Jan 13")).toBe("$17,200");
    expect(valueOf(answer, "These bills together")).toBe("$7,772");
  });

  test("four days later a bill is overdue, and the outlook says its age", () => {
    const answer = cashAnswer(
      cashAhead({
        today: addDays(TODAY, 4),
        cash,
        bills: [bill("Rent", 8, 4400_00), bill("Nike", 3, 3372_00)],
      }),
      store,
    );
    expect(answer.text).toBe(
      "About $18,400 is expected to be left on Fri, Jan 15. That was worked out on Fri, Jan 1 and has not been updated since. 1 bill is past due: Nike, $3,372. The next bill is Rent, $4,400, due Sat, Jan 9.",
    );
    expect(valueOf(answer, "Expected on Fri, Jan 15")).toBe("$18,400");
  });

  test("no outlook and no bills", () => {
    const answer = cashAnswer(
      cashAhead({ today: TODAY, cash: null, bills: [bill("Late", -2, 5_00)] }),
      store,
    );
    expect(answer.text).toBe(
      "There is no cash outlook for these days, so Jambo can't say how much will be left. 1 bill is past due: Late, $5. No bill is recorded as due by Fri, Jan 15.",
    );
  });
});

// ---------------------------------------------------------------------------
// Stock
// ---------------------------------------------------------------------------

const airMax: StockStyle = {
  id: "air-max",
  name: "Nike Air Max 90",
  supplier: "Nike",
  category: "sneakers",
  priceCents: 150_00,
  unitCostCents: 90_00,
  firstStockedOn: ago(200),
  lastSoldOn: ago(6),
  sizes: [
    { size: "8", onHand: 3, soldLast28Days: 2 },
    { size: "9", onHand: 0, soldLast28Days: 6 },
    { size: "9.5", onHand: 0, soldLast28Days: 4 },
  ],
};
const boots: StockStyle = {
  ...airMax,
  id: "boots",
  name: "Fall Boots",
  category: "boots",
  lastSoldOn: ago(41),
  sizes: [{ size: "9", onHand: 31, soldLast28Days: 0 }],
};
const full: StockStyle = {
  ...airMax,
  id: "full",
  name: "Full",
  sizes: [{ size: "9", onHand: 4, soldLast28Days: 4 }],
};

describe("one style", () => {
  const answerFor = (
    over: Partial<Parameters<typeof styleStockAnswer>[0]> = {},
  ) =>
    styleStockAnswer(
      { style: airMax, size: null, orders: [], suggestion: reorder, ...over },
      store,
    );

  test("how many, what is out, and every size", () => {
    const answer = answerFor();
    expect(answer.text).toBe(
      "You have 3 pairs of Nike Air Max 90. Sizes 9 and 9.5 are out. 12 were sold in the last 28 days. None are on order.",
    );
    expect(valueOf(answer, "Size 8")).toBe("3 pairs");
    expect(valueOf(answer, "Size 9")).toBe("Out");
    expect(valueOf(answer, "Price and cost")).toBe(
      "$150 and $90, a 40% margin",
    );
    expect(answer.link.href).toBe("/stock?style=air-max");
    expect(answer.suggestion).toEqual(reorder);
  });

  test("the size that was asked for comes first", () => {
    expect(answerFor({ size: "9.5" }).text).toMatch(
      /^Nike Air Max 90 in size 9.5 is out\./,
    );
    expect(answerFor({ size: "15" }).text).toMatch(
      /^Nike Air Max 90 doesn't come in size 15 here\./,
    );
  });

  test("what is on order, and a late order is not called expected", () => {
    const text = answerFor({ orders: [order({ expectedOn: ago(8) })] }).text;
    expect(text).toContain(
      "12 pairs are on order, promised for Thu, Dec 24 and not here yet.",
    );
    expect(
      answerFor({ orders: [order({ expectedOn: addDays(TODAY, 3) })] }).text,
    ).toContain("expected Mon, Jan 4.");
  });

  test("sold out", () => {
    const sizes = airMax.sizes.map((size) => ({ ...size, onHand: 0 }));
    expect(answerFor({ style: { ...airMax, sizes } }).text).toBe(
      "Nike Air Max 90 is sold out in every size. 12 were sold in the last 28 days. None are on order.",
    );
  });
});

describe("the whole shelf", () => {
  const styles = [airMax, boots, full];

  test("the total is the Stock page's own", () => {
    const totals = stockTotals(styles, TODAY);
    const answer = stockTotalAnswer(styles, store);
    expect(answer.text).toBe(
      "You have 38 pairs in 3 styles. That is $3,420 at cost.",
    );
    expect(totals).toMatchObject({ pairs: 38, costCents: 3420_00 });
    expect(stockTotalAnswer([], store).text).toBe("No stock is on record yet.");
  });

  test("sizes out", () => {
    const answer = sizesOutAnswer({ styles, suggestion: null }, store);
    expect(answer.text).toBe(
      "1 style has at least one size out. Nike Air Max 90 has the most out: 2 of its 3 sizes.",
    );
    expect(valueOf(answer, "Nike Air Max 90")).toBe("9, 9.5");
    expect(
      sizesOutAnswer({ styles: [full], suggestion: null }, store).text,
    ).toMatch(/^No size is out/);
  });

  test("slow stock and the money in it", () => {
    const answer = slowStockAnswer({ styles, suggestion: null }, store);
    expect(answer.text).toBe(
      "1 style has not sold for more than 28 days. It holds $2,790 at cost.",
    );
    expect(valueOf(answer, "Fall Boots")).toBe("31 pairs, $2,790");
    expect(
      slowStockAnswer({ styles: [full], suggestion: null }, store).text,
    ).toMatch(/^Nothing is slow/);
  });

  test("a long list says how many more there are", () => {
    const many = Array.from({ length: 7 }, (_, index) => ({
      ...airMax,
      id: `${index}`,
      name: `Style ${index}`,
    }));
    const { numbers } = sizesOutAnswer(
      { styles: many, suggestion: null },
      store,
    );
    expect(numbers).toHaveLength(6);
    expect(numbers[5].label).toBe("And 2 more styles");
  });

  test("the style with the most sizes out is on top, and a tie names nobody", () => {
    const oneOut = {
      ...airMax,
      id: "one",
      name: "One out",
      sizes: [
        // It sells fast, so it runs out before the others do.
        { size: "8", onHand: 1, soldLast28Days: 90 },
        { size: "9", onHand: 0, soldLast28Days: 9 },
      ],
    };
    const answerFor = (all: StockStyle[]) =>
      sizesOutAnswer({ styles: all, suggestion: null }, store);
    expect(answerFor([oneOut, airMax]).numbers[0].label).toBe(
      "Nike Air Max 90",
    );
    expect(answerFor([oneOut, { ...oneOut, id: "two" }]).text).toBe(
      "2 styles have at least one size out.",
    );
  });
});

// ---------------------------------------------------------------------------
// Demand
// ---------------------------------------------------------------------------

const request = (over: Partial<DemandRequest>): DemandRequest => ({
  id: crypto.randomUUID(),
  day: ago(2),
  requestedAt: `${ago(2)}T17:00:00Z`,
  styleId: "air-max",
  styleName: "Nike Air Max 90",
  size: "9",
  outcome: "left",
  boughtInstead: null,
  valueCents: 150_00,
  loggedBy: "Priya",
  ...over,
});
const requests = [
  request({}),
  request({ size: "9.5", outcome: "bought_other" }),
  request({ size: "9" }),
  request({ styleId: "full", styleName: "Full", valueCents: null }),
  request({ day: ago(20), size: "8" }),
  request({ day: TODAY }),
];

describe("what customers asked for", () => {
  test("this week, without today's", () => {
    const answer = missedDemandAnswer(requests, "week", store);
    expect(answer.text).toBe(
      "Customers asked for something you could not sell them 4 times in the last 7 full days (Dec 25 – Dec 31), worth $450 at full price. The price of 1 of them isn't known. 3 left without buying. Nike Air Max 90 was asked for most.",
    );
    expect(answer.link.href).toBe("/missed-demand");
  });

  test("nothing written down is not the same as nobody asking", () => {
    const answer = missedDemandAnswer([], "week", store);
    expect(answer.text).toMatch(/^Nobody wrote down a request/);
    expect(answer.unknown).toContain("doesn't mean nobody asked");
  });

  test("the sizes of one style", () => {
    const answer = sizesAskedAnswer(
      { requests, style: airMax, period: "month" },
      store,
    );
    expect(answer.text).toContain("was asked for 4 times");
    expect(answer.numbers[0]).toEqual({ label: "Size 9", value: "2 requests" });
    expect(answer.link.href).toBe("/missed-demand?period=month");
  });

  test("the styles wanted most, with their sizes", () => {
    const answer = sizesAskedAnswer(
      { requests, style: null, period: "month" },
      store,
    );
    expect(valueOf(answer, "Nike Air Max 90")).toBe("9 ×2, 8, 9.5");
  });
});

describe("what to order", () => {
  const answerFor = (season: string | null, suggestion = reorder) =>
    whatToOrderAnswer(
      { season, style: null, requests, styles: [airMax, full], suggestion },
      store,
    );

  test("a season: it has no forecast, and says what it knows", () => {
    const answer = answerFor("back-to-school");
    expect(answer.text).toBe(
      "Jambo can't tell you that yet, because it has no forecast for back-to-school. What it does know is what people asked for since Dec 2 in sizes that are out now: Nike Air Max 90.",
    );
    // One of the three for size 9 is from today. Size 8 was asked for too, but
    // there are three pairs of it.
    expect(answer.numbers).toEqual([
      { label: "Nike Air Max 90", value: "9 ×3, 9.5" },
    ]);
    expect(answer.suggestion).toEqual(reorder);
  });

  test("never gives an amount to order", () => {
    expect(answerFor(null).text).toContain("can't give you a number to order");
  });
});

// ---------------------------------------------------------------------------
// Buying
// ---------------------------------------------------------------------------

function order(over: Partial<PurchaseOrder> = {}): PurchaseOrder {
  return {
    id: crypto.randomUUID(),
    number: "PO-1048",
    supplierId: "nike",
    supplier: "Nike",
    status: "sent",
    orderedOn: ago(30),
    expectedOn: ago(8),
    receivedOn: null,
    lines: [
      {
        style: "Nike Air Max 90",
        category: "sneakers",
        size: "9",
        quantity: 12,
        receivedQuantity: 0,
        unitCostCents: 90_00,
      },
    ],
    ...over,
  };
}

test("what is on its way and what is late", () => {
  const next = order({ number: "PO-1050", expectedOn: addDays(TODAY, 2) });
  const answer = onTheWayAnswer([next, order()], store);
  expect(answer.text).toBe(
    "2 orders are on their way, with $2,160 of goods still to come, at cost. PO-1048 from Nike is 8 days late. The next one due is PO-1050 from Nike, Sun, Jan 3.",
  );
  expect(valueOf(answer, "PO-1048, Nike")).toBe(
    "12 pairs to come, 8 days late",
  );
  expect(onTheWayAnswer([], store).text).toBe("No order is on its way.");
});

describe("the least reliable supplier", () => {
  const suppliers = ["nike", "vans"].map((id) => ({
    id,
    name: id === "nike" ? "Nike" : "Vans",
    leadTimeDays: 14,
    paymentTermsDays: 30,
    minimumOrderCents: null,
    orderEmail: null,
    notes: null,
  }));
  const received = (supplierId: string, daysLate: number) =>
    order({
      supplierId,
      status: "received",
      expectedOn: ago(20),
      receivedOn: addDays(ago(20), daysLate),
    });
  const summariesOf = (orders: PurchaseOrder[]) =>
    supplierSummaries({ suppliers, orders, bills: [], today: TODAY });
  const answerFor = (orders: PurchaseOrder[]) =>
    supplierAnswer(summariesOf(orders));

  test("the most reliable is the one with the highest share", () => {
    const answer = bestSupplierAnswer(
      summariesOf([
        ...[0, 0, 0].map((late) => received("vans", late)),
        ...[0, 3, 4].map((late) => received("nike", late)),
      ]),
    );
    expect(answer.text).toBe(
      "Vans has the highest share of orders on time: 100%.",
    );
    expect(answer.numbers.map(({ label }) => label)).toEqual(["Vans", "Nike"]);
  });

  test("with too few orders none is called the most reliable", () => {
    const answer = bestSupplierAnswer(summariesOf([received("nike", 0)]));
    expect(answer.text).toBe(
      "It is too early to call one the most reliable: no supplier has 3 received orders on record yet.",
    );
    expect(valueOf(answer, "Nike")).toBe("1 of 1 order on time");
  });

  test("with too few orders it names nobody, and shows what there is", () => {
    const answer = answerFor([
      received("nike", 2),
      received("nike", 0),
      order(),
    ]);
    expect(answer.text).toBe(
      "It is too early to call one unreliable: no supplier has 3 received orders on record yet. Nike has an order that is late now.",
    );
    expect(valueOf(answer, "Nike")).toBe("1 of 2 orders on time, 1 late now");
  });

  test("with enough orders it names the lowest", () => {
    const answer = answerFor([
      ...[0, 0, 0].map((late) => received("vans", late)),
      ...[0, 3, 4].map((late) => received("nike", late)),
    ]);
    expect(answer.text).toBe(
      "Nike has the lowest share of orders on time: 33%.",
    );
  });

  test("when all were on time it names nobody", () => {
    expect(
      answerFor([0, 0, 0].map((late) => received("vans", late))).text,
    ).toBe(
      "None stands out. Every supplier with enough orders to judge delivered them all on time. No order was late so far.",
    );
  });
});

// ---------------------------------------------------------------------------
// The team
// ---------------------------------------------------------------------------

describe("staffing", () => {
  const input = demoWeekInput("2026-12-21");
  const answerFor = (day: string, over: Partial<typeof input> = {}) =>
    staffingAnswer(
      { input: { ...input, ...over }, day, suggestion: null },
      store,
    );

  test("Saturday is one person short", () => {
    const answer = answerFor("2026-12-26");
    expect(answer.text).toMatch(
      /^\d people are on the schedule for Sat, Dec 26\. It is one person short from 12 to 4 PM\.$/,
    );
    expect(valueOf(answer, "Labor cost")).toMatch(/^\$\d+\.\d\d$/);
    expect(answer.link.href).toBe("/schedule?week=2026-12-21");
  });

  test("without the right to see pay there is no cost", () => {
    const answer = answerFor("2026-12-26", { rates: null });
    expect(JSON.stringify(answer.numbers)).not.toContain("Labor cost");
  });

  test("a day nobody is on", () => {
    expect(answerFor("2026-12-26", { shifts: [] }).text).toMatch(
      /^Nobody is on the schedule for Sat, Dec 26 yet\./,
    );
  });
});

test("who is on now", () => {
  expect(
    onNowAnswer({ who: "Priya and Diego", text: "are on until 4 PM." }).text,
  ).toBe("Priya and Diego are on until 4 PM.");
  expect(onNowAnswer({ who: null, text: "x" }).text).toBe(
    "Nobody is scheduled right now.",
  );
});
