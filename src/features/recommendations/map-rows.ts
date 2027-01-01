/**
 * Turns the database rows of recommendations into what a card needs. It is on
 * its own, away from the query, so it can be tested without a database.
 */
import {
  parseRecommendationContent,
  reasonsSchema,
  type RecommendationContent,
} from "@/lib/domain/recommendation-payloads";
import { arrivalIfApproved } from "@/lib/domain/reorder-arrival";
import type { Tables } from "@/lib/supabase/database.types";
import type { PendingRecommendation } from "./types";

/** Only the columns the page asks for. */
export const PENDING_COLUMNS =
  "id, kind, category, title, summary, metrics, reasons_for, reasons_against, evidence, payload, confidence, impact_cents, for_date";

export type PendingRow = Pick<
  Tables<"recommendations">,
  | "id"
  | "kind"
  | "category"
  | "title"
  | "summary"
  | "metrics"
  | "reasons_for"
  | "reasons_against"
  | "evidence"
  | "payload"
  | "confidence"
  | "impact_cents"
  | "for_date"
>;

export type PendingShiftSuggestion = Extract<
  PendingRecommendation,
  { kind: "add_shift" }
>;

export function isShiftSuggestion(
  recommendation: PendingRecommendation,
): recommendation is PendingShiftSuggestion {
  return recommendation.kind === "add_shift";
}

/**
 * The rows that hold what their kind promises, in the same order. One that
 * does not is left out, because a card drawn from half of it could ask the
 * owner to approve something nobody can carry out. It is logged by id alone:
 * the contents can hold costs and pay, and logs are kept.
 *
 * `today` is the calendar day it is now in the store.
 */
export function mapPendingRows(
  rows: readonly PendingRow[],
  today: string,
): PendingRecommendation[] {
  return rows.flatMap((row) => {
    const content = parseRecommendationContent(row);
    const reasonsFor = reasonsSchema.safeParse(row.reasons_for);
    const reasonsAgainst = reasonsSchema.safeParse(row.reasons_against);
    if (!content || !reasonsFor.success || !reasonsAgainst.success) {
      console.error(
        `Recommendation ${row.id} (${row.kind}) does not fit its shape and is not shown.`,
      );
      return [];
    }
    return [
      {
        ...asOf(today, content, row.for_date),
        id: row.id,
        category: row.category,
        title: row.title,
        summary: row.summary,
        reasonsFor: reasonsFor.data,
        reasonsAgainst: reasonsAgainst.data,
        confidence: row.confidence,
        impactCents: row.impact_cents,
        isFromToday: row.for_date === today,
      },
    ];
  });
}

/**
 * What a card may show today. Only a reorder's arrival moves with the days, and
 * it moves here, once, so that every page shows the same date. The saved row
 * stays as it is, and so does what an approval writes down.
 */
function asOf(
  today: string,
  content: RecommendationContent,
  madeOn: string,
): RecommendationContent {
  if (content.kind !== "reorder") return content;
  const { arrivesOn } = content.payload;
  return {
    ...content,
    payload: {
      ...content.payload,
      arrivesOn: arrivalIfApproved({ arrivesOn, madeOn }, today),
    },
  };
}
