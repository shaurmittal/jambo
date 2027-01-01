import { StatCard, StatRow } from "@/features/pages/stat-card";
import { countOf } from "@/lib/domain/recommendation-words";
import {
  SLOW_AFTER_DAYS,
  stockTotals,
  type StockStyle,
} from "@/lib/domain/stock";
import { formatMoney } from "@/lib/money/format";
import { countOfMany } from "./stock-words";

type StockCardsProps = {
  styles: readonly StockStyle[];
  today: string;
  currency: string;
};

/** The whole store in four numbers. They do not follow the filters. */
export function StockCards({ styles, today, currency }: StockCardsProps) {
  const totals = stockTotals(styles, today);
  return (
    <StatRow aria-label="Stock in the whole store">
      <StatCard
        label="Pairs in stock"
        value={totals.pairs.toLocaleString("en-US")}
        note={
          totals.otherItems > 0
            ? `and ${countOfMany(totals.otherItems, "other item")}`
            : `in ${countOf(totals.styles, "style")}`
        }
      />
      <StatCard
        label="Money tied up"
        isMain
        value={formatMoney(totals.costCents, currency)}
        note="What all of it cost you"
      />
      <StatCard
        label="Styles with a size out"
        value={String(totals.stylesWithSizeOut)}
        note={`of ${countOf(totals.styles, "style")}${
          totals.stylesSoldOut > 0 ? `, ${totals.stylesSoldOut} sold out` : ""
        }`}
      />
      <StatCard
        label="Money in slow stock"
        value={formatMoney(totals.slowCostCents, currency)}
        note={
          totals.slowStyles === 0
            ? `Everything sold in the last ${SLOW_AFTER_DAYS} days`
            : `${countOf(totals.slowStyles, "style")} with no sale in ${SLOW_AFTER_DAYS} days`
        }
      />
    </StatRow>
  );
}
