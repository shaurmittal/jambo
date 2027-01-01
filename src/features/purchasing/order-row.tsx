import { ChevronDownIcon } from "lucide-react";
import { Chip } from "@/components/ui/chip";
import {
  costToComeCents,
  isOpenOrder,
  orderCostCents,
  orderTiming,
  stylesOnOrder,
  unitNoun,
  unitsOf,
  type PurchaseOrder,
  type StyleOnOrder,
} from "@/lib/domain/purchasing";
import { countOf } from "@/lib/domain/recommendation-words";
import { formatMoney } from "@/lib/money/format";
import { formatMonthDay } from "@/lib/time/format";
import { timingWords } from "./order-words";

type OrderRowProps = {
  order: PurchaseOrder;
  today: string;
  currency: string;
};

/**
 * One order. It opens to show the styles and sizes in it, with the browser's
 * own `<details>`, which needs no code and works with the keyboard.
 */
export function OrderRow({ order, today, currency }: OrderRowProps) {
  const isOpen = isOpenOrder(order);
  const units = unitsOf(order.lines);
  const styles = stylesOnOrder(order.lines);
  const timing = timingWords(orderTiming(order, today));
  return (
    <li className="border-t first:border-t-0">
      <details className="group">
        <summary className="relative grid cursor-default list-none gap-x-6 gap-y-3 rounded-card px-5 py-4 pr-12 transition-colors duration-150 ease-out hover:bg-surface-inset sm:grid-cols-2 sm:px-6 sm:pr-14 lg:grid-cols-[minmax(0,1.6fr)_minmax(0,1.2fr)_minmax(0,1.1fr)_9rem] lg:items-center [&::-webkit-details-marker]:hidden">
          <span className="flex min-w-0 flex-col">
            <span className="font-semibold">
              {order.supplier}{" "}
              <span className="font-normal text-ink-muted">{order.number}</span>
            </span>
            <span className="truncate text-small text-ink-muted">
              {styles.map(({ style }) => style).join(", ")}
            </span>
          </span>
          <span className="flex flex-wrap items-center gap-x-2 gap-y-1 text-small">
            {isOpen ? "Expected " : "Arrived "}
            {formatMonthDay(order.receivedOn ?? order.expectedOn)}
            <Chip variant={timing.tone}>{timing.text}</Chip>
          </span>
          <Arrived
            {...units}
            noun={unitNoun(order.lines)}
            isShort={!isOpen && units.toCome > 0}
          />
          <span className="text-small tabular-nums lg:text-right">
            <span className="font-semibold">
              {formatMoney(
                isOpen ? costToComeCents(order) : orderCostCents(order),
                currency,
              )}
            </span>{" "}
            <span className="text-ink-muted">
              {isOpen ? "to come" : "ordered"}
            </span>
          </span>
          <ChevronDownIcon
            aria-hidden
            className="absolute top-4.5 right-5 size-5 text-ink-muted transition-transform duration-150 ease-out group-open:rotate-180 lg:top-1/2 lg:-translate-y-1/2"
          />
        </summary>
        <div className="flex flex-col gap-4 px-5 pt-1 pb-5 sm:px-6">
          <p className="text-small text-ink-muted">
            Ordered {formatMonthDay(order.orderedOn)}, promised for{" "}
            {formatMonthDay(order.expectedOn)}. The whole order costs{" "}
            {formatMoney(orderCostCents(order), currency)}.
          </p>
          <ul className="flex flex-col gap-4">
            {styles.map((style) => (
              <StyleLines key={style.style} style={style} />
            ))}
          </ul>
        </div>
      </details>
    </li>
  );
}

/** "36 of 84 pairs arrived" over a thin bar that shows the same. */
function Arrived({
  ordered,
  arrived,
  toCome,
  noun,
  isShort,
}: {
  ordered: number;
  arrived: number;
  toCome: number;
  noun: "pair" | "item";
  /** The order is done and something never came. */
  isShort: boolean;
}) {
  return (
    <span className="flex min-w-0 flex-col gap-1.5 text-small tabular-nums">
      <span>
        {arrived} of {countOf(ordered, noun)} arrived
        {isShort && (
          <strong className="font-semibold text-danger">
            , {toCome} short
          </strong>
        )}
      </span>
      <span
        aria-hidden
        className="block h-1.5 max-w-44 overflow-hidden rounded-full bg-border"
      >
        <span
          className="block h-full rounded-full bg-brand"
          style={{ width: `${(arrived * 100) / ordered}%` }}
        />
      </span>
    </span>
  );
}

function StyleLines({
  style: { style, noun, ordered, arrived, sizes },
}: {
  style: StyleOnOrder;
}) {
  return (
    <li className="flex flex-col gap-2">
      <p className="text-small">
        <span className="font-medium">{style}</span>
        <span className="text-ink-muted tabular-nums">
          {" · "}
          {arrived} of {countOf(ordered, noun)} arrived
        </span>
      </p>
      <ul
        aria-label={`Sizes of ${style}`}
        className="flex flex-wrap gap-1.5 text-small tabular-nums"
      >
        {sizes.map((one) => (
          <li
            key={one.size}
            className="rounded-sm border bg-surface-inset px-2 py-0.5"
          >
            <span className="text-ink-muted">{one.size}</span>{" "}
            <span className="font-medium">
              <span aria-hidden>× </span>
              {/* Only an order that is partly here needs both numbers. */}
              {one.arrived > 0 && one.toCome > 0
                ? `${one.arrived} of ${one.ordered}`
                : one.ordered}
            </span>
          </li>
        ))}
      </ul>
    </li>
  );
}
