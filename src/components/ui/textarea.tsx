import * as React from "react";
import { cn } from "@/lib/utils";

/**
 * A text field with room for a few lines. It works like `Input`: give it a
 * `<Label>`, and explain a wrong value in words.
 */
function Textarea({ className, ...props }: React.ComponentProps<"textarea">) {
  return (
    <textarea
      data-slot="textarea"
      className={cn(
        "min-h-16 w-full min-w-0 rounded-control border border-border-strong bg-surface px-3 py-2 text-body text-ink transition-[border-color] duration-150 ease-out placeholder:text-ink-subtle",
        "aria-invalid:border-danger",
        "disabled:cursor-not-allowed disabled:border-border disabled:bg-surface-inset disabled:text-ink-muted",
        className,
      )}
      {...props}
    />
  );
}

export { Textarea };
