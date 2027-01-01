import { BarList } from "@/components/charts/bar-list";
import { Card } from "@/components/ui/card";
import type { Part } from "@/features/today/part";
import type { StyleProfit, StyleProfits } from "@/lib/domain/profit";
import { formatMoney } from "@/lib/money/format";
import { stylesIntro } from "./profit-words";

/** Gross profit by style: the best five and the weakest five. */
export function StyleProfitsSection({
  styles,
  currency,
}: {
  styles: Part<StyleProfits | null>;
  currency: string;
}) {
  const data = styles.ok ? styles.data : null;
  return (
    <Card role="region" aria-labelledby="by-style">
      <div className="px-(--card-spacing)">
        <h2 id="by-style" className="text-title">
          What made the most and the least
        </h2>
        <p className="mt-1 text-small text-ink-muted">
          {data
            ? stylesIntro(data)
            : styles.ok
              ? "No full week of sales by style is recorded yet."
              : "This couldn't be loaded. Wait a moment, then reload the page."}
        </p>
      </div>
      {data && (
        <div className="grid gap-6 px-(--card-spacing) lg:grid-cols-2 lg:gap-10">
          {data.most.length > 0 && (
            <div className="flex flex-col gap-3">
              <h3 className="section-label">The most</h3>
              <BarList
                aria-label="Styles that made the most"
                items={itemsOf(data.most, currency)}
              />
            </div>
          )}
          {data.least.length > 0 && (
            <div className="flex flex-col gap-3">
              <h3 className="section-label">The least</h3>
              <ul
                aria-label="Styles that made the least, lowest first"
                className="flex flex-col divide-y"
              >
                {itemsOf(data.least, currency).map((item) => (
                  <li
                    key={item.id}
                    className="flex items-baseline justify-between gap-4 py-2.5 first:pt-0"
                  >
                    <span className="min-w-0 wrap-break-word">
                      {item.label}
                      <span className="block text-small text-ink-muted">
                        {item.detail}
                      </span>
                    </span>
                    <span className="shrink-0 font-medium tabular-nums">
                      {item.valueText}
                    </span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </Card>
  );
}

const itemsOf = (rows: readonly StyleProfit[], currency: string) =>
  rows.map(({ id, name, units, salesCents, grossProfitCents }) => ({
    id,
    label: name,
    value: grossProfitCents,
    valueText: formatMoney(grossProfitCents, currency),
    detail:
      units === 0
        ? "Nothing sold"
        : `${units} sold for ${formatMoney(salesCents, currency)}`,
  }));
