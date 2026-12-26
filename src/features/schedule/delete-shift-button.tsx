import { Trash2Icon } from "lucide-react";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import type { PlannedShift } from "@/lib/domain/schedule-types";

type DeleteShiftButtonProps = {
  shift: PlannedShift;
  isDeleting: boolean;
  /** Something is already being sent. */
  isDisabled: boolean;
  onDelete: () => void;
};

/**
 * Deletes a draft at once. Once the team has been given the shift, it asks
 * first, because somebody may be counting on it.
 */
export function DeleteShiftButton({
  shift,
  isDeleting,
  isDisabled,
  onDelete,
}: DeleteShiftButtonProps) {
  const [isAsking, setIsAsking] = useState(false);
  const wasPosted = shift.publishedAt !== null;

  return (
    <>
      <Button
        variant="secondary"
        className="sm:mr-auto"
        disabled={isDisabled}
        focusableWhenDisabled
        onClick={() => (wasPosted ? setIsAsking(true) : onDelete())}
      >
        <Trash2Icon aria-hidden />
        {isDeleting ? "Deleting…" : "Delete"}
      </Button>
      {wasPosted && (
        <Dialog open={isAsking} onOpenChange={setIsAsking}>
          <DialogContent role="alertdialog" className="max-w-sm">
            <DialogHeader>
              <DialogTitle>Delete this posted shift?</DialogTitle>
              <DialogDescription>
                This shift was posted to the team. Deleting it can&apos;t be
                undone, and it counts as a change until the week is posted
                again.
              </DialogDescription>
            </DialogHeader>
            <DialogFooter>
              <DialogClose render={<Button variant="secondary" />}>
                Keep shift
              </DialogClose>
              <Button
                onClick={() => {
                  setIsAsking(false);
                  onDelete();
                }}
              >
                Delete shift
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      )}
    </>
  );
}
