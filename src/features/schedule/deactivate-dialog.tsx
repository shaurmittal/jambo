import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { FormError } from "@/components/ui/form-error";
import type { TeamMember } from "@/lib/domain/schedule-types";
import { firstName } from "@/lib/domain/shift-messages";
import { setEmployeeActive } from "./actions/team";
import { useTeamRequest } from "./use-team-request";

type DeactivateDialogProps = {
  person: TeamMember;
  isOpen: boolean;
  onClose: () => void;
  /** Where the keyboard goes when this closes. */
  finalFocus: () => HTMLElement | null;
};

/** Asks before switching somebody off, and says what happens to their shifts. */
export function DeactivateDialog({
  person,
  isOpen,
  onClose,
  finalFocus,
}: DeactivateDialogProps) {
  const { isBusy, error, clearError, send } = useTeamRequest();
  const name = firstName(person.fullName);

  /** Not while it is being sent: a no would have no place to show. */
  function close() {
    if (isBusy) return;
    clearError();
    onClose();
  }

  return (
    <Dialog
      open={isOpen}
      onOpenChange={(nextOpen) => {
        if (!nextOpen) close();
      }}
    >
      <DialogContent
        role="alertdialog"
        className="max-w-sm"
        finalFocus={finalFocus}
      >
        <DialogHeader>
          <DialogTitle>Deactivate {person.fullName}?</DialogTitle>
          <DialogDescription>
            Shifts {name} already has stay on the schedule. They are marked
            &ldquo;Reassign or delete&rdquo;, and you decide what to do with
            each one. You can&apos;t give {name} new shifts until you reactivate
            them.
          </DialogDescription>
        </DialogHeader>
        {error && <FormError message={error} />}
        <DialogFooter>
          <Button
            variant="secondary"
            disabled={isBusy}
            focusableWhenDisabled
            onClick={close}
          >
            Keep {name}
          </Button>
          <Button
            disabled={isBusy}
            focusableWhenDisabled
            onClick={() =>
              send(
                () =>
                  setEmployeeActive({ employeeId: person.id, isActive: false }),
                `${name} is deactivated.`,
                onClose,
              )
            }
          >
            {isBusy ? "Deactivating…" : "Deactivate"}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
