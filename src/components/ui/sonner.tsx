"use client";

import { Toaster as Sonner, type ToasterProps } from "sonner";
import {
  CircleCheckIcon,
  InfoIcon,
  Loader2Icon,
  OctagonXIcon,
  TriangleAlertIcon,
  XIcon,
} from "lucide-react";
import { buttonVariants } from "@/components/ui/button";
import { cn } from "@/lib/utils";

/**
 * Where toasts appear. Mount it once, in the root layout, then call
 * `toast("Shift moved", { action: { label: "Undo", onClick } })` from
 * "sonner" anywhere in client code.
 *
 * Screen readers announce each toast by themselves. Alt+T (Option+T on a Mac)
 * moves the keyboard to the newest toast, and the countdown stops while the
 * list is open.
 */
function Toaster(props: ToasterProps) {
  return (
    <Sonner
      theme="light"
      position="bottom-center"
      customAriaLabel="Notifications (Alt+T)"
      // Sonner sets its own font on the list, so "!" is needed to beat it.
      className="font-sans!"
      icons={{
        success: <CircleCheckIcon className="size-5 text-success" />,
        info: <InfoIcon className="size-5 text-ink-muted" />,
        warning: <TriangleAlertIcon className="size-5 text-ink" />,
        error: <OctagonXIcon className="size-5 text-danger" />,
        loading: <Loader2Icon className="size-5 animate-spin text-ink-muted" />,
        close: <XIcon />,
      }}
      toastOptions={{
        // Turns off Sonner's own look, so everything below is ours.
        unstyled: true,
        classNames: {
          toast: cn(
            "flex w-full items-center gap-3 rounded-panel border bg-surface px-4 py-3 text-ink shadow-popover",
            // Toasts waiting behind the front one show only their edge.
            "data-[expanded=false]:data-[front=false]:*:opacity-0",
            // Sonner turns the outline off on toasts. Put our focus ring back.
            "focus-visible:shadow-popover! focus-visible:outline-2! focus-visible:outline-offset-2! focus-visible:outline-ink!",
          ),
          content: "flex min-w-0 flex-1 flex-col gap-0.5",
          title: "text-small font-medium",
          description: "text-small text-ink-muted",
          icon: "shrink-0",
          actionButton: buttonVariants({ variant: "primary", size: "sm" }),
          cancelButton: buttonVariants({ variant: "ghost", size: "sm" }),
          closeButton: cn(
            buttonVariants({ variant: "ghost", size: "icon-sm" }),
            "order-last -mr-1",
          ),
        },
      }}
      {...props}
    />
  );
}

export { Toaster };
