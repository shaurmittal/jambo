"use server";

import { asScheduler, refuse } from "@/features/schedule/actions/as-scheduler";
import { shiftErrorMessage } from "@/lib/domain/shift-messages";
import { prepareApproval } from "./apply";
import { approveSchema, skipSchema, undoSchema } from "./schema";
import type {
  ApproveInput,
  ApproveResult,
  DecisionResult,
  Refusal,
  SkipInput,
  UndoInput,
} from "./types";

const SUBJECT = "Jambo's suggestions";

const ALREADY_DECIDED = "This suggestion was already decided on.";
const NOT_YOURS =
  "This suggestion is gone, or it isn't yours to decide. Reload the page.";

/**
 * The sentence for each code the database functions refuse with (they are
 * listed at the top of the migration `recommendation_actions`).
 */
const refusals: Partial<Record<string, string>> = {
  "42501": NOT_YOURS,
  JM001: ALREADY_DECIDED,
  JM002: "The time for this suggestion has passed.",
  JM003: "There is nothing to undo here. Reload the page.",
  JM004:
    "The shift was changed, posted or deleted since, so this can't be undone. Change it on the Schedule page.",
  // Somebody saved a shift between our check and the write.
  "23P01": `${shiftErrorMessage("overlap", { name: null })} Edit the suggestion or skip it.`,
};

/** A refusal the owner can read. Anything else is a fault, and is thrown. */
function refusalFor(error: { code: string }): Refusal {
  const sentence = refusals[error.code];
  if (!sentence) throw error;
  return refuse(sentence);
}

/**
 * Approve, or approve with changes when there is a payload.
 *
 * The app decides what should happen, and one Postgres function writes the
 * decision, the status, the action and the shift together.
 */
export async function approveRecommendation(
  input: ApproveInput,
): Promise<ApproveResult> {
  return asScheduler(
    SUBJECT,
    approveSchema,
    input,
    async (scheduler, { recommendationId, payload }) => {
      const { supabase, store } = scheduler;
      const { data: saved } = await supabase
        .from("recommendations")
        .select("id, kind, status, payload")
        .eq("id", recommendationId)
        .eq("store_id", store.id)
        .maybeSingle()
        .throwOnError();
      if (!saved) return refuse(NOT_YOURS);
      // Asked before the checks. When only the answer of a first press was
      // lost, the person "already has a shift then", and it is this one.
      if (saved.status !== "pending") return refuse(ALREADY_DECIDED);

      const prepared = await prepareApproval(scheduler, saved, payload);
      if (!prepared.ok) return prepared;
      const { answer, editedPayload } = prepared;

      const { error } = await supabase.rpc("approve_recommendation", {
        target_recommendation: recommendationId,
        outcome: answer.outcome,
        ...(editedPayload && { edited_payload: editedPayload }),
      });
      return error ? refusalFor(error) : answer;
    },
  );
}

/** Skips a suggestion, with or without a reason. Nothing else happens. */
export async function skipRecommendation(
  input: SkipInput,
): Promise<DecisionResult> {
  return asScheduler(
    SUBJECT,
    skipSchema,
    input,
    async ({ supabase }, { recommendationId, reason, note }) => {
      const { error } = await supabase.rpc("skip_recommendation", {
        target_recommendation: recommendationId,
        ...(reason && { reason }),
        ...(note && { note }),
      });
      return error ? refusalFor(error) : { ok: true };
    },
  );
}

/**
 * Takes the last decision back. If it put a shift on the schedule, the shift
 * goes too, as long as nobody has touched it since.
 */
export async function undoRecommendation(
  input: UndoInput,
): Promise<DecisionResult> {
  return asScheduler(
    SUBJECT,
    undoSchema,
    input,
    async ({ supabase }, { recommendationId }) => {
      const { error } = await supabase.rpc("undo_recommendation", {
        target_recommendation: recommendationId,
      });
      return error ? refusalFor(error) : { ok: true };
    },
  );
}
