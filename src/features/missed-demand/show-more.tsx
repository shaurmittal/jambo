import { useRef, useState } from "react";
import { flushSync } from "react-dom";
import { Button } from "@/components/ui/button";

/**
 * How much of a long list is shown: `page` at first, and as many more with each
 * press.
 *
 * The button goes away with the last press, and the keyboard would be lost with
 * it. Then the first of the new rows takes it: give that row `firstNewRef` and
 * `tabIndex={-1}`.
 */
export function useShowMore<Row extends HTMLElement>(
  page: number,
  total: number,
) {
  const [limit, setLimit] = useState(page);
  const firstNewRef = useRef<Row>(null);
  return {
    limit,
    /** Where the rows of the last press start. `null` before the first one. */
    firstNew: limit > page ? limit - page : null,
    firstNewRef,
    showMore: () => {
      // At once, so that the new rows are there to be given the keyboard.
      flushSync(() => setLimit(limit + page));
      if (limit + page >= total) firstNewRef.current?.focus();
    },
  };
}

type ShowMoreProps = {
  shown: number;
  total: number;
  onShowMore: () => void;
};

/** Under a list that is cut short. Nothing at all once everything is shown. */
export function ShowMore({ shown, total, onShowMore }: ShowMoreProps) {
  if (shown >= total) return null;
  return (
    <div className="flex flex-wrap items-center gap-3 px-(--card-spacing)">
      <Button variant="secondary" size="sm" onClick={onShowMore}>
        Show more
      </Button>
      <span className="text-small text-ink-muted tabular-nums">
        {shown} of {total} shown
      </span>
    </div>
  );
}
