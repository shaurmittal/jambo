import { useLayoutEffect, type RefObject } from "react";

/** A strip of the next day stays in view, to show that there is more. */
const PEEK_PX = 24;

/**
 * Opens the grid with today's column in view, on screens where the seven days
 * do not fit. It scrolls no further than it has to, and not at all when today
 * is already there or is not in this week.
 *
 * Today's heading also asks the browser for this in CSS (`day-cells.tsx`),
 * which newer browsers do before the first paint. This does it for the others,
 * and leaves the grid alone when it was scrolled already.
 */
export function useScrollToToday(scrollerRef: RefObject<HTMLElement | null>) {
  useLayoutEffect(() => {
    const scroller = scrollerRef.current;
    const today = scroller?.querySelector('th[aria-current="date"]');
    if (!scroller || !today || scroller.scrollLeft !== 0) return;
    const hidden =
      today.getBoundingClientRect().right -
      scroller.getBoundingClientRect().right;
    if (hidden > 0) scroller.scrollLeft = hidden + PEEK_PX;
  }, [scrollerRef]);
}
