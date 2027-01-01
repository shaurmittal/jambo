import { ProductTile } from "@/components/illustrations/product-tile";
import type { StockFacts } from "@/lib/domain/stock";
import type { StockItem } from "./queries";
import { SizeRun } from "./size-run";
import { StatusChip } from "./status-chip";
import { categoryNames, lastsWords, unitWords } from "./stock-words";

/** The button of a row. The sheet gives the keyboard back to it. */
export const rowButtonId = (styleId: string) => `style-${styleId}`;

type StockRowProps = {
  item: StockItem & StockFacts;
  today: string;
  onOpen: () => void;
};

/**
 * One style. The name is the button, and it reaches over the whole row, so a
 * click anywhere opens the style and the keyboard stops here only once.
 */
export function StockRow({ item, today, onOpen }: StockRowProps) {
  const { id, name, supplier, category, sizes, onHand, lastSoldOn } = item;
  return (
    <li className="relative grid grid-cols-[3.5rem_1fr] items-center gap-x-4 gap-y-3 px-4 py-3.5 transition-colors duration-150 ease-out hover:bg-surface-inset sm:px-5 lg:grid-cols-[3.5rem_minmax(0,1fr)_9.5rem_31rem] xl:grid-cols-[3.5rem_minmax(0,1fr)_10.5rem_31rem]">
      <ProductTile
        style={name}
        category={category}
        size="sm"
        className="size-14 rounded-control"
      />
      <div className="flex min-w-0 flex-col items-start gap-0.5">
        <button
          type="button"
          id={rowButtonId(id)}
          aria-haspopup="dialog"
          onClick={onOpen}
          className="rounded-sm text-left font-semibold wrap-break-word after:absolute after:inset-0"
        >
          {name}
        </button>
        <p className="text-small text-ink-muted">
          {supplier} · {categoryNames[category]}
        </p>
        <div className="mt-1">
          <StatusChip facts={item} />
        </div>
      </div>
      <div className="max-lg:col-span-2 max-lg:flex max-lg:flex-wrap max-lg:items-baseline max-lg:gap-x-2">
        <p className="font-semibold tabular-nums">
          {unitWords(onHand, category)}
        </p>
        <p className="text-small text-ink-muted tabular-nums">
          {lastsWords(item, lastSoldOn, today)}
        </p>
      </div>
      <div className="max-lg:col-span-2">
        <SizeRun style={name} sizes={sizes} />
      </div>
    </li>
  );
}
