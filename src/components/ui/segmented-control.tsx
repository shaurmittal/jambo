"use client";

import { Radio } from "@base-ui/react/radio";
import { RadioGroup } from "@base-ui/react/radio-group";
import { cn } from "@/lib/utils";

type SegmentedControlProps = {
  options: { value: string; label: string }[];
  value: string;
  onValueChange: (value: string) => void;
  /** What is being chosen, for screen readers. For example "Time range". */
  "aria-label": string;
  className?: string;
};

/**
 * A row of choices where exactly one is on, such as Today / Week / Month.
 *
 * To the browser it is a group of radio buttons: Tab reaches it once, the
 * arrow keys change the choice, and a screen reader says which one is on.
 */
function SegmentedControl({
  options,
  value,
  onValueChange,
  "aria-label": ariaLabel,
  className,
}: SegmentedControlProps) {
  return (
    <RadioGroup
      data-slot="segmented-control"
      aria-label={ariaLabel}
      value={value}
      onValueChange={(next) => onValueChange(next)}
      className={cn(
        "inline-flex h-10 w-fit items-center rounded-control border bg-surface-inset p-0.75",
        className,
      )}
    >
      {options.map((option) => (
        <Radio.Root
          key={option.value}
          value={option.value}
          className="inline-flex h-full flex-1 cursor-default items-center justify-center rounded-sm border border-transparent px-4 text-body font-medium whitespace-nowrap text-ink-muted transition-[background-color,border-color,color,box-shadow] duration-150 ease-out select-none hover:text-ink data-checked:border-border data-checked:bg-surface data-checked:text-ink data-checked:shadow-card"
        >
          {option.label}
        </Radio.Root>
      ))}
    </RadioGroup>
  );
}

export { SegmentedControl };
