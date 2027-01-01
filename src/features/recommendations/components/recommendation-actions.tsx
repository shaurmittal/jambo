"use client";

import { useLayoutEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import type { WeekViewInput } from "@/lib/domain/schedule-view";
import { cn } from "@/lib/utils";
import type { PendingRecommendation } from "../types";
import { EditDialog } from "./edit-dialog";
import { SkipPopover } from "./skip-popover";
import type { Decisions } from "./use-decisions";

type RecommendationActionsProps = {
  recommendation: PendingRecommendation;
  decisions: Decisions;
  /** The schedule weeks the Edit form of a shift checks against. */
  weeks: Readonly<Record<string, WeekViewInput>>;
  currency: string;
  /** "card" fills the width of a card, "strip" is a short row of buttons. */
  layout?: "card" | "strip";
};

/** Approve, Edit and Skip for one suggestion, and what Edit and Skip open. */
export function RecommendationActions({
  recommendation,
  decisions,
  weeks,
  currency,
  layout = "card",
}: RecommendationActionsProps) {
  const [isEditing, setIsEditing] = useState(false);
  // A page that was left must not come back with the dialog open.
  useLayoutEffect(() => () => setIsEditing(false), []);

  const { title } = recommendation;
  const { isBusy, inProgress } = decisions;
  const doing =
    inProgress?.recommendationId === recommendation.id ? inProgress.kind : null;
  const isCard = layout === "card";
  const size = isCard ? "md" : "sm";
  // Three cards have the same three buttons, so each says whose it is.
  const named = (verb: string) => `${verb}: ${title}`;

  return (
    <div className={cn("flex gap-2", isCard && "sm:gap-3")}>
      <Button
        size={size}
        className={cn(isCard && "flex-[1.6]")}
        disabled={isBusy}
        focusableWhenDisabled
        aria-label={named(doing === "approving" ? "Approving" : "Approve")}
        onClick={() => decisions.approve(recommendation)}
      >
        {doing === "approving" ? "Approving…" : "Approve"}
      </Button>
      <Button
        variant="secondary"
        size={size}
        className={cn(isCard && "flex-1")}
        disabled={isBusy}
        focusableWhenDisabled
        aria-label={named("Edit")}
        aria-haspopup="dialog"
        onClick={() => setIsEditing(true)}
      >
        Edit
      </Button>
      <SkipPopover
        label={named(doing === "skipping" ? "Skipping" : "Skip")}
        isSkipping={doing === "skipping"}
        isBusy={isBusy}
        size={size}
        className={cn(isCard && "flex-1")}
        onSkip={(answer) => decisions.skip(recommendation, answer)}
      />
      <EditDialog
        recommendation={recommendation}
        weeks={weeks}
        currency={currency}
        isOpen={isEditing}
        isApproving={doing === "approving"}
        onClose={() => setIsEditing(false)}
        onApprove={(payload, onRefused) =>
          decisions.approve(recommendation, payload, onRefused)
        }
      />
    </div>
  );
}
