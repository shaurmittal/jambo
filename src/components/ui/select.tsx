import { ChevronDownIcon } from "lucide-react";
import * as React from "react";
import { cn } from "@/lib/utils";

/**
 * A list to pick one thing from. Always give it a `<Label>`.
 *
 * This is the browser's own select, dressed like `Input`. Phones open their
 * own wheel or sheet for it, typing "4" jumps to a choice, and it needs no code.
 *
 * When the value is wrong, set `aria-invalid` and point `aria-describedby` at
 * the text that explains it.
 */
function Select({ className, ...props }: React.ComponentProps<"select">) {
  return (
    <div className="relative">
      <select
        data-slot="select"
        className={cn(
          "h-10 w-full min-w-0 appearance-none truncate rounded-control border border-border-strong bg-surface pr-9 pl-3 text-body text-ink transition-[border-color] duration-150 ease-out",
          "aria-invalid:border-danger",
          "disabled:cursor-not-allowed disabled:border-border disabled:bg-surface-inset disabled:text-ink-muted",
          className,
        )}
        {...props}
      />
      <ChevronDownIcon
        aria-hidden
        className="pointer-events-none absolute top-1/2 right-3 size-4 -translate-y-1/2 text-ink-muted"
      />
    </div>
  );
}

export { Select };
