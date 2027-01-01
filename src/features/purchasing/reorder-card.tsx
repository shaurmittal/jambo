import { Card } from "@/components/ui/card";
import { Chip } from "@/components/ui/chip";
import { RecommendationActions } from "@/features/recommendations/components/recommendation-actions";
import type { Decisions } from "@/features/recommendations/components/use-decisions";
import { Reasons } from "@/features/today/reasons";
import { ReorderEvidence } from "@/features/today/reorder-evidence";
import { metricsLine } from "@/lib/domain/recommendation-words";
import type { PendingReorder } from "./queries";

type ReorderCardProps = {
  recommendation: PendingReorder;
  decisions: Decisions;
  currency: string;
};

/**
 * A reorder Jambo suggests. The evidence, the reasons and the buttons are the
 * ones on Today, side by side because this page has the width for it.
 */
export function ReorderCard({
  recommendation,
  decisions,
  currency,
}: ReorderCardProps) {
  const { title, metrics, payload, evidence, confidence } = recommendation;
  return (
    <Card size="sm">
      <div className="grid gap-5 px-5 md:grid-cols-2 lg:gap-8">
        <div className="flex min-w-0 flex-col gap-3">
          <ReorderEvidence payload={payload} evidence={evidence} />
        </div>
        <div className="flex min-w-0 flex-col gap-3">
          <div className="flex flex-wrap gap-2">
            <Chip
              dot
              variant={metrics.chip.tone}
              className="px-2 text-caption font-medium"
            >
              {metrics.chip.text}
            </Chip>
            {confidence === "early" && (
              <Chip className="px-2 text-caption font-medium">
                Early: Jambo is still learning this store
              </Chip>
            )}
          </div>
          <div className="flex flex-col gap-0.5">
            <h3 className="text-title">{title}</h3>
            <p className="text-small text-ink-muted tabular-nums">
              {payload.supplier} · {metricsLine(recommendation, currency)}
            </p>
          </div>
          <Reasons
            title={title}
            reasonsFor={recommendation.reasonsFor}
            reasonsAgainst={recommendation.reasonsAgainst}
          />
          <div className="mt-auto pt-2">
            <RecommendationActions
              recommendation={recommendation}
              decisions={decisions}
              // Only the Edit form of a shift needs the schedule.
              weeks={{}}
              currency={currency}
            />
          </div>
        </div>
      </div>
    </Card>
  );
}
