"use client";

import { useState } from "react";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { weekOfShift } from "@/lib/domain/recommendation-edit";
import type { WeekViewInput } from "@/lib/domain/schedule-view";
import type { ApproveInput, PendingRecommendation } from "../types";
import type { EditFormProps } from "./edit-form";
import { EditMarkdownForm } from "./edit-markdown-form";
import { EditReorderForm } from "./edit-reorder-form";
import { EditShiftForm } from "./edit-shift-form";

type EditDialogProps = {
  recommendation: PendingRecommendation;
  weeks: Readonly<Record<string, WeekViewInput>>;
  currency: string;
  isOpen: boolean;
  isApproving: boolean;
  onClose: () => void;
  /** Without a payload nothing was changed, and it is a plain approval. */
  onApprove: (
    payload: ApproveInput["payload"],
    onRefused: (error: string) => void,
  ) => void;
};

/**
 * Change a suggestion before approving it. Nothing is sent until "Approve". A
 * yes takes the card and this dialog away. A no keeps both, with the reason and
 * everything that was typed.
 */
export function EditDialog({
  recommendation,
  weeks,
  currency,
  isOpen,
  isApproving,
  onClose,
  onApprove,
}: EditDialogProps) {
  const [error, setError] = useState<string | null>(null);

  /** Not while it is being sent: a no would have no place to show. */
  function close() {
    if (isApproving) return;
    setError(null);
    onClose();
  }

  const form = {
    currency,
    error,
    isApproving,
    onChange: () => setError(null),
    onCancel: close,
    onApprove: (payload: ApproveInput["payload"]) => {
      setError(null);
      onApprove(payload, setError);
    },
  };

  return (
    <Dialog
      open={isOpen}
      onOpenChange={(nextOpen) => {
        if (!nextOpen) close();
      }}
      // A click beside the dialog would throw away what was typed.
      disablePointerDismissal
    >
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Edit before you approve</DialogTitle>
          <DialogDescription>{recommendation.title}</DialogDescription>
        </DialogHeader>
        <FormFor recommendation={recommendation} weeks={weeks} form={form} />
      </DialogContent>
    </Dialog>
  );
}

function FormFor({
  recommendation,
  weeks,
  form,
}: Pick<EditDialogProps, "recommendation" | "weeks"> & {
  form: Omit<EditFormProps<unknown>, "payload" | "onApprove"> & {
    onApprove: (payload: ApproveInput["payload"]) => void;
  };
}) {
  switch (recommendation.kind) {
    case "reorder":
      return <EditReorderForm payload={recommendation.payload} {...form} />;
    case "markdown":
      return <EditMarkdownForm payload={recommendation.payload} {...form} />;
    case "add_shift": {
      const week = weekOfShift(recommendation.payload, weeks);
      return week ? (
        <EditShiftForm payload={recommendation.payload} week={week} {...form} />
      ) : (
        <p>
          Jambo couldn&apos;t load the schedule for that week. Reload the page,
          then try again.
        </p>
      );
    }
  }
}
