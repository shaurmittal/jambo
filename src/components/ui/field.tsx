import { useId, type ReactNode } from "react";
import { Label } from "@/components/ui/label";

type FieldAttributes = {
  id: string;
  "aria-invalid": true | undefined;
  "aria-describedby": string | undefined;
};

/**
 * A label, a control, and what there is to say about it: a hint, or in its
 * place what is wrong. Spread the attributes it gives on the control.
 */
function Field({
  label,
  hint,
  error,
  children,
}: {
  label: string;
  hint?: ReactNode;
  error?: string;
  children: (attributes: FieldAttributes) => ReactNode;
}) {
  const id = useId();
  const message = error ?? hint;
  return (
    <div className="flex min-w-0 flex-col gap-1.5">
      <Label htmlFor={id}>{label}</Label>
      {children({
        id,
        "aria-invalid": error ? true : undefined,
        "aria-describedby": message ? `${id}-message` : undefined,
      })}
      {/* Always there, so that a screen reader says a new message. */}
      <p
        id={`${id}-message`}
        aria-live="polite"
        className={
          error
            ? "text-small text-danger empty:hidden"
            : "text-small text-ink-muted empty:hidden"
        }
      >
        {message}
      </p>
    </div>
  );
}

export { Field };
