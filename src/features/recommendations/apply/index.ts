import {
  refuse,
  type Scheduler,
} from "@/features/schedule/actions/as-scheduler";
import type { RecommendationKind } from "@/lib/domain/recommendation-enums";
import {
  parsePayload,
  type PayloadOf,
} from "@/lib/domain/recommendation-payloads";
import type { ApproveResult, Refusal } from "../types";
import { addShift } from "./add-shift";
import { markdown, reorder } from "./needs-connection";
import type { Applier } from "./types";

const appliers: { [Kind in RecommendationKind]: Applier<Kind> } = {
  add_shift: addShift,
  reorder,
  markdown,
};

export type PreparedApproval =
  | {
      ok: true;
      /** What to tell the owner once it is written down. */
      answer: Extract<ApproveResult, { ok: true }>;
      /** The changed payload, or `null` for a plain Approve. */
      editedPayload: PayloadOf<RecommendationKind> | null;
    }
  | Refusal;

/**
 * Everything that has to be right before an approval is written down.
 * `edited` is what the browser sent, or `undefined` for a plain Approve.
 */
export async function prepareApproval<Kind extends RecommendationKind>(
  scheduler: Scheduler,
  saved: { id: string; kind: Kind; payload: unknown },
  edited: unknown,
): Promise<PreparedApproval> {
  const applier = appliers[saved.kind];
  const original = parsePayload(saved.kind, saved.payload);
  if (!original.success) {
    return refuse("Jambo can't read this suggestion any more. Skip it.");
  }

  const needed = await applier.stillNeeded?.(scheduler, original.data);
  if (needed && !needed.ok) return needed;

  let payload = original.data;
  if (edited !== undefined) {
    const typed = parsePayload(saved.kind, edited);
    if (!typed.success) return refuse(sentenceOf(typed.error.issues));
    const changed = applier.withEdits(payload, typed.data, scheduler.store);
    if (!changed.ok) return changed;
    // The whole thing once more: it is now part saved and part typed.
    const whole = parsePayload(saved.kind, changed.payload);
    if (!whole.success) return refuse(sentenceOf(whole.error.issues));
    payload = whole.data;
  }

  const answer = await applier.prepare(scheduler, payload, saved.id);
  if (!answer.ok) return answer;
  return {
    ok: true,
    answer,
    editedPayload: edited === undefined ? null : payload,
  };
}

/**
 * The rules the owner can break have a sentence of their own. For anything
 * else zod would say "expected string, received undefined", which must never
 * reach a person.
 */
function sentenceOf(issues: readonly { code: string; message: string }[]) {
  const ownWords = issues.find(({ message }) => /^[A-Z].*\.$/.test(message));
  return (
    ownWords?.message ?? "Something in the form is missing. Check it again."
  );
}
