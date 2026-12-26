"use client";

import { Radio } from "@base-ui/react/radio";
import { RadioGroup } from "@base-ui/react/radio-group";
import { CheckIcon } from "lucide-react";
import type * as React from "react";
import { cn } from "@/lib/utils";

type SwatchPickerProps<Value extends string> = {
  options: readonly {
    value: Value;
    /** The color's name. It is always shown: color alone is never enough. */
    label: string;
    /** What the color looks like. Decorative. */
    swatch: React.ReactNode;
  }[];
  value: Value;
  onValueChange: (value: Value) => void;
  /** The id of the text that says what is being chosen. */
  "aria-labelledby": string;
  className?: string;
};

/**
 * Choosing one color by its name, with a sample next to it.
 *
 * Like `SegmentedControl`, it is a group of radio buttons: Tab reaches it once
 * and the arrow keys change the choice.
 */
function SwatchPicker<Value extends string>({
  options,
  onValueChange,
  className,
  ...props
}: SwatchPickerProps<Value>) {
  return (
    <RadioGroup
      data-slot="swatch-picker"
      onValueChange={(next) => onValueChange(next)}
      className={cn("grid grid-cols-2 gap-2", className)}
      {...props}
    >
      {options.map(({ value, label, swatch }) => (
        <Radio.Root
          key={value}
          value={value}
          className="flex h-11 cursor-default items-center gap-2 rounded-control border border-border-strong bg-surface px-2.5 text-body text-ink transition-[background-color,border-color] duration-150 ease-out select-none hover:bg-surface-inset data-checked:border-ink data-checked:bg-surface-inset data-checked:font-medium"
        >
          <span aria-hidden className="shrink-0">
            {swatch}
          </span>
          {label}
          <Radio.Indicator className="ml-auto">
            <CheckIcon aria-hidden className="size-4" />
          </Radio.Indicator>
        </Radio.Root>
      ))}
    </RadioGroup>
  );
}

export { SwatchPicker };
