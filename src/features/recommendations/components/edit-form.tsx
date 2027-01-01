import type { ReactNode, SubmitEventHandler } from "react";
import { Button } from "@/components/ui/button";
import { DialogFooter } from "@/components/ui/dialog";
import { FormError } from "@/components/ui/form-error";

/** What the form of each kind is given. */
export type EditFormProps<Payload> = {
  /** As Jambo suggested it. */
  payload: Payload;
  currency: string;
  /** Why the server said no, or `null`. */
  error: string | null;
  isApproving: boolean;
  onChange: () => void;
  onCancel: () => void;
  /** `undefined` when nothing was changed: then it is a plain approval. */
  onApprove: (payload: Payload | undefined) => void;
};

type EditFormFrameProps = Pick<
  EditFormProps<unknown>,
  "error" | "isApproving" | "onChange" | "onCancel"
> & {
  isChanged: boolean;
  /** Something is typed that cannot be approved. */
  isBlocked: boolean;
  /** The id of the text that says what. */
  blockedBy?: string;
  onSubmit: () => void;
  children: ReactNode;
};

/** The part every form has in common: the error and the two buttons. */
export function EditFormFrame({
  error,
  isApproving,
  isChanged,
  isBlocked,
  blockedBy,
  onChange,
  onCancel,
  onSubmit,
  children,
}: EditFormFrameProps) {
  const submit: SubmitEventHandler = (event) => {
    event.preventDefault();
    if (!isApproving && !isBlocked) onSubmit();
  };
  return (
    <form noValidate onSubmit={submit} className="flex flex-col gap-5">
      {/* While it is being sent, nothing here can be changed. */}
      <div
        inert={isApproving}
        onChange={onChange}
        className="flex flex-col gap-4"
      >
        {children}
        {error && <FormError message={error} />}
      </div>
      <DialogFooter>
        <Button
          variant="secondary"
          disabled={isApproving}
          focusableWhenDisabled
          onClick={onCancel}
        >
          Cancel
        </Button>
        {/* Still reachable while it is off, so that a screen reader can read
            why. */}
        <Button
          type="submit"
          disabled={isBlocked || isApproving}
          focusableWhenDisabled
          aria-describedby={isBlocked ? blockedBy : undefined}
        >
          {isApproving
            ? "Approving…"
            : isChanged
              ? "Approve with changes"
              : "Approve"}
        </Button>
      </DialogFooter>
    </form>
  );
}

/** A line of totals that follows what is typed, and is read out when it does. */
export function LiveTotals({ children }: { children: ReactNode }) {
  return (
    <div
      role="status"
      className="flex flex-col gap-1 rounded-panel border bg-surface-inset px-4 py-3 tabular-nums"
    >
      {children}
    </div>
  );
}
