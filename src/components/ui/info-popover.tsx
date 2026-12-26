"use client";

import { useState, type ReactElement, type ReactNode } from "react";
import {
  Popover,
  PopoverContent,
  PopoverTitle,
  PopoverTrigger,
} from "@/components/ui/popover";

type InfoPopoverProps = {
  /**
   * The button that shows the details: `<button type="button" />`. Its name has
   * to say the main point by itself, because the details are extra.
   */
  trigger: ReactElement;
  /** What is inside the button. */
  children: ReactNode;
  title: string;
  /** Text only. Nothing in here can be pressed. */
  content: ReactNode;
  className?: string;
};

/**
 * A small panel with more detail about the thing it hangs from. It opens on
 * hover, on keyboard focus and on a tap.
 *
 * It is a popover and not a tooltip, because a tooltip never opens on a phone.
 */
function InfoPopover({
  trigger,
  children,
  title,
  content,
  className,
}: InfoPopoverProps) {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <Popover open={isOpen} onOpenChange={setIsOpen}>
      <PopoverTrigger
        openOnHover
        delay={150}
        closeDelay={100}
        render={trigger}
        // Only for the keyboard. A mouse press or a tap also gives focus, and
        // opening here would make the press that follows close it again.
        onFocus={(event) => {
          if (event.currentTarget.matches(":focus-visible")) setIsOpen(true);
        }}
      >
        {children}
      </PopoverTrigger>
      {/* The keyboard stays on the button, so Tab goes on to the next thing. */}
      <PopoverContent
        initialFocus={false}
        finalFocus={false}
        className={className}
      >
        <PopoverTitle className="text-small font-semibold">
          {title}
        </PopoverTitle>
        {content}
      </PopoverContent>
    </Popover>
  );
}

export { InfoPopover };
