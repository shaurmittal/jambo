"use client";

import { useLayoutEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { Field } from "@/components/ui/field";
import { Input } from "@/components/ui/input";
import {
  Popover,
  PopoverContent,
  PopoverTitle,
  PopoverTrigger,
} from "@/components/ui/popover";
import type { SkipReason } from "@/lib/domain/recommendation-enums";
import { SKIP_NOTE_MAX_LENGTH } from "../schema";

/** In the order they are shown. */
const reasons: { value: SkipReason; label: string }[] = [
  { value: "not_now", label: "Not now" },
  { value: "disagree_with_numbers", label: "I disagree with the numbers" },
  { value: "already_handled", label: "Already handled" },
  { value: "other", label: "Other" },
];

type SkipPopoverProps = {
  /** The name of the button that opens it: "Skip: Reorder Nike Air Max 90". */
  label: string;
  isSkipping: boolean;
  isBusy: boolean;
  size: "md" | "sm";
  className?: string;
  onSkip: (answer: { reason?: SkipReason; note?: string }) => void;
};

/**
 * The Skip button, and the small panel that asks why. The answer is optional:
 * two presses skip a suggestion without one.
 */
export function SkipPopover({
  label,
  isSkipping,
  isBusy,
  size,
  className,
  onSkip,
}: SkipPopoverProps) {
  const [isOpen, setIsOpen] = useState(false);
  const [reason, setReason] = useState<SkipReason | null>(null);
  const [note, setNote] = useState("");
  // A page that was left must not come back with this open.
  useLayoutEffect(() => () => setIsOpen(false), []);

  function skip() {
    setIsOpen(false);
    const words = note.trim();
    onSkip({
      ...(reason && { reason }),
      ...(reason === "other" && words && { note: words }),
    });
  }

  return (
    <Popover open={isOpen} onOpenChange={setIsOpen}>
      <PopoverTrigger
        render={
          <Button
            variant="secondary"
            size={size}
            className={className}
            disabled={isBusy}
            focusableWhenDisabled
            aria-label={label}
          />
        }
      >
        {isSkipping ? "Skipping…" : "Skip"}
      </PopoverTrigger>
      <PopoverContent align="end" className="w-80">
        <PopoverTitle className="text-body font-semibold">
          Why skip? <span className="font-normal">(optional)</span>
        </PopoverTitle>
        <form
          className="flex flex-col gap-3"
          onSubmit={(event) => {
            event.preventDefault();
            skip();
          }}
        >
          <div
            role="group"
            aria-label="Reason"
            className="flex flex-wrap gap-2"
          >
            {reasons.map(({ value, label: words }) => (
              <button
                key={value}
                type="button"
                aria-pressed={reason === value}
                // A second press takes the answer back.
                onClick={() => setReason(reason === value ? null : value)}
                className="rounded-full border border-border-strong bg-surface px-3 py-1.5 text-chip text-ink transition-[background-color,border-color,color] duration-150 ease-out hover:bg-surface-inset aria-pressed:border-ink aria-pressed:bg-ink aria-pressed:text-surface"
              >
                {words}
              </button>
            ))}
          </div>
          {reason === "other" && (
            <Field label="In your words">
              {(field) => (
                <Input
                  {...field}
                  value={note}
                  maxLength={SKIP_NOTE_MAX_LENGTH}
                  onChange={({ target }) => setNote(target.value)}
                />
              )}
            </Field>
          )}
          <Button type="submit" size="sm" className="self-end">
            Skip
          </Button>
        </form>
      </PopoverContent>
    </Popover>
  );
}
