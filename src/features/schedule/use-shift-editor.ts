"use client";

import { useLayoutEffect, useOptimistic, useState, useTransition } from "react";
import { toast } from "sonner";
import type { WeekViewInput } from "@/lib/domain/schedule-view";
import { withShiftChange, type ShiftChange } from "@/lib/domain/shift-changes";
import { createShift, deleteShift, updateShift } from "./actions/shifts";
import type { ShiftActionResult, ShiftFormOutput } from "./schema";
import {
  savedFields,
  typedShift,
  type ShiftEditing,
  type ShiftTarget,
} from "./shift-editing";

type DialogState = {
  /** Kept after closing, so the dialog does not go blank while it fades. */
  target: ShiftTarget | null;
  isOpen: boolean;
  /** Counts up with every opening, so each one starts with fresh fields. */
  opening: number;
};

/**
 * Adding, editing, moving and deleting shifts.
 *
 * `input` is the week with every change already in it, also the ones the
 * server has not answered yet. React's `useOptimistic` drops a change by itself
 * once the answer is in. By then the page has the new data, or, when the server
 * said no, the week goes back to what it was and a toast says why.
 */
export function useShiftEditor(serverInput: WeekViewInput) {
  const [input, applyChange] = useOptimistic(serverInput, withShiftChange);
  const [, startTransition] = useTransition();
  const [dialog, setDialog] = useState<DialogState>({
    target: null,
    isOpen: false,
    opening: 0,
  });

  const open = (target: ShiftTarget) =>
    setDialog(({ opening }) => ({
      target,
      isOpen: true,
      opening: opening + 1,
    }));
  const close = () => setDialog((now) => ({ ...now, isOpen: false }));

  // Next.js keeps this page around, hidden, when somebody goes to another one.
  // Without this the dialog would still be open when they come back.
  useLayoutEffect(() => close, []);

  /** Shows the change now, sends it, and tells the dialog how it went. */
  function run(
    change: ShiftChange,
    send: () => Promise<ShiftActionResult>,
  ): Promise<ShiftActionResult> {
    const { opening } = dialog;
    return new Promise((resolve) => {
      startTransition(async () => {
        applyChange(change);
        const result = await answerOf(send);
        if (result.ok) {
          // Only the dialog this came from. By now another one may be open.
          setDialog((now) =>
            now.opening === opening ? { ...now, isOpen: false } : now,
          );
        } else {
          toast.error(result.error);
        }
        resolve(result);
      });
    });
  }

  const editing: ShiftEditing = {
    onAdd: (day, employeeId) =>
      open({ kind: "add", shiftId: crypto.randomUUID(), day, employeeId }),
    onEdit: (shift, day) =>
      open({ kind: "edit", shiftId: shift.id, day, shift }),
    // A move is an edit without the dialog. The checks were done at the drop,
    // and the server does them again.
    onMove: (shift) =>
      void run({ kind: "save", shift }, () =>
        updateShift({
          shiftId: shift.id,
          ...savedFields(shift, input.settings.timeZone),
        }),
      ),
  };

  return {
    input,
    editing,
    dialog: {
      ...dialog,
      onClose: close,
      onSave: (target: ShiftTarget, fields: ShiftFormOutput) => {
        const shift = typedShift(target, fields, input.settings.timeZone);
        const save = target.kind === "add" ? createShift : updateShift;
        return run({ kind: "save", shift }, () =>
          save({ shiftId: target.shiftId, ...fields }),
        );
      },
      onDelete: ({ shiftId }: ShiftTarget) =>
        run({ kind: "delete", shiftId }, () => deleteShift({ shiftId })),
    },
  };
}

/**
 * A request that got no answer is shown as a "no". It does not claim that
 * nothing was saved: only the answer may have been lost on the way back.
 */
async function answerOf(
  send: () => Promise<ShiftActionResult>,
): Promise<ShiftActionResult> {
  try {
    return await send();
  } catch {
    return {
      ok: false,
      error:
        "Jambo couldn't be reached. Check your connection, then try again.",
    };
  }
}
