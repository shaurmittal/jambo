/** Answers about sales, margin, profit and cash. */
import { formatPercent } from "../../../money/format.ts";
import { formatDayMedium, formatWeekday } from "../../../time/format.ts";
import { PERIOD_DAYS, type Kpis } from "../../kpis.ts";
import type {
  CashAhead,
  Statement,
  StyleProfits,
  stylesUnderTarget,
} from "../../profit.ts";
import { incompleteWords, outlookWords } from "../../profit-records.ts";
import { countOf } from "../../recommendation-words.ts";
import { listOf } from "../../words.ts";
import {
  daysWords,
  firstOf,
  moneyIn,
  sentences,
  SHOWN,
  type Answer,
  type AnswerContext,
} from "./answer.ts";

const PROFIT = { href: "/profit-and-loss", label: "Open Profit and loss" };

const todayPage = (period: Kpis["period"]) => ({
  href: period === "today" ? "/today" : `/today?period=${period}`,
  label: "Open Today",
});

/** "", unless days are missing: a total over half a month is not a month's. */
const missingDays = (recorded: number, of: number) =>
  recorded < of && `Sales are recorded for ${recorded} of these ${of} days.`;

const DAILY_SALES = "From your daily sales, up to yesterday.";

/** Sales of yesterday, the last 7 or the last 30 days, as the card on Today. */
export function salesAnswer(
  { period, range, comparedWith, daysRecorded, sales, salesSeries }: Kpis,
  { currency }: AnswerContext,
  /** "Today" was asked about, which is not over. */
  isAboutToday = false,
): Answer {
  const money = moneyIn(currency);
  const isDay = period === "today";
  const days = isDay ? formatDayMedium(range.to) : daysWords(range);
  const base = {
    source: DAILY_SALES,
    link: todayPage(period),
    suggestion: null,
  };
  const lead = isAboutToday && "Today isn't over yet, so this is yesterday.";
  if (!sales) {
    return {
      ...base,
      text: sentences(lead, `No sales are recorded for ${days}.`),
      numbers: [],
      unknown: null,
    };
  }

  const before = isDay
    ? `the ${formatWeekday(comparedWith.from)} before`
    : `the ${period === "week" ? 7 : 30} days before`;
  const { changePct } = sales;
  const compared =
    changePct === null
      ? `There is nothing fair to compare it with yet.`
      : changePct === 0
        ? `That is about the same as ${before}.`
        : `That is ${Math.abs(changePct)}% ${changePct > 0 ? "more" : "less"} than ${before}.`;
  const dayBefore = salesSeries?.find(({ day }) => day === comparedWith.from);
  return {
    ...base,
    text: sentences(
      lead,
      `You sold ${money(sales.salesCents)} ${isDay ? "on" : "over"} ${days}.`,
      missingDays(daysRecorded, PERIOD_DAYS[period]),
      compared,
    ),
    numbers: [
      { label: days, value: money(sales.salesCents) },
      ...(isDay && typeof dayBefore?.cents === "number"
        ? [
            {
              label: formatDayMedium(comparedWith.from),
              value: money(dayBefore.cents),
            },
          ]
        : []),
      ...(changePct === null
        ? []
        : [
            {
              label: "Change",
              value: `${changePct > 0 ? "+" : ""}${formatPercent(changePct, 0)}`,
            },
          ]),
    ],
    unknown: isDay
      ? "This is the total of a day. It doesn't say why it was a good or a bad one."
      : "This is a total. It doesn't say why it went up or down.",
  };
}

/** Yesterday's and the month's margin against the target, and what pulls it. */
export function marginAnswer(
  {
    yesterday,
    month,
    under,
  }: {
    yesterday: Kpis;
    month: Kpis;
    under: ReturnType<typeof stylesUnderTarget>;
  },
  { currency }: AnswerContext,
): Answer {
  const money = moneyIn(currency);
  const base = {
    source:
      "From your daily sales and what the goods cost, and for the styles from their weekly sales and today's cost prices.",
    link: PROFIT,
    suggestion: null,
  };
  const overMonth = month.grossMargin;
  if (!overMonth) {
    return {
      ...base,
      text: "No sales are recorded for the last 30 days, so there is no margin to show.",
      numbers: [],
      unknown: null,
    };
  }

  const target = formatPercent(overMonth.targetPct);
  const whole = (pct: number) => formatPercent(pct, 0);
  const last = yesterday.grossMargin;
  const standing = overMonth.meetsTarget
    ? `That meets your target of ${target}.`
    : `That is under your target of ${target}.`;
  const pulls = overMonth.meetsTarget ? [] : (under?.styles.slice(0, 3) ?? []);
  return {
    ...base,
    text: sentences(
      `Your gross margin was ${whole(overMonth.marginWholePct)} over the last 30 days.`,
      missingDays(month.daysRecorded, PERIOD_DAYS.month),
      standing,
      last && `Yesterday alone it was ${whole(last.marginWholePct)}.`,
      pulls.length > 0 &&
        under &&
        `Selling below that margin and pulling it down most: ${listOf(pulls.map(({ name }) => name))}.`,
    ),
    numbers: [
      { label: "Last 30 days", value: whole(overMonth.marginWholePct) },
      ...(last
        ? [{ label: "Yesterday", value: whole(last.marginWholePct) }]
        : []),
      { label: "Target", value: target },
      ...pulls.map(({ name, marginPct, shortCents }) => ({
        label: name,
        value: `${whole(marginPct)}, ${money(shortCents)} short of target`,
      })),
    ],
    unknown:
      pulls.length > 0 && under
        ? `The styles are over ${daysWords(under.range)}. Jambo can't see why a price or a cost is what it is.`
        : "Jambo can't see why a price or a cost is what it is.",
  };
}

export function profitAnswer(
  statement: Statement | null,
  { currency }: AnswerContext,
): Answer {
  const money = moneyIn(currency);
  const base = {
    source:
      "From your daily sales, what the goods cost, and the expenses on record.",
    link: PROFIT,
    suggestion: null,
  };
  if (!statement) {
    return {
      ...base,
      text: "No sales are recorded for the last 30 days, so there is no profit to show.",
      numbers: [],
      unknown: null,
    };
  }
  const { range, sales, costOfGoods, grossProfit, running } = statement;
  const missing = missingDays(statement.daysWithSales, 30);
  const top = [
    { label: "Sales", value: money(sales.cents) },
    { label: "Cost of the goods sold", value: money(costOfGoods.cents) },
  ];
  if (!running) {
    return {
      ...base,
      text: sentences(
        `Gross profit was ${money(grossProfit.cents)} over the last 30 full days.`,
        missing,
        "No running costs such as rent and wages are recorded, so Jambo can't say what is left.",
      ),
      numbers: [
        ...top,
        { label: "Gross profit", value: money(grossProfit.cents) },
      ],
      unknown: null,
    };
  }
  const { total, beforeOwnerPay, ownerPay, left } = running;
  const isLoss = left.cents < 0;
  return {
    ...base,
    text: sentences(
      isLoss
        ? `The store lost ${money(-left.cents)} over ${daysWords(range)}, after all costs on record${ownerPay ? " and the owner's pay" : ""}.`
        : `The store had ${money(left.cents)} left over ${daysWords(range)}, after all costs on record${ownerPay ? " and the owner's pay" : ""}.`,
      missing,
      incompleteWords({ missing: statement.missing, unevenRent: null }),
      ownerPay &&
        `Before the owner's pay it was ${money(beforeOwnerPay.cents)}.`,
    ),
    numbers: [
      ...top,
      { label: "Running costs", value: money(total.cents) },
      ...(ownerPay
        ? [{ label: "Owner's pay", value: money(ownerPay.cents) }]
        : []),
      { label: "Left", value: money(left.cents) },
    ],
    unknown: sentences(
      "This is not an accountant's statement. It leaves out income tax and paying back loans.",
      !ownerPay && "No pay for the owner is recorded.",
    ),
  };
}

const STYLE_SALES = {
  source: "From weekly sales by style and today's cost prices.",
  link: PROFIT,
  suggestion: null,
};
const NO_WEEKS = {
  ...STYLE_SALES,
  text: "No full week of sales by style is recorded yet.",
  numbers: [],
  unknown: null,
};
const profitsOf = (
  styles: readonly { name: string; grossProfitCents: number }[],
  money: (cents: number) => string,
) =>
  styles.map(({ name, grossProfitCents }) => ({
    label: name,
    value: money(grossProfitCents),
  }));

/** The other end of the same list. */
export function worstStylesAnswer(
  styles: StyleProfits | null,
  { currency }: AnswerContext,
): Answer {
  const money = moneyIn(currency);
  const lowest = styles?.least[0];
  if (!styles || !lowest) return NO_WEEKS;
  const nothing = styles.least.filter(({ units }) => units === 0);
  return {
    ...STYLE_SALES,
    text:
      nothing.length > 0
        ? `${listOf(nothing.map(({ name }) => name))} sold nothing over ${daysWords(styles.range)}.`
        : `${lowest.name} made the least over ${daysWords(styles.range)}: ${money(lowest.grossProfitCents)} of gross profit from ${countOf(lowest.units, "sale")}.`,
    numbers: profitsOf(styles.least, money),
    unknown:
      "Jambo doesn't know why: a style can be out of season, new, or out of stock.",
  };
}

export function bestStylesAnswer(
  styles: StyleProfits | null,
  { currency }: AnswerContext,
): Answer {
  const money = moneyIn(currency);
  const top = styles?.most[0];
  if (!styles || !top) return NO_WEEKS;
  const nothing = styles.least.filter(({ units }) => units === 0);
  return {
    ...STYLE_SALES,
    text: sentences(
      `${top.name} made the most over ${daysWords(styles.range)}: ${money(top.grossProfitCents)} of gross profit from ${countOf(top.units, "sale")}.`,
      nothing.length > 0 &&
        `${listOf(nothing.map(({ name }) => name))} sold nothing.`,
    ),
    numbers: profitsOf(styles.most, money),
    unknown:
      "This is profit before rent, wages and other running costs. It is by style, so it doesn't say which sizes did best.",
  };
}

export function cashAnswer(
  { outlook, range, billDays, billsCents, overdue }: CashAhead,
  { currency }: AnswerContext,
): Answer {
  const money = moneyIn(currency);
  const bills = billDays.flatMap(({ bills }) => bills);
  const next = bills[0];
  return {
    text: sentences(
      outlook
        ? outlookWords(outlook, currency)
        : "There is no cash outlook for these days, so Jambo can't say how much will be left.",
      overdue.length > 0 &&
        `${countOf(overdue.length, "bill")} ${overdue.length === 1 ? "is" : "are"} past due: ${listOf(overdue.map(({ payee, amountCents }) => `${payee}, ${money(amountCents)}`))}.`,
      next
        ? `The next bill is ${next.payee}, ${money(next.amountCents)}, due ${formatDayMedium(next.dueOn)}.`
        : `No bill is recorded as due by ${formatDayMedium(range.to)}.`,
    ),
    numbers: [
      ...(outlook
        ? [
            {
              label: `Expected on ${formatDayMedium(outlook.endDay)}`,
              value: money(outlook.endCents),
            },
          ]
        : []),
      ...(outlook?.lowest
        ? [
            {
              label: `Lowest, on ${formatDayMedium(outlook.lowest.day)}`,
              value: money(outlook.lowest.balanceCents),
            },
          ]
        : []),
      ...firstOf(
        bills,
        ({ payee, dueOn, amountCents }) => ({
          label: `${payee}, ${formatDayMedium(dueOn)}`,
          value: money(amountCents),
        }),
        "bill",
      ),
      ...(bills.length > 1 && bills.length <= SHOWN
        ? [{ label: "These bills together", value: money(billsCents) }]
        : []),
    ],
    unknown:
      "The outlook is an estimate. Jambo only knows the bills that are recorded.",
    source: "From the cash outlook and the unpaid bills on record.",
    link: PROFIT,
    suggestion: null,
  };
}
