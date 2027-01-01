"use client";

import { BearMark } from "@/components/bear-mark";
import { DecisionSlot } from "@/features/recommendations/components/decision-slot";
import { RecommendationActions } from "@/features/recommendations/components/recommendation-actions";
import {
  useDecisions,
  type DecisionEntry,
} from "@/features/recommendations/components/use-decisions";
import type { PendingShiftSuggestion } from "@/features/recommendations/map-rows";
import { metricsLine } from "@/lib/domain/recommendation-words";
import type { WeekViewInput } from "@/lib/domain/schedule-view";

type JamboSuggestsProps = {
  /** The staffing suggestions for the week shown, nobody else's. */
  suggestions: readonly PendingShiftSuggestion[];
  input: WeekViewInput;
  currency: string;
};

/**
 * What Jambo would add to this week, above the grid. The buttons, the dialogs
 * and the answers are the same ones as on Today. There is nothing here when
 * there is nothing to suggest.
 *
 * The evidence is the grid itself: the day's chip says which hours are short.
 * The reasons are said in words, and never without the one against.
 */
export function JamboSuggests({
  suggestions,
  input,
  currency,
}: JamboSuggestsProps) {
  const decisions = useDecisions(suggestions);
  const { entries } = decisions;
  if (entries.length === 0) return null;
  const weeks = { [input.weekStart]: input };

  return (
    <section
      aria-labelledby="jambo-suggests"
      className="flex flex-col gap-3 rounded-card border bg-surface p-4 shadow-card"
    >
      <h2
        id="jambo-suggests"
        className="flex items-center gap-2 text-label text-ink-muted uppercase"
      >
        <BearMark size={20} className="shrink-0" />
        Jambo suggests
      </h2>
      <ul className="flex flex-col gap-3">
        {entries.map(({ recommendation, resolution }) => (
          <DecisionSlot
            key={recommendation.id}
            entry={{ recommendation, resolution: withoutLink(resolution) }}
            decisions={decisions}
            className="rounded-card"
          >
            <div className="flex flex-wrap items-center justify-between gap-x-6 gap-y-3">
              <div className="flex min-w-0 flex-1 basis-80 flex-col gap-0.5">
                <p className="text-body">
                  <span className="font-semibold">{recommendation.title}</span>
                  <span className="text-ink-muted tabular-nums">
                    {" · "}
                    {metricsLine(recommendation, currency)}
                  </span>
                </p>
                <p className="text-small text-ink-muted">
                  {recommendation.reasonsFor[0]}{" "}
                  <span className="font-medium text-ink">Watch out:</span>{" "}
                  {recommendation.reasonsAgainst[0]}
                </p>
              </div>
              <RecommendationActions
                recommendation={recommendation}
                decisions={decisions}
                weeks={weeks}
                currency={currency}
                layout="strip"
              />
            </div>
          </DecisionSlot>
        ))}
      </ul>
    </section>
  );
}

/** "View schedule" would lead to the page this is on. */
function withoutLink(
  resolution: DecisionEntry["resolution"],
): DecisionEntry["resolution"] {
  return resolution && { ...resolution, weekStart: null };
}
