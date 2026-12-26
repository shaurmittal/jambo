"use client";

import type { RefObject } from "react";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import type { TeamMember } from "@/lib/domain/schedule-types";
import type { WeekViewInput } from "@/lib/domain/schedule-view";
import type { ShiftActionResult, ShiftFormOutput } from "./schema";
import { cellKey, type ShiftTarget } from "./shift-editing";
import { ShiftForm } from "./shift-form";

type ShiftDialogProps = {
  target: ShiftTarget | null;
  isOpen: boolean;
  opening: number;
  onClose: () => void;
  onSave: (
    target: ShiftTarget,
    fields: ShiftFormOutput,
  ) => Promise<ShiftActionResult>;
  onDelete: (target: ShiftTarget) => Promise<ShiftActionResult>;
  /** The week as it is shown, for the live checks. */
  input: WeekViewInput;
  /** Everyone on the schedule, in the grid's order. */
  people: readonly TeamMember[];
  /** Holds the grid and the phone view: where the keyboard goes back to. */
  boardRef: RefObject<HTMLElement | null>;
};

/** Add a shift, or edit one. */
export function ShiftDialog({
  target,
  isOpen,
  opening,
  onClose,
  onSave,
  onDelete,
  input,
  people,
  boardRef,
}: ShiftDialogProps) {
  return (
    <Dialog
      open={isOpen}
      onOpenChange={(nextOpen) => {
        if (!nextOpen) onClose();
      }}
      // A click beside the dialog would throw away what was typed.
      disablePointerDismissal
    >
      {target && (
        <DialogContent
          // While "Delete this posted shift?" is on top, this one steps back.
          className="transition-[filter] data-nested-dialog-open:brightness-75"
          finalFocus={() => placeToReturnTo(boardRef.current, target)}
        >
          <DialogHeader>
            <DialogTitle>
              {target.kind === "add" ? "Add shift" : "Edit shift"}
            </DialogTitle>
            <DialogDescription>{standing(target)}</DialogDescription>
          </DialogHeader>
          <ShiftForm
            key={opening}
            target={target}
            input={input}
            people={people}
            onSave={(fields) => onSave(target, fields)}
            onDelete={() => onDelete(target)}
            onCancel={onClose}
          />
        </DialogContent>
      )}
    </Dialog>
  );
}

/** Where the shift stands with the team, and what saving does to that. */
function standing(target: ShiftTarget): string {
  if (target.kind === "add") {
    return "It starts as a draft, until the week is posted.";
  }
  const { status, publishedAt } = target.shift;
  if (status === "published") {
    return "Posted. If you change it, it's a draft until the week is posted again.";
  }
  return publishedAt === null
    ? "Draft, not posted yet."
    : "Changed since it was posted. It's a draft until the week is posted again.";
}

/**
 * Where the keyboard goes when the dialog closes: the shift it was about. A
 * shift that is gone, or was never added, leaves its cell, and on a phone the
 * "Add shift" button. `true` lets the dialog go back to where it was opened.
 *
 * The page holds the grid and the phone view at once and hides one of them, so
 * only what is on screen counts.
 */
function placeToReturnTo(
  board: HTMLElement | null,
  target: ShiftTarget,
): HTMLElement | true {
  const employeeId =
    target.kind === "edit" ? target.shift.employeeId : target.employeeId;
  const places = [
    `[data-shift-id="${target.shiftId}"]`,
    `[data-add-target="${cellKey({ day: target.day, employeeId: employeeId ?? null })}"]`,
    "[data-add-shift]",
    '[role="region"][tabindex="0"]',
  ];
  for (const place of places) {
    const found = [...(board?.querySelectorAll<HTMLElement>(place) ?? [])];
    const visible = found.find((el) => el.getClientRects().length > 0);
    if (visible) return visible;
  }
  return true;
}
