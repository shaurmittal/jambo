import * as React from "react";
import { cn } from "@/lib/utils";

/** The name of a form field. `htmlFor` must match the field's `id`. */
function Label({ className, ...props }: React.ComponentProps<"label">) {
  return (
    <label
      data-slot="label"
      className={cn("text-small font-medium text-ink select-none", className)}
      {...props}
    />
  );
}

export { Label };
