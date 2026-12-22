import { CircleAlertIcon } from "lucide-react";

/**
 * Why a form did not work, next to the control it is about. `role="alert"`
 * makes a screen reader say it as soon as it appears.
 */
export function FormError({ id, message }: { id?: string; message: string }) {
  return (
    <p
      id={id}
      role="alert"
      className="flex items-start gap-1.5 text-small text-danger"
    >
      <CircleAlertIcon aria-hidden className="mt-0.5 size-4 shrink-0" />
      {message}
    </p>
  );
}
