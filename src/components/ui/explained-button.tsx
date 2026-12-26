"use client";

import { useId, useState, type ComponentProps } from "react";
import { Button } from "@/components/ui/button";
import {
  Popover,
  PopoverContent,
  PopoverTitle,
  PopoverTrigger,
} from "@/components/ui/popover";
import { cn } from "@/lib/utils";

/** Why the button is off. `reason` is a whole sentence. */
type WhyOff = { title: string; reason: string };

type ExplainedButtonProps = Omit<ComponentProps<typeof Button>, "render"> & {
  /** `null` while the button works. */
  whyOff: WhyOff | null;
};

/**
 * A button that says why when it is off.
 *
 * A normal disabled button cannot be reached with the keyboard and ignores a
 * tap, so nobody finds out what is missing. This one stays reachable. While it
 * is off, hovering, focusing or tapping it opens the reason, pressing it does
 * nothing else, and a screen reader hears "unavailable" with the reason.
 *
 * It is the same element on and off, so the keyboard stays on it when it
 * switches.
 */
function ExplainedButton({
  whyOff,
  onClick,
  className,
  children,
  "aria-haspopup": hasPopup,
  ref,
  ...props
}: ExplainedButtonProps) {
  const [isOpen, setIsOpen] = useState(false);
  const reasonId = useId();
  const isOff = whyOff !== null;

  return (
    <>
      <Popover
        open={isOff && isOpen}
        onOpenChange={(nextOpen) => setIsOpen(isOff && nextOpen)}
      >
        <PopoverTrigger
          ref={ref}
          openOnHover={isOff}
          delay={150}
          closeDelay={100}
          render={
            <Button
              {...props}
              className={cn(
                // The look of every button that is off.
                isOff &&
                  "cursor-default border-border bg-surface-inset text-ink-muted hover:bg-surface-inset",
                className,
              )}
            />
          }
          // Only for the keyboard. A mouse press or a tap also gives focus, and
          // opening here would make the press that follows close it again.
          onFocus={(event) => {
            if (event.currentTarget.matches(":focus-visible")) {
              setIsOpen(isOff);
            }
          }}
          {...(isOff
            ? { "aria-disabled": true, "aria-describedby": reasonId }
            : {
                onClick,
                // There is no panel to open while the button works.
                "aria-haspopup": hasPopup,
                "aria-expanded": undefined,
              })}
        >
          {children}
        </PopoverTrigger>
        {/* The keyboard stays on the button, so Tab goes on to the next one. */}
        <PopoverContent initialFocus={false} finalFocus={false}>
          <PopoverTitle className="text-small font-semibold">
            {whyOff?.title}
          </PopoverTitle>
          <p className="text-small">{whyOff?.reason}</p>
        </PopoverContent>
      </Popover>
      {isOff && (
        <span id={reasonId} className="sr-only">
          {whyOff.reason}
        </span>
      )}
    </>
  );
}

export { ExplainedButton, type WhyOff };
