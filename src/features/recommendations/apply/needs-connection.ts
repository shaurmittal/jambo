import { refuse } from "@/features/schedule/actions/as-scheduler";
import type { ApproveResult } from "../types";
import type { Applier } from "./types";

/**
 * The kinds Jambo cannot carry out, because nothing is connected to the store
 * yet. The approval is written down and that is all that happens. The answer
 * says so, and what is left for the owner to do. It promises nothing for later:
 * somebody who waits for Jambo would not order, and somebody who does not would
 * order twice.
 */
const notCarriedOut =
  (message: string) => async (): Promise<ApproveResult> => ({
    ok: true,
    outcome: "needs_connection",
    message,
    weekStart: null,
  });

export const reorder: Applier<"reorder"> = {
  withEdits(saved, edited) {
    const quantities = new Map(
      edited.sizes.map(({ size, quantity }) => [size, quantity]),
    );
    const sizes = saved.sizes.map(({ size }) => ({
      size,
      quantity: quantities.get(size),
    }));
    const isComplete = (
      entry: (typeof sizes)[number],
    ): entry is { size: string; quantity: number } =>
      entry.quantity !== undefined;
    if (
      edited.sizes.length !== saved.sizes.length ||
      !sizes.every(isComplete)
    ) {
      return refuse(
        "The sizes don't match this suggestion. Reload the page, then try again.",
      );
    }
    return { ok: true, payload: { ...saved, sizes } };
  },
  prepare: notCarriedOut(
    "Approved. Nothing was sent, because no supplier is connected. Copy the order on Purchasing and send it yourself.",
  ),
};

export const markdown: Applier<"markdown"> = {
  withEdits: (saved, { percentOff }) => ({
    ok: true,
    payload: { ...saved, percentOff },
  }),
  prepare: notCarriedOut(
    "Approved. No price was changed, because no POS is connected. Change it at your register.",
  ),
};
