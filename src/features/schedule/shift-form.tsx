"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useId, useRef, useState } from "react";
import { useForm, useWatch } from "react-hook-form";
import { Button } from "@/components/ui/button";
import { DialogFooter } from "@/components/ui/dialog";
import { FormError } from "@/components/ui/form-error";
import type { TeamMember } from "@/lib/domain/schedule-types";
import type { WeekViewInput } from "@/lib/domain/schedule-view";
import { checkShiftInWeek } from "@/lib/domain/shift-edit";
import { shiftDay } from "@/lib/domain/shifts";
import { DeleteShiftButton } from "./delete-shift-button";
import {
  shiftFormSchema,
  type ShiftActionResult,
  type ShiftFormInput,
  type ShiftFormOutput,
} from "./schema";
import {
  initialFields,
  typedShift,
  usualBreak,
  type ShiftFormFields,
  type ShiftTarget,
} from "./shift-editing";
import { ShiftFields } from "./shift-fields";
import { ShiftNotices } from "./shift-notices";
import { shiftProblems } from "./shift-text";

type ShiftFormProps = {
  target: ShiftTarget;
  input: WeekViewInput;
  people: readonly TeamMember[];
  onSave: (fields: ShiftFormOutput) => Promise<ShiftActionResult>;
  onDelete: () => Promise<ShiftActionResult>;
  onCancel: () => void;
};

/**
 * The fields of a shift, with what is wrong with it while it is being typed.
 * A successful save closes the dialog from outside. Otherwise the form stays,
 * with everything still in it.
 */
export function ShiftForm({
  target,
  input,
  people,
  onSave,
  onDelete,
  onCancel,
}: ShiftFormProps) {
  const { settings } = input;
  const { timeZone } = settings;
  const id = useId();
  const [busy, setBusy] = useState<"saving" | "deleting" | null>(null);
  const [serverError, setServerError] = useState<string | null>(null);
  // In a saved shift somebody already decided on the break.
  const isBreakTheirs = useRef(target.kind === "edit");
  const form = useForm<ShiftFormInput, unknown, ShiftFormOutput>({
    resolver: zodResolver(shiftFormSchema),
    defaultValues: initialFields(target, input),
    mode: "onChange",
  });

  const fields = useWatch({ control: form.control, compute: allFields });
  const typed = typedShift(target, fields, timeZone);
  const person = people.find(({ id }) => id === typed.employeeId) ?? null;
  const problems = shiftProblems(
    checkShiftInWeek(typed, input),
    person,
    settings,
  );
  const isBlocked = problems.errors.length > 0;

  async function send(
    kind: "saving" | "deleting",
    action: () => Promise<ShiftActionResult>,
  ) {
    setBusy(kind);
    setServerError(null);
    const result = await action();
    // After a yes the dialog is already closing, and "Saving…" stays till then.
    if (result.ok) return;
    setBusy(null);
    setServerError(result.error);
  }

  return (
    <form
      noValidate
      onSubmit={form.handleSubmit((values) => {
        if (busy || isBlocked) return;
        return send("saving", () => onSave(values));
      })}
      className="flex flex-col gap-5"
    >
      {/* While something is being sent, nothing here can be changed. The
          keyboard stays on the button that was pressed. */}
      <div
        inert={busy !== null}
        onChange={() => setServerError(null)}
        className="flex flex-col gap-4"
      >
        <ShiftFields
          form={form}
          people={people.filter(
            // Somebody who left is only there as the one to replace.
            ({ id, isActive }) =>
              isActive ||
              (target.kind === "edit" && id === target.shift.employeeId),
          )}
          weekStart={input.weekStart}
          typed={typed}
          endsNextDay={
            shiftDay({ startsAt: typed.endsAt }, timeZone) !== fields.day
          }
          onTimesChange={() => {
            if (isBreakTheirs.current) return;
            form.setValue(
              "breakMinutes",
              usualBreak(form.getValues(), timeZone),
            );
          }}
          onBreakChange={() => {
            isBreakTheirs.current = true;
          }}
        />
        <ShiftNotices id={`${id}-notices`} problems={problems} />
        {/* After a no the page is up to date again, and the checks above often
            find the same problem. Once is enough. */}
        {serverError && !isBlocked && <FormError message={serverError} />}
      </div>

      <DialogFooter>
        {target.kind === "edit" && (
          <DeleteShiftButton
            shift={target.shift}
            isDeleting={busy === "deleting"}
            isDisabled={busy !== null}
            onDelete={() => send("deleting", onDelete)}
          />
        )}
        <Button variant="secondary" onClick={onCancel}>
          Cancel
        </Button>
        {/* Still reachable while it is off, so that a screen reader can read
            why. */}
        <Button
          type="submit"
          disabled={isBlocked || busy !== null}
          focusableWhenDisabled
          aria-describedby={isBlocked ? `${id}-notices` : undefined}
        >
          {busy === "saving" ? "Saving…" : "Save shift"}
        </Button>
      </DialogFooter>
    </form>
  );
}

/**
 * All the fields as they are now. The type says what is easy to forget: until
 * somebody is chosen, a new shift has no `employeeId`.
 */
function allFields(fields: ShiftFormInput): ShiftFormFields {
  return fields;
}
