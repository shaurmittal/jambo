import type {
  RecommendationCategory,
  RecommendationConfidence,
  SkipReason,
} from "@/lib/domain/recommendation-enums";
import type {
  PayloadOf,
  RecommendationContent,
} from "@/lib/domain/recommendation-payloads";
import type { WeekViewInput } from "@/lib/domain/schedule-view";

/** One pending suggestion, checked and ready to draw as a card. */
export type PendingRecommendation = RecommendationContent & {
  id: string;
  category: RecommendationCategory;
  title: string;
  summary: string;
  /** Most important first. Never empty. */
  reasonsFor: string[];
  reasonsAgainst: string[];
  confidence: RecommendationConfidence;
  /** The money the action itself moves. Cards are in this order, largest first. */
  impactCents: number;
  /** Whether it was made for today, and has not waited since an earlier day. */
  isFromToday: boolean;
};

export type PendingRecommendations = {
  recommendations: PendingRecommendation[];
  /**
   * The schedule week of each pending staffing suggestion, by the week's first
   * day. The edit form runs the Schedule page's own shift checks on it.
   */
  weeks: Record<string, WeekViewInput>;
};

export type Refusal = { ok: false; error: string };

/** `payload` is left out for a plain Approve, and sent for "Approve with changes". */
export type ApproveInput = {
  recommendationId: string;
  payload?: PayloadOf<"reorder" | "markdown" | "add_shift">;
};
export type SkipInput = {
  recommendationId: string;
  reason?: SkipReason;
  /** The owner's own words, only with the reason "other". */
  note?: string;
};
export type UndoInput = { recommendationId: string };

export type ApproveResult =
  | {
      ok: true;
      /** "needs_connection": nothing was sent anywhere. Never say otherwise. */
      outcome: "done" | "needs_connection";
      /** What the resolved row says, already in plain words. */
      message: string;
      /** For a shift: the first day of its week, for "View schedule". */
      weekStart: string | null;
    }
  | Refusal;
export type DecisionResult = { ok: true } | Refusal;
