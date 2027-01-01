import type { PayloadOf } from "@/lib/domain/recommendation-payloads";
import type { RecommendationKind } from "@/lib/domain/recommendation-enums";
import type { Scheduler } from "@/features/schedule/actions/as-scheduler";
import type { ApproveResult, Refusal } from "../types";

/**
 * What approving one kind of recommendation does.
 *
 * An applier decides and never writes. The Postgres function
 * `approve_recommendation` writes the decision, the status, the action and the
 * shift in one go, so an approval can never stop half-way. Undo is one Postgres
 * function for every kind, so an applier has nothing to do with it.
 *
 * A new kind is a new file here and a line in `index.ts`.
 */
export type Applier<Kind extends RecommendationKind> = {
  /**
   * The saved payload with the owner's changes in it. Only what the Edit form
   * offers is taken from `edited`. It comes from a browser, so the price, the
   * supplier and the rest stay what Jambo saved, whatever it says.
   */
  withEdits: (
    saved: PayloadOf<Kind>,
    edited: PayloadOf<Kind>,
    store: Scheduler["store"],
  ) => { ok: true; payload: PayloadOf<Kind> } | Refusal;
  /**
   * Whether what Jambo saw is still so. It gets the saved payload and not the
   * edited one, because the evidence on the card is about that one.
   */
  stillNeeded?: (
    scheduler: Scheduler,
    saved: PayloadOf<Kind>,
  ) => Promise<{ ok: true } | Refusal>;
  /** Checks that it can be done right now, and says what the answer will be. */
  prepare: (
    scheduler: Scheduler,
    payload: PayloadOf<Kind>,
    recommendationId: string,
  ) => Promise<ApproveResult>;
};
