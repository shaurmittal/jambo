"use client";

import { useEffect, useRef, type ReactNode } from "react";
import { ResolvedRow } from "./resolved-row";
import type { DecisionEntry, Decisions } from "./use-decisions";

type DecisionSlotProps = {
  entry: DecisionEntry;
  decisions: Decisions;
  className?: string;
  /** The card, for as long as it waits for a decision. */
  children: ReactNode;
};

/**
 * One place in a list of suggestions, as an `<li>`. It holds the card, and
 * after a decision the row that says what happened.
 *
 * The button that was pressed goes away with the card. The keyboard then comes
 * here, so the next Tab goes on from this place and a screen reader reads what
 * the row says.
 */
export function DecisionSlot({
  entry: { recommendation, resolution },
  decisions,
  className,
  children,
}: DecisionSlotProps) {
  const ref = useRef<HTMLLIElement>(null);
  const isResolved = resolution !== null;
  const wasResolved = useRef(isResolved);

  useEffect(() => {
    if (wasResolved.current === isResolved) return;
    wasResolved.current = isResolved;
    const active = document.activeElement;
    // Not when somebody has already gone on to something else.
    if (!active || active === document.body) {
      ref.current?.focus({ preventScroll: true });
    }
  }, [isResolved]);

  return (
    <li ref={ref} tabIndex={-1} className={className}>
      {resolution ? (
        <ResolvedRow
          title={recommendation.title}
          resolution={resolution}
          isUndoing={
            decisions.inProgress?.recommendationId === recommendation.id
          }
          isBusy={decisions.isBusy}
          onUndo={() => decisions.undo(recommendation)}
        />
      ) : (
        children
      )}
    </li>
  );
}
