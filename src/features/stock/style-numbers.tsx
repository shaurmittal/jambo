import { MiniBars } from "@/components/charts/mini-bars";
import { countOf } from "@/lib/domain/recommendation-words";
import {
  RECENT_DAYS,
  salesSummary,
  unitMarginPct,
  type StockFacts,
  type WeekOfSales,
} from "@/lib/domain/stock";
import { formatMoney, formatPercent } from "@/lib/money/format";
import { formatMonthDay } from "@/lib/time/format";
import { cn } from "@/lib/utils";
import type { StockItem } from "./queries";
import { StyleSection } from "./style-section";

/** Each size: what is left, and what sold lately. */
export function StyleSizes({ item }: { item: StockItem }) {
  const cell = "px-3 py-1.5 text-right tabular-nums";
  return (
    <StyleSection title="Sizes">
      <table className="w-full border-separate border-spacing-0 overflow-hidden rounded-panel border text-small">
        <caption className="sr-only">
          Stock and recent sales of {item.name} by size
        </caption>
        <thead className="bg-surface-inset text-ink-muted">
          <tr>
            <th scope="col" className="px-3 py-2 text-left font-medium">
              Size
            </th>
            <th scope="col" className="px-3 py-2 text-right font-medium">
              In stock
            </th>
            <th scope="col" className="px-3 py-2 text-right font-medium">
              Sold in {RECENT_DAYS} days
            </th>
          </tr>
        </thead>
        <tbody className="[&_td]:border-t [&_th]:border-t">
          {item.sizes.map(({ size, onHand, soldLast28Days }) => (
            <tr key={size}>
              <th scope="row" className="px-3 py-1.5 text-left font-medium">
                {size}
              </th>
              <td
                className={cn(
                  cell,
                  onHand === 0 && "font-semibold text-danger",
                )}
              >
                {onHand === 0 ? "0, out" : onHand}
              </td>
              <td className={cell}>{soldLast28Days}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </StyleSection>
  );
}

/** The last 12 full weeks as bars, and the same in words. */
export function StyleSales({ weeks }: { weeks: readonly WeekOfSales[] }) {
  const title = `Sales, last ${weeks.length} weeks`;
  if (weeks.length === 0) {
    return (
      <StyleSection title="Sales">
        <p className="text-ink-muted">No weekly sales are known yet.</p>
      </StyleSection>
    );
  }
  const { total, lastWeek, bestWeek } = salesSummary(weeks);
  return (
    <StyleSection title={title}>
      <p className="tabular-nums">
        <strong className="font-semibold">{total} sold</strong>
        <span className="text-ink-muted">
          {" · "}
          {lastWeek} in the last week, {bestWeek} in the best one
        </span>
      </p>
      <MiniBars
        aria-label={`Sold per week over ${countOf(weeks.length, "week")}: ${weeks.map(({ units }) => units).join(", ")}.`}
        values={weeks.map(({ units }) => units)}
        highlightIndex={weeks.length - 1}
        height={72}
      />
      <div
        aria-hidden
        className="flex justify-between text-caption text-ink-subtle"
      >
        <span>Week of {formatMonthDay(weeks[0].weekStart)}</span>
        <span>Last week</span>
      </div>
    </StyleSection>
  );
}

/** What one costs, what it sells for, and what is tied up in the stock. */
export function StylePrice({
  item: { priceCents, unitCostCents },
  facts: { costCents },
  currency,
}: {
  item: StockItem;
  facts: StockFacts;
  currency: string;
}) {
  const margin = unitMarginPct(priceCents, unitCostCents);
  const rows = [
    ["Price", formatMoney(priceCents, currency)],
    ["Cost", formatMoney(unitCostCents, currency)],
    ["Margin", margin === null ? "Not known" : formatPercent(margin)],
    ["Tied up", formatMoney(costCents, currency)],
  ];
  return (
    <StyleSection title="Money">
      <dl className="grid grid-cols-2 gap-x-4 gap-y-3 rounded-panel border bg-surface-inset p-4 sm:grid-cols-4">
        {rows.map(([name, value]) => (
          <div key={name} className="flex flex-col gap-0.5">
            <dt className="text-small text-ink-muted">{name}</dt>
            <dd className="font-semibold tabular-nums">{value}</dd>
          </div>
        ))}
      </dl>
    </StyleSection>
  );
}
