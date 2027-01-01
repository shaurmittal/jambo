/** Answers about what is on the shelf. */
import { formatPercent } from "../../../money/format.ts";
import { formatDayMedium } from "../../../time/format.ts";
import {
  openOrders,
  stylesOnOrder,
  type PurchaseOrder,
} from "../../purchasing.ts";
import { countOf } from "../../recommendation-words.ts";
import {
  chooseStock,
  isCountedInPairs,
  stockFacts,
  stockHref,
  stockTotals,
  unitMarginPct,
  type StockStyle,
} from "../../stock.ts";
import { listOf } from "../../words.ts";
import {
  firstOf,
  moneyIn,
  sentences,
  type Answer,
  type AnswerContext,
  type OpenSuggestion,
} from "./answer.ts";

const SHELF = "From the stock on record now and sales up to yesterday.";
const COUNT_UNKNOWN =
  "This is what is on record. Jambo can't see a pair that was lost or put in the wrong box.";

const everything = { query: "", category: null } as const;

/** "pair" or "item", for one style or for many. */
const nounOf = (styles: readonly StockStyle[]) =>
  styles.every(({ category }) => isCountedInPairs(category)) ? "pair" : "item";

/** "1,240 pairs" */
function unitsWords(count: number, noun: string): string {
  const number = count.toLocaleString("en-US");
  return `${number} ${count === 1 ? noun : `${noun}s`}`;
}

/** One style: every size, how long it lasts, and what is on its way. */
export function styleStockAnswer(
  {
    style,
    size,
    orders,
    suggestion,
  }: {
    style: StockStyle;
    /** The size that was asked about, if any. */
    size: string | null;
    orders: readonly PurchaseOrder[];
    suggestion: OpenSuggestion | null;
  },
  { today, currency }: AnswerContext,
): Answer {
  const money = moneyIn(currency);
  const facts = stockFacts(style, today);
  const noun = nounOf([style]);
  const wanted = size && style.sizes.find((one) => one.size === size);
  const coming = openOrders(orders).flatMap((order) =>
    stylesOnOrder(order.lines)
      .filter((own) => own.style === style.name && own.toCome > 0)
      .map(({ toCome }) => ({ order, toCome })),
  );
  const margin = unitMarginPct(style.priceCents, style.unitCostCents);

  return {
    text: sentences(
      wanted &&
        (wanted.onHand === 0
          ? `${style.name} in size ${size} is out.`
          : `You have ${unitsWords(wanted.onHand, noun)} of ${style.name} in size ${size}.`),
      size && !wanted && `${style.name} doesn't come in size ${size} here.`,
      facts.isSoldOut
        ? `${style.name} is sold out in every size.`
        : `You have ${unitsWords(facts.onHand, noun)} of ${style.name}${size ? " in all" : ""}.`,
      !facts.isSoldOut &&
        facts.sizesOut.length > 0 &&
        `${facts.sizesOut.length === 1 ? "Size" : "Sizes"} ${listOf(facts.sizesOut)} ${facts.sizesOut.length === 1 ? "is" : "are"} out.`,
      `${facts.soldLast28Days === 0 ? "None" : facts.soldLast28Days.toLocaleString("en-US")} ${facts.soldLast28Days === 1 ? "was" : "were"} sold in the last 28 days.`,
      coming[0]
        ? `${unitsWords(coming[0].toCome, noun)} ${coming[0].toCome === 1 ? "is" : "are"} on order, ${promised(coming[0].order.expectedOn, today)}.`
        : "None are on order.",
    ),
    numbers: [
      ...style.sizes.map((one) => ({
        label: one.size === "One size" ? one.size : `Size ${one.size}`,
        value: one.onHand === 0 ? "Out" : unitsWords(one.onHand, noun),
      })),
      {
        label: "Sold in 28 days",
        value: unitsWords(facts.soldLast28Days, noun),
      },
      ...(facts.weeksOfStock === null || facts.isSoldOut
        ? []
        : [
            {
              label: "Lasts at that pace",
              value: `${facts.weeksOfStock} ${facts.weeksOfStock === 1 ? "week" : "weeks"}`,
            },
          ]),
      {
        label: "Price and cost",
        value: `${money(style.priceCents)} and ${money(style.unitCostCents)}${margin === null ? "" : `, a ${formatPercent(margin)} margin`}`,
      },
    ],
    unknown: COUNT_UNKNOWN,
    source: SHELF,
    link: {
      href: stockHref({ styleId: style.id }),
      label: `Open ${style.name}`,
    },
    suggestion,
  };
}

/** The day a supplier promised, or how long ago that was. */
const promised = (expectedOn: string, today: string) =>
  expectedOn < today
    ? `promised for ${formatDayMedium(expectedOn)} and not here yet`
    : `expected ${formatDayMedium(expectedOn)}`;

export function stockTotalAnswer(
  styles: readonly StockStyle[],
  { today, currency }: AnswerContext,
): Answer {
  const money = moneyIn(currency);
  const totals = stockTotals(styles, today);
  const other =
    totals.otherItems > 0 && `${unitsWords(totals.otherItems, "other item")}`;
  return {
    text:
      totals.styles === 0
        ? "No stock is on record yet."
        : `You have ${unitsWords(totals.pairs, "pair")}${other ? ` and ${other}` : ""} in ${countOf(totals.styles, "style")}. That is ${money(totals.costCents)} at cost.`,
    numbers:
      totals.styles === 0
        ? []
        : [
            {
              label: "Pairs in stock",
              value: totals.pairs.toLocaleString("en-US"),
            },
            ...(totals.otherItems > 0
              ? [
                  {
                    label: "Other items",
                    value: totals.otherItems.toLocaleString("en-US"),
                  },
                ]
              : []),
            { label: "Money tied up, at cost", value: money(totals.costCents) },
            {
              label: "Of it in slow stock",
              value: money(totals.slowCostCents),
            },
          ],
    unknown: COUNT_UNKNOWN,
    source: SHELF,
    link: { href: "/stock", label: "Open Stock and sizes" },
    suggestion: null,
  };
}

/** Styles with a size out, the ones with the most sizes out on top. */
export function sizesOutAnswer(
  {
    styles,
    suggestion,
  }: {
    styles: readonly StockStyle[];
    suggestion: OpenSuggestion | null;
  },
  { today }: AnswerContext,
): Answer {
  const out = chooseStock(
    styles,
    { ...everything, show: "sizes_out" },
    today,
  ).toSorted((a, b) => b.sizesOut.length - a.sizesOut.length);
  const [most, second] = out;
  const isClear = most && most.sizesOut.length > (second?.sizesOut.length ?? 0);
  const totals = stockTotals(styles, today);
  const soldOut = totals.stylesSoldOut;
  return {
    text:
      out.length === 0
        ? "No size is out. Every style has every size on the shelf."
        : sentences(
            `${countOf(totals.stylesWithSizeOut, "style")} ${totals.stylesWithSizeOut === 1 ? "has" : "have"} at least one size out${soldOut > 0 ? `, and ${soldOut} of them ${soldOut === 1 ? "is" : "are"} sold out completely` : ""}.`,
            isClear &&
              (most.isSoldOut
                ? `${most.name} has the most out: every size.`
                : `${most.name} has the most out: ${most.sizesOut.length} of its ${most.sizes.length} sizes.`),
          ),
    numbers: firstOf(
      out,
      ({ name, sizesOut, isSoldOut }) => ({
        label: name,
        value: isSoldOut ? "Every size" : sizesOut.join(", "),
      }),
      "style",
    ),
    unknown:
      "Jambo sees what is out now. It doesn't know since when, or whether you mean to bring a size back.",
    source: SHELF,
    link: {
      href: stockHref({ show: "sizes_out" }),
      label: "See every style with a size out",
    },
    suggestion,
  };
}

/** Stock that has not sold for four weeks, the most money first. */
export function slowStockAnswer(
  {
    styles,
    suggestion,
  }: {
    styles: readonly StockStyle[];
    suggestion: OpenSuggestion | null;
  },
  { today, currency }: AnswerContext,
): Answer {
  const money = moneyIn(currency);
  const slow = chooseStock(styles, { ...everything, show: "slow" }, today);
  const totals = stockTotals(styles, today);
  return {
    text:
      slow.length === 0
        ? "Nothing is slow. Every style in stock sold in the last 28 days or is too new to judge."
        : `${countOf(slow.length, "style")} ${slow.length === 1 ? "has" : "have"} not sold for more than 28 days. ${slow.length === 1 ? "It holds" : "Together they hold"} ${money(totals.slowCostCents)} at cost.`,
    numbers: firstOf(
      slow,
      ({ name, category, onHand, costCents }) => ({
        label: name,
        value: `${unitsWords(onHand, isCountedInPairs(category) ? "pair" : "item")}, ${money(costCents)}`,
      }),
      "style",
    ),
    unknown:
      "The 28 days are a limit we chose. Jambo doesn't know if a style is only waiting for its season.",
    source: SHELF,
    link: { href: stockHref({ show: "slow" }), label: "See the slow stock" },
    suggestion,
  };
}
