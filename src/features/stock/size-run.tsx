import type { StockSize } from "@/lib/domain/stock";
import { cn } from "@/lib/utils";

type SizeRunProps = {
  /** The name of the style, for a screen reader. */
  style: string;
  sizes: readonly StockSize[];
};

/** One small box per size: the size above, how many are left below. */
export function SizeRun({ style, sizes }: SizeRunProps) {
  return (
    <ul
      aria-label={`${style}, in stock by size`}
      className="flex flex-wrap gap-1"
    >
      {sizes.map(({ size, onHand }) => {
        const isOut = onHand === 0;
        return (
          <li
            key={size}
            className={cn(
              "flex min-w-8.5 flex-col items-center rounded-sm border px-1 py-0.5 tabular-nums",
              isOut ? "border-danger/30 bg-danger-tint" : "bg-surface-inset",
            )}
          >
            <span
              className={cn(
                "text-caption",
                isOut ? "text-danger-ink" : "text-ink-muted",
              )}
            >
              <span className="sr-only">Size </span>
              {size}
            </span>
            <span
              className={cn(
                "text-small font-semibold",
                isOut && "text-danger-ink",
              )}
            >
              {isOut ? (
                <>
                  <span aria-hidden>0</span>
                  <span className="sr-only">: out of stock</span>
                </>
              ) : (
                <>
                  <span className="sr-only">: </span>
                  {onHand}
                </>
              )}
            </span>
          </li>
        );
      })}
    </ul>
  );
}
