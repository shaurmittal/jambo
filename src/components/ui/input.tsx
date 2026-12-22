import * as React from "react";
import { cn } from "@/lib/utils";

/**
 * A single-line text field. Always give it a `<Label>`.
 *
 * When the value is wrong, set `aria-invalid` and point `aria-describedby` at
 * the text that explains it. The red border alone is not enough.
 *
 * This is the browser's own input. shadcn wraps it in Base UI's, which only
 * adds something inside a Base UI `Field`, and complains when `defaultValue`
 * changes, which is how a form keeps what was typed after a Server Action.
 */
function Input({ className, ...props }: React.ComponentProps<"input">) {
  return (
    <input
      data-slot="input"
      className={cn(
        "h-10 w-full min-w-0 rounded-control border border-border-strong bg-surface px-3 text-body text-ink transition-[border-color] duration-150 ease-out placeholder:text-ink-subtle",
        "aria-invalid:border-danger",
        "disabled:cursor-not-allowed disabled:border-border disabled:bg-surface-inset disabled:text-ink-muted",
        className,
      )}
      {...props}
    />
  );
}

export { Input };
