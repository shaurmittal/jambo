/** Answers about orders on their way and about suppliers. */
import { formatDayMedium } from "../../../time/format.ts";
import {
  lateOrders,
  moneyOnOrderCents,
  openOrders,
  orderTiming,
  unitNoun,
  unitsOf,
  type PurchaseOrder,
} from "../../purchasing.ts";
import { countOf } from "../../recommendation-words.ts";
import {
  MIN_ORDERS_TO_JUDGE,
  type OnTimeRecord,
  type SupplierSummary,
} from "../../suppliers.ts";
import { listOf } from "../../words.ts";
import {
  firstOf,
  moneyIn,
  sentences,
  type Answer,
  type AnswerContext,
} from "./answer.ts";

export function onTheWayAnswer(
  orders: readonly PurchaseOrder[],
  { today, currency }: AnswerContext,
): Answer {
  const money = moneyIn(currency);
  const open = openOrders(orders);
  const late = lateOrders(orders, today);
  const next = open.find(({ expectedOn }) => expectedOn >= today);
  const whenOf = (order: PurchaseOrder) => {
    const timing = orderTiming(order, today);
    return timing.kind === "late"
      ? `${countOf(timing.daysLate, "day")} late`
      : `due ${formatDayMedium(order.expectedOn)}`;
  };
  return {
    text:
      open.length === 0
        ? "No order is on its way."
        : sentences(
            `${countOf(open.length, "order")} ${open.length === 1 ? "is" : "are"} on ${open.length === 1 ? "its" : "their"} way, with ${money(moneyOnOrderCents(orders))} of goods still to come, at cost.`,
            late.length === 0
              ? "None is late."
              : `${listOf(late.map((order) => `${order.number} from ${order.supplier} is ${whenOf(order)}`))}.`,
            next &&
              `The next one due is ${next.number} from ${next.supplier}, ${formatDayMedium(next.expectedOn)}.`,
          ),
    numbers: firstOf(
      open,
      (order) => ({
        label: `${order.number}, ${order.supplier}`,
        value: `${countOf(unitsOf(order.lines).toCome, unitNoun(order.lines))} to come, ${whenOf(order)}`,
      }),
      "order",
    ),
    unknown:
      "Jambo knows the day a supplier promised. It can't see where the goods are.",
    source: "From the orders on record.",
    link: { href: "/purchasing", label: "Open Purchasing" },
    suggestion: null,
  };
}

/** "3 of 4 orders on time" */
const onTimeWords = ({ received, onTime }: OnTimeRecord) =>
  received === 0
    ? "nothing received yet"
    : `${onTime} of ${countOf(received, "order")} on time`;

const nameOf = ({ supplier }: SupplierSummary) => supplier.name;

/** Suppliers with enough orders to judge, the lowest share on time first. */
const judge = (summaries: readonly SupplierSummary[]) =>
  summaries
    .flatMap((summary) =>
      summary.onTime.pct === null
        ? []
        : [{ ...summary, pct: summary.onTime.pct }],
    )
    .toSorted((a, b) => a.pct - b.pct);

const supplierBase = {
  unknown:
    "This is only about being on time. It says nothing about quality, mistakes in a delivery or how they treat you.",
  source:
    "From the orders that arrived in the last 12 months and the open ones.",
  link: { href: "/suppliers", label: "Open Suppliers" },
  suggestion: null,
};

const supplierNumbers = (shown: readonly SupplierSummary[]) =>
  firstOf(
    shown,
    ({ supplier, onTime, lateCount }) => ({
      label: supplier.name,
      value: `${onTimeWords(onTime)}${lateCount > 0 ? `, ${lateCount} late now` : ""}`,
    }),
    "supplier",
  );

/** The highest share of orders on time, by the same rules as the lowest. */
export function bestSupplierAnswer(
  summaries: readonly SupplierSummary[],
): Answer {
  const judged = judge(summaries).toReversed();
  const highest = judged.filter(({ pct }) => pct === judged[0].pct);
  const shown = summaries
    .filter(({ onTime }) => onTime.received > 0)
    .toSorted(
      (a, b) =>
        (b.onTime.pct ?? -1) - (a.onTime.pct ?? -1) ||
        b.onTime.received - a.onTime.received,
    );
  return {
    ...supplierBase,
    text:
      judged.length === 0
        ? `It is too early to call one the most reliable: no supplier has ${MIN_ORDERS_TO_JUDGE} received orders on record yet.`
        : `${listOf(highest.map(nameOf))} ${highest.length === 1 ? "has" : "have"} the highest share of orders on time: ${judged[0].pct}%.`,
    numbers: supplierNumbers(shown),
  };
}

/**
 * The lowest share of orders on time, among suppliers with enough orders to
 * judge. When none has enough it names nobody, and shows what there is.
 */
export function supplierAnswer(summaries: readonly SupplierSummary[]): Answer {
  const judged = judge(summaries);
  const lowest = judged.filter(({ pct }) => pct === judged[0].pct);
  const lateNow = summaries.filter(({ lateCount }) => lateCount > 0);
  // The ones with something to say: late now, then late before.
  const shown = summaries
    .filter(
      ({ lateCount, onTime }) =>
        lateCount > 0 || onTime.onTime < onTime.received,
    )
    .toSorted(
      (a, b) =>
        b.lateCount - a.lateCount ||
        b.onTime.received -
          b.onTime.onTime -
          (a.onTime.received - a.onTime.onTime),
    );

  return {
    ...supplierBase,
    text: sentences(
      judged.length === 0
        ? `It is too early to call one unreliable: no supplier has ${MIN_ORDERS_TO_JUDGE} received orders on record yet.`
        : judged[0].pct === 100
          ? "None stands out. Every supplier with enough orders to judge delivered them all on time."
          : `${listOf(lowest.map(nameOf))} ${lowest.length === 1 ? "has" : "have"} the lowest share of orders on time: ${judged[0].pct}%.`,
      lateNow.length > 0 &&
        `${listOf(lateNow.map(nameOf))} ${lateNow.length === 1 ? "has" : "have"} an order that is late now.`,
      shown.length === 0 && "No order was late so far.",
    ),
    numbers: supplierNumbers(shown),
  };
}
