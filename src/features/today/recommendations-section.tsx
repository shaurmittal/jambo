"use client";

import type { ReactNode } from "react";
import { BearMark } from "@/components/bear-mark";
import { EmptyState } from "@/components/ui/empty-state";
import { DecisionSlot } from "@/features/recommendations/components/decision-slot";
import { useDecisions } from "@/features/recommendations/components/use-decisions";
import type { PendingRecommendations } from "@/features/recommendations/types";
import { RecommendationCard } from "./recommendation-card";

type RecommendationsSectionProps = {
  suggestions: PendingRecommendations;
  currency: string;
  timeZone: string;
};

/** What Jambo suggests, most money first, and what was decided on this visit. */
export function RecommendationsSection({
  suggestions: { recommendations, weeks },
  currency,
  timeZone,
}: RecommendationsSectionProps) {
  const decisions = useDecisions(recommendations);
  const pending = decisions.entries.filter(
    ({ resolution }) => resolution === null,
  );
  const pendingCount = pending.length;

  return (
    <RecommendationsFrame
      count={pendingCount}
      isFromLastNight={pending.every(
        ({ recommendation }) => recommendation.isFromToday,
      )}
    >
      {decisions.entries.length > 0 && (
        <ul
          aria-labelledby="recommendations"
          className="grid gap-4 lg:grid-cols-2 xl:grid-cols-3"
        >
          {decisions.entries.map((entry) => (
            <DecisionSlot
              key={entry.recommendation.id}
              entry={entry}
              decisions={decisions}
              className="min-w-0 rounded-card"
            >
              <RecommendationCard
                recommendation={entry.recommendation}
                decisions={decisions}
                weeks={weeks}
                currency={currency}
                timeZone={timeZone}
              />
            </DecisionSlot>
          ))}
        </ul>
      )}
      {pendingCount === 0 && (
        <EmptyState
          className="rounded-card border bg-surface shadow-card"
          message="You're all caught up. Jambo will have new suggestions tomorrow morning."
        />
      )}
    </RecommendationsFrame>
  );
}

/** The heading with the bear, and whatever belongs under it. */
export function RecommendationsFrame({
  count,
  isFromLastNight = true,
  children,
}: {
  /** `null` when it is not known. */
  count: number | null;
  /** False when one of them has waited since an earlier day. */
  isFromLastNight?: boolean;
  children: ReactNode;
}) {
  const noun = count === 1 ? "recommendation" : "recommendations";
  return (
    <section
      aria-labelledby="recommendations"
      className="flex flex-col gap-4 pt-2"
    >
      <div className="flex flex-wrap items-center gap-x-4 gap-y-1">
        <div className="flex items-center gap-3">
          <BearMark size={24} />
          <h2 id="recommendations" className="section-label">
            {count ? `${count} ` : ""}
            {noun}
            {isFromLastNight && " from last night"}
          </h2>
        </div>
        <span aria-hidden className="h-px flex-1 bg-border max-md:hidden" />
        <p className="text-small text-ink-muted max-md:w-full">
          Nothing happens until you approve
        </p>
      </div>
      {children}
    </section>
  );
}
