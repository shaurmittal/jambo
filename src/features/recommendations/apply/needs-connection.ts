import { refuse } from "@/features/schedule/actions/as-scheduler";
import type { ApproveResult } from "../types";
import type { Applier } from "./types";

/**
 * The kinds Jambo cannot carry out until a POS is connected. The approval is
 * written down and nothing is sent anywhere, and the answer says exactly that.
 */
async function prepare(): Promise<ApproveResult> {
  return {
    ok: true,
    outcome: "needs_connection",
    message:
      "Approved. Nothing was sent, because no POS is connected yet. Jambo will carry this out once it is.",
    weekStart: null,
  };
}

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
  prepare,
};

export const markdown: Applier<"markdown"> = {
  withEdits: (saved, { percentOff }) => ({
    ok: true,
    payload: { ...saved, percentOff },
  }),
  prepare,
};
