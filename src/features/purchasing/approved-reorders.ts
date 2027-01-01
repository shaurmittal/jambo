/**
 * Reorders the owner approved and Jambo could not send. On its own, away from
 * the query, so it can be tested without a database.
 */
import { orderText } from "@/lib/domain/purchasing";
import { arrivalIfApproved } from "@/lib/domain/reorder-arrival";
import {
  parsePayload,
  type ReorderPayload,
} from "@/lib/domain/recommendation-payloads";
import type { Tables } from "@/lib/supabase/database.types";
import { todayInTimeZone } from "@/lib/time/calendar-day";

export const APPROVED_COLUMNS =
  "id, for_date, actions(status, created_at, decision:recommendation_decisions(decision, final_payload, decided_at))";

export type ApprovedRow = Pick<Tables<"recommendations">, "id" | "for_date"> & {
  actions: (Pick<Tables<"actions">, "status" | "created_at"> & {
    decision: Pick<
      Tables<"recommendation_decisions">,
      "decision" | "final_payload" | "decided_at"
    >;
  })[];
};

export type ApprovedReorder = {
  /** The recommendation's id, for Undo. */
  id: string;
  /**
   * What was approved, with the owner's own changes in it. Its arrival date is
   * the one the owner saw that day, which the log does not hold: a suggestion
   * that waited a week arrives a week later than when it was made.
   */
  payload: ReorderPayload;
  isEdited: boolean;
  /** The day it was approved, on the store's calendar. */
  approvedOn: string;
  /** The order as plain text, for "Copy order". */
  text: string;
};

type StoreFacts = {
  name: string;
  currency: string;
  timeZone: string;
  isDemo: boolean;
};

/**
 * The approvals that still stand, newest first. A suggestion can be approved,
 * undone and approved again. Each time leaves an action, and the newest one that
 * was not undone points at the decision that counts.
 */
export function mapApprovedRows(
  rows: readonly ApprovedRow[],
  store: StoreFacts,
): ApprovedReorder[] {
  return rows
    .flatMap((row) => {
      const standing = row.actions
        .filter(({ status }) => status !== "undone")
        .toSorted((a, b) => Date.parse(b.created_at) - Date.parse(a.created_at))
        .at(0);
      if (standing?.status !== "needs_connection") return [];

      const { decision } = standing;
      const payload = parsePayload("reorder", decision.final_payload);
      if (!payload.success) {
        // By id alone: the contents hold costs, and logs are kept.
        console.error(`Approved reorder ${row.id} does not fit its shape.`);
        return [];
      }
      const approvedOn = todayInTimeZone(
        store.timeZone,
        new Date(decision.decided_at),
      );
      const arrivesOn = arrivalIfApproved(
        { arrivesOn: payload.data.arrivesOn, madeOn: row.for_date },
        approvedOn,
      );
      return [
        {
          id: row.id,
          payload: { ...payload.data, arrivesOn },
          approvedOn,
          decision,
        },
      ];
    })
    .toSorted(
      (a, b) =>
        Date.parse(b.decision.decided_at) - Date.parse(a.decision.decided_at),
    )
    .map(({ id, payload, approvedOn, decision }) => ({
      id,
      payload,
      isEdited: decision.decision === "edited",
      approvedOn,
      text: orderText(payload, store),
    }));
}
