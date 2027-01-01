"use client";

import { useLayoutEffect, useState } from "react";
import { toast } from "sonner";
import { useRequest } from "@/features/schedule/use-request";
import type { SkipReason } from "@/lib/domain/recommendation-enums";
import { changeWords } from "@/lib/domain/recommendation-words";
import {
  approveRecommendation,
  skipRecommendation,
  undoRecommendation,
} from "../actions";
import type { ApproveInput, PendingRecommendation } from "../types";

/** What became of a card the owner decided on. */
export type Resolution = {
  kind: "approved" | "skipped";
  /** What the row says. For an approval these are the server's own words. */
  message: string;
  /** The week of the schedule to look at, when a shift was put there. */
  weekStart: string | null;
};

/** One place in the list: a card, or the row it turned into. */
export type DecisionEntry = {
  recommendation: PendingRecommendation;
  /** `null` while it still waits for a decision. */
  resolution: Resolution | null;
};

/** What is being sent, and for which recommendation. */
type DecisionInProgress = {
  recommendationId: string;
  kind: "approving" | "skipping" | "undoing";
};

export type Decisions = ReturnType<typeof useDecisions>;

/**
 * Approve, skip and undo for a list of suggestions.
 *
 * Nothing is shown as decided before the server has said so, and only one
 * request is on its way at a time. After a decision the refreshed page no
 * longer sends that suggestion, so this keeps it, as a row with Undo, until the
 * page is left. Undo brings the card back in the same place.
 */
export function useDecisions(pending: readonly PendingRecommendation[]) {
  const { isBusy, send } = useRequest();
  const [inProgress, setInProgress] = useState<DecisionInProgress | null>(null);
  const [resolved, setResolved] = useState<DecisionEntry[]>([]);
  // Next.js keeps a page that was left, state and all, for when somebody comes
  // back to it. By then an undo may no longer be possible.
  useLayoutEffect(() => () => setResolved([]), []);

  function resolve(
    recommendation: PendingRecommendation,
    resolution: Resolution,
  ) {
    setResolved((rows) => [
      ...rows.filter((row) => row.recommendation.id !== recommendation.id),
      { recommendation, resolution },
    ]);
  }

  /**
   * `payload` is for "Approve with changes". A refusal goes to `onRefused` when
   * there is one, for a form that is still open, and otherwise to a toast.
   */
  function approve(
    recommendation: PendingRecommendation,
    payload?: ApproveInput["payload"],
    onRefused?: (error: string) => void,
  ) {
    const recommendationId = recommendation.id;
    const isSent = send(
      () =>
        approveRecommendation(
          payload ? { recommendationId, payload } : { recommendationId },
        ),
      (result, isOnPage) => {
        setInProgress(null);
        if (!result.ok) {
          if (onRefused && isOnPage) onRefused(result.error);
          else toast.error(result.error);
        } else if (isOnPage) {
          const change = payload && changeWords(recommendation, payload);
          resolve(recommendation, {
            kind: "approved",
            message: change ? `${result.message} ${change}` : result.message,
            weekStart: result.weekStart,
          });
        }
      },
    );
    if (isSent) setInProgress({ recommendationId, kind: "approving" });
  }

  function skip(
    recommendation: PendingRecommendation,
    answer: { reason?: SkipReason; note?: string },
  ) {
    const recommendationId = recommendation.id;
    const isSent = send(
      () => skipRecommendation({ recommendationId, ...answer }),
      (result, isOnPage) => {
        setInProgress(null);
        if (!result.ok) toast.error(result.error);
        else if (isOnPage) {
          resolve(recommendation, {
            kind: "skipped",
            message: "Skipped.",
            weekStart: null,
          });
        }
      },
    );
    if (isSent) setInProgress({ recommendationId, kind: "skipping" });
  }

  function undo({ id: recommendationId }: Pick<PendingRecommendation, "id">) {
    const isSent = send(
      () => undoRecommendation({ recommendationId }),
      (result) => {
        setInProgress(null);
        if (!result.ok) {
          toast.error(result.error);
          return;
        }
        setResolved((rows) =>
          rows.filter((row) => row.recommendation.id !== recommendationId),
        );
      },
    );
    if (isSent) setInProgress({ recommendationId, kind: "undoing" });
  }

  return {
    entries: entriesOf(pending, resolved),
    isBusy,
    inProgress,
    approve,
    skip,
    undo,
  };
}

/**
 * The cards and the rows in one list, in the order of the cards: most money
 * first. So a row stays where its card was.
 */
function entriesOf(
  pending: readonly PendingRecommendation[],
  resolved: readonly DecisionEntry[],
): DecisionEntry[] {
  const isResolved = (id: string) =>
    resolved.some(({ recommendation }) => recommendation.id === id);
  return [
    ...pending
      .filter(({ id }) => !isResolved(id))
      .map((recommendation) => ({ recommendation, resolution: null })),
    ...resolved,
  ].toSorted(
    ({ recommendation: a }, { recommendation: b }) =>
      b.impactCents - a.impactCents || (a.id < b.id ? -1 : 1),
  );
}
