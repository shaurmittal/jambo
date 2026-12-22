import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const chipVariants = cva(
  "inline-flex w-fit shrink-0 items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-chip whitespace-nowrap",
  {
    variants: {
      variant: {
        success: "border-transparent bg-success-tint text-success-ink",
        warning: "border-transparent bg-mustard-tint text-mustard-ink",
        danger: "border-transparent bg-danger-tint text-danger-ink",
        lilac: "border-transparent bg-lilac-tint text-lilac-ink",
        brown: "border-transparent bg-brand-tint text-brand-ink",
        neutral: "border-border bg-surface-inset text-ink-muted",
      },
    },
    defaultVariants: {
      variant: "neutral",
    },
  },
);

type ChipVariant = NonNullable<VariantProps<typeof chipVariants>["variant"]>;

const dotColors: Record<ChipVariant, string> = {
  success: "bg-success",
  warning: "bg-mustard",
  danger: "bg-danger",
  // Plain lilac is too close to its own tint to see at this size.
  lilac: "bg-lilac-ink",
  brown: "bg-brand",
  neutral: "bg-border-strong",
};

type ChipProps = React.ComponentProps<"span"> & {
  variant?: ChipVariant;
  /** A small dot before the text, in the variant's strong color. */
  dot?: boolean;
  /** An icon before the text, drawn at 14px. Decorative: the text must say it too. */
  icon?: React.ReactNode;
};

/** A small rounded status label, such as "+8% vs last Tue". */
function Chip({
  variant = "neutral",
  dot = false,
  icon,
  className,
  children,
  ...props
}: ChipProps) {
  return (
    <span
      data-slot="chip"
      className={cn(chipVariants({ variant }), className)}
      {...props}
    >
      {dot && (
        <span
          aria-hidden="true"
          className={cn("size-1.5 shrink-0 rounded-full", dotColors[variant])}
        />
      )}
      {icon && (
        <span aria-hidden="true" className="shrink-0 [&_svg]:size-3.5">
          {icon}
        </span>
      )}
      {children}
    </span>
  );
}

export { Chip, chipVariants };
