/** Answers about what customers asked for, and about what to order. */
import { formatMonthDay } from "../../../time/format.ts";
import {
  buildDemandView,
  demandByStyle,
  type DemandPeriod,
  type DemandRequest,
  type StyleDemand,
} from "../../missed-demand.ts";
import { countOf } from "../../recommendation-words.ts";
import { stockFacts, type StockStyle } from "../../stock.ts";
import { listOf } from "../../words.ts";
import {
  daysWords,
  firstOf,
  moneyIn,
  sentences,
  type Answer,
  type AnswerContext,
  type OpenSuggestion,
} from "./answer.ts";

const LOGGED = "From the requests your team wrote down.";
const ONLY_LOGGED =
  "Jambo only knows the requests somebody wrote down. Some of these people would not have bought anyway.";

const demandPage = (period: DemandPeriod) => ({
  href:
    period === "week" ? "/missed-demand" : `/missed-demand?period=${period}`,
  label: "Open Missed demand",
});

/** "9 ×3, 9.5 ×2, 10" */
const sizesWords = ({ sizes }: Pick<StyleDemand, "sizes">) =>
  sizes.length === 0
    ? "no size given"
    : sizes
        .map(({ name, count }) => (count > 1 ? `${name} ×${count}` : name))
        .join(", ");

const inPeriod = (period: DemandPeriod, range: { from: string; to: string }) =>
  `in the last ${period === "week" ? 7 : 30} full days (${daysWords(range)})`;

export function missedDemandAnswer(
  requests: readonly DemandRequest[],
  period: DemandPeriod,
  { today, currency }: AnswerContext,
): Answer {
  const money = moneyIn(currency);
  const { range, totals, styles } = buildDemandView(requests, period, today);
  const base = {
    source: `${LOGGED} Today's are not counted yet.`,
    link: demandPage(period),
    suggestion: null,
  };
  if (totals.requests === 0) {
    return {
      ...base,
      text: `Nobody wrote down a request ${inPeriod(period, range)}.`,
      numbers: [],
      unknown:
        "That doesn't mean nobody asked. Jambo only knows what is written down.",
    };
  }
  const { valueCents, left, boughtOther, willWait } = totals;
  return {
    ...base,
    text: sentences(
      `Customers asked for something you could not sell them ${countOf(totals.requests, "time")} ${inPeriod(period, range)}${valueCents === null ? "" : `, worth ${money(valueCents)} at full price`}.`,
      totals.withoutValue > 0 &&
        valueCents !== null &&
        `The price of ${totals.withoutValue} of them isn't known.`,
      `${left} left without buying.`,
      `${styles[0].name} was asked for most.`,
    ),
    numbers: [
      ...(valueCents === null
        ? []
        : [{ label: "Value asked for", value: money(valueCents) }]),
      { label: "Left without buying", value: `${left}` },
      { label: "Bought something else", value: `${boughtOther}` },
      ...(willWait > 0
        ? [{ label: "Will wait for it", value: `${willWait}` }]
        : []),
      ...styles.slice(0, 3).map(({ name, totals: own }) => ({
        label: name,
        value: countOf(own.requests, "request"),
      })),
    ],
    unknown: ONLY_LOGGED,
  };
}

/** Which sizes people ask for: of one style, or of the styles wanted most. */
export function sizesAskedAnswer(
  {
    requests,
    style,
    period,
  }: {
    requests: readonly DemandRequest[];
    style: { id: string; name: string } | null;
    period: DemandPeriod;
  },
  { today }: AnswerContext,
): Answer {
  const { range, styles } = buildDemandView(requests, period, today);
  const base = {
    source: `${LOGGED} Today's are not counted yet.`,
    link: demandPage(period),
    unknown: ONLY_LOGGED,
    suggestion: null,
  };
  if (style) {
    const own = styles.find(({ styleId }) => styleId === style.id);
    return own
      ? {
          ...base,
          text: sentences(
            `${style.name} was asked for ${countOf(own.totals.requests, "time")} ${inPeriod(period, range)}.`,
            own.sizes[0] && `Size ${own.sizes[0].name} was wanted most.`,
          ),
          numbers: own.sizes.map(({ name, count }) => ({
            label: `Size ${name}`,
            value: countOf(count, "request"),
          })),
        }
      : {
          ...base,
          text: `Nobody wrote down a request for ${style.name} ${inPeriod(period, range)}.`,
          numbers: [],
        };
  }
  return {
    ...base,
    text:
      styles.length === 0
        ? `Nobody wrote down a request ${inPeriod(period, range)}.`
        : `${styles[0].name} was asked for most ${inPeriod(period, range)}. These are the styles people wanted, with the sizes.`,
    numbers: firstOf(
      styles,
      (own) => ({ label: own.name, value: sizesWords(own) }),
      "style",
    ),
  };
}

/**
 * "What should I order?" Jambo has no forecast by style and size, so it never
 * answers with an amount. It says so first, then shows what people asked for
 * that is out now, and points to a suggestion if one is waiting.
 */
export function whatToOrderAnswer(
  {
    season,
    style,
    requests,
    styles,
    suggestion,
  }: {
    /** "back-to-school", if one was named. */
    season: string | null;
    style: { id: string; name: string } | null;
    requests: readonly DemandRequest[];
    styles: readonly StockStyle[];
    suggestion: OpenSuggestion | null;
  },
  { today }: AnswerContext,
): Answer {
  const { range } = buildDemandView(requests, "month", today);
  // Today's count too. This is not a total to compare with another period, and
  // a size asked for an hour ago is as good a reason as one from last week.
  const recent = requests.filter(({ day }) => day >= range.from);
  /** Asked for in a size that is out at this moment. */
  const stillOut = demandByStyle(
    recent.filter((request) => {
      if (style && request.styleId !== style.id) return false;
      const own = styles.find(({ id }) => id === request.styleId);
      if (!own || request.size === null) return false;
      return stockFacts(own, today).sizesOut.includes(request.size);
    }),
  );
  const what = style ? style.name : "a style or a size";
  return {
    text: sentences(
      season
        ? `Jambo can't tell you that yet, because it has no forecast for ${season}.`
        : `Jambo has no forecast yet of how much ${what} will sell, so it can't give you a number to order.`,
      stillOut.length > 0
        ? `What it does know is what people asked for since ${formatMonthDay(range.from)} in sizes that are out now: ${listOf(stillOut.slice(0, 3).map(({ name }) => name))}.`
        : `Nobody asked for ${style ? "it" : "anything"} in a size that is out now.`,
    ),
    numbers: firstOf(
      stillOut,
      (own) => ({ label: own.name, value: sizesWords(own) }),
      "style",
    ),
    unknown:
      "What people asked for lately is not what the next season will ask for.",
    source:
      "From the requests your team wrote down and the stock on record now.",
    link: { href: "/purchasing", label: "Open Purchasing" },
    suggestion,
  };
}
