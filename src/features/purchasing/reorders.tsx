"use client";

import { useEffect, useRef, type ReactNode } from "react";
import { BearMark } from "@/components/bear-mark";
import { DecisionSlot } from "@/features/recommendations/components/decision-slot";
import { useDecisions } from "@/features/recommendations/components/use-decisions";
import { ApprovedOrder } from "./approved-order";
import type { ApprovedReorder } from "./approved-reorders";
import type { PendingReorder } from "./queries";
import { ReorderCard } from "./reorder-card";

type ReordersProps = {
  pending: readonly PendingReorder[];
  approved: readonly ApprovedReorder[];
  currency: string;
  /** The supplier the page is narrowed to, if any. */
  supplierName: string | null;
};

const idOf = (recommendationId: string) => `reorder-${recommendationId}`;

/**
 * The reorders Jambo suggests and the ones that were approved. Approving one
 * moves it from the first list to the second, and Undo moves it back.
 */
export function Reorders({
  pending,
  approved,
  currency,
  supplierName,
}: ReordersProps) {
  const decisions = useDecisions(pending);
  const isApproved = (id: string) => approved.some((one) => one.id === id);
  // An approved one is in the second list. A skipped one stays here as a row
  // with Undo until the page is left.
  const entries = decisions.entries.filter(
    ({ recommendation }) => !isApproved(recommendation.id),
  );
  const waiting = entries.filter(({ resolution }) => resolution === null);
  useFocusFollows(waiting.map((entry) => entry.recommendation.id).join());

  // Somebody else's reorders are not on the page, so it must not say "none".
  const whose = supplierName ? ` from ${supplierName}` : "";

  return (
    <>
      <section aria-labelledby="suggested" className="flex flex-col gap-4">
        <SectionHead
          id="suggested"
          title={
            waiting.length === 1
              ? `1 reorder${whose} to decide on`
              : `${waiting.length || "No"} reorders${whose} to decide on`
          }
          note="Nothing happens until you approve"
          hasBear
        />
        {entries.length > 0 ? (
          <ul aria-labelledby="suggested" className="flex flex-col gap-4">
            {entries.map((entry) => {
              const { recommendation } = entry;
              if (recommendation.kind !== "reorder") return null;
              return (
                <DecisionSlot
                  key={recommendation.id}
                  entry={entry}
                  decisions={decisions}
                  className="min-w-0 rounded-card"
                >
                  <div
                    id={idOf(recommendation.id)}
                    tabIndex={-1}
                    className="rounded-card"
                  >
                    <ReorderCard
                      recommendation={recommendation}
                      decisions={decisions}
                      currency={currency}
                    />
                  </div>
                </DecisionSlot>
              );
            })}
          </ul>
        ) : (
          <p className="rounded-card border bg-surface px-5 py-4 text-ink-muted shadow-card">
            {approved.length > 0
              ? "Nothing is waiting for you. What you approved is below."
              : "Nothing is waiting for you. When Jambo suggests a reorder, it shows up here and on Today."}
          </p>
        )}
      </section>

      {approved.length > 0 && (
        <section aria-labelledby="approved" className="flex flex-col gap-4">
          <SectionHead id="approved" title="Approved, not sent" />
          <ul aria-labelledby="approved" className="grid gap-4 lg:grid-cols-2">
            {approved.map((order) => (
              <li
                key={order.id}
                id={idOf(order.id)}
                tabIndex={-1}
                className="min-w-0 rounded-card"
              >
                <ApprovedOrder
                  order={order}
                  currency={currency}
                  isUndoing={
                    decisions.inProgress?.kind === "undoing" &&
                    decisions.inProgress.recommendationId === order.id
                  }
                  isBusy={decisions.isBusy}
                  onUndo={() => decisions.undo(order)}
                />
              </li>
            ))}
          </ul>
        </section>
      )}
    </>
  );
}

/**
 * The button that was pressed goes away when a card moves to the other list.
 * The keyboard then goes to where the card went, so the next Tab goes on from
 * there and a screen reader reads it.
 */
function useFocusFollows(waitingIds: string) {
  const before = useRef(waitingIds);
  useEffect(() => {
    if (before.current === waitingIds) return;
    const was = before.current.split(",");
    const is = waitingIds.split(",");
    before.current = waitingIds;
    const moved = [
      ...was.filter((id) => !is.includes(id)),
      ...is.filter((id) => !was.includes(id)),
    ].find((id) => id !== "");
    const active = document.activeElement;
    // Not when somebody has already gone on to something else.
    if (moved && (!active || active === document.body)) {
      document.getElementById(idOf(moved))?.focus();
    }
  }, [waitingIds]);
}

function SectionHead({
  id,
  title,
  note,
  hasBear = false,
}: {
  id: string;
  title: string;
  note?: ReactNode;
  /** Only where Jambo is the one suggesting. */
  hasBear?: boolean;
}) {
  return (
    <div className="flex flex-wrap items-center gap-x-4 gap-y-1">
      <div className="flex items-center gap-3">
        {hasBear && <BearMark size={24} />}
        <h2 id={id} className="section-label">
          {title}
        </h2>
      </div>
      <span aria-hidden className="h-px flex-1 bg-border max-md:hidden" />
      {note && (
        <p className="text-small text-ink-muted max-md:w-full">{note}</p>
      )}
    </div>
  );
}
