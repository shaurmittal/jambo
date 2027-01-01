import { Card } from "@/components/ui/card";
import { CategoryTag } from "@/components/ui/category-tag";
import { Chip } from "@/components/ui/chip";
import { InfoPopover } from "@/components/ui/info-popover";
import { RecommendationActions } from "@/features/recommendations/components/recommendation-actions";
import type { Decisions } from "@/features/recommendations/components/use-decisions";
import type {
  PendingRecommendation,
  PendingRecommendations,
} from "@/features/recommendations/types";
import { metricsLine } from "@/lib/domain/recommendation-words";
import { MarkdownEvidence } from "./markdown-evidence";
import { Reasons } from "./reasons";
import { ReorderEvidence } from "./reorder-evidence";
import { ShiftEvidence } from "./shift-evidence";

type RecommendationCardProps = {
  recommendation: PendingRecommendation;
  decisions: Decisions;
  weeks: PendingRecommendations["weeks"];
  currency: string;
  timeZone: string;
};

/** One suggestion: what, why, why not, and three buttons. */
export function RecommendationCard({
  recommendation,
  decisions,
  weeks,
  currency,
  timeZone,
}: RecommendationCardProps) {
  const { category, confidence, metrics, title } = recommendation;
  return (
    <Card size="sm" className="h-full gap-4">
      <div className="flex flex-wrap items-center justify-between gap-x-2 gap-y-2 px-5">
        <div className="flex items-center gap-1.5">
          <CategoryTag category={category} />
          {confidence === "early" && <EarlyChip />}
        </div>
        <Chip
          dot
          variant={metrics.chip.tone}
          className="px-2 text-caption font-medium"
        >
          {metrics.chip.text}
        </Chip>
      </div>
      {/* The same height in every card, so the titles below line up. */}
      <div className="flex flex-col gap-3 px-5 lg:min-h-65">
        <Evidence
          recommendation={recommendation}
          weeks={weeks}
          currency={currency}
          timeZone={timeZone}
        />
      </div>
      <div className="flex flex-1 flex-col gap-3 px-5">
        <div className="flex flex-col gap-0.5">
          <h3 className="text-title">{title}</h3>
          <p className="text-small text-ink-muted tabular-nums">
            {metricsLine(recommendation, currency)}
          </p>
        </div>
        <Reasons
          title={title}
          reasonsFor={recommendation.reasonsFor}
          reasonsAgainst={recommendation.reasonsAgainst}
        />
        <div className="mt-auto pt-2 print:hidden">
          <RecommendationActions
            recommendation={recommendation}
            decisions={decisions}
            weeks={weeks}
            currency={currency}
          />
        </div>
      </div>
    </Card>
  );
}

function Evidence({
  recommendation,
  weeks,
  currency,
  timeZone,
}: Omit<RecommendationCardProps, "decisions">) {
  switch (recommendation.kind) {
    case "reorder":
      return <ReorderEvidence {...recommendation} />;
    case "markdown":
      return <MarkdownEvidence {...recommendation} currency={currency} />;
    case "add_shift": {
      const { employeeId } = recommendation.payload;
      const person = Object.values(weeks)
        .flatMap(({ employees }) => employees)
        .find(({ id }) => id === employeeId);
      return (
        <ShiftEvidence
          payload={recommendation.payload}
          metrics={recommendation.metrics}
          evidence={recommendation.evidence}
          color={person?.color ?? null}
          timeZone={timeZone}
        />
      );
    }
  }
}

function EarlyChip() {
  return (
    <InfoPopover
      title="Early"
      content={
        <p className="text-small text-ink-muted">
          Jambo is still learning this store.
        </p>
      }
      trigger={
        <button
          type="button"
          className="rounded-sm border bg-surface-inset px-1.5 py-0.75 text-caption font-medium text-ink-muted"
        />
      }
    >
      Early
    </InfoPopover>
  );
}
