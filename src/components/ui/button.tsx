import { Button as ButtonPrimitive } from "@base-ui/react/button";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

/**
 * The button's classes on their own, for a link that should look like a
 * button: `<Link className={buttonVariants({ variant: "secondary" })}>`.
 */
const buttonVariants = cva(
  [
    "inline-flex shrink-0 items-center justify-center gap-2 rounded-control border border-transparent text-body font-medium whitespace-nowrap select-none",
    "transition-[background-color,border-color,color,translate] duration-150 ease-out",
    // A small press movement. Skipped on buttons that open something, because
    // the popover would jump with them.
    "active:not-aria-[haspopup]:translate-y-px",
    "data-disabled:pointer-events-none data-disabled:border-border data-disabled:bg-surface-inset data-disabled:text-ink-muted",
    "[&_svg]:pointer-events-none [&_svg]:shrink-0 [&_svg:not([class*='size-'])]:size-4",
  ],
  {
    variants: {
      variant: {
        primary: "bg-ink text-surface hover:bg-ink/90",
        secondary:
          "border-border-strong bg-surface text-ink hover:bg-surface-inset aria-expanded:bg-surface-inset",
        ghost:
          "text-ink hover:bg-surface-inset aria-expanded:bg-surface-inset data-disabled:border-transparent data-disabled:bg-transparent",
      },
      size: {
        md: "h-10 px-4",
        sm: "h-8 px-3",
        icon: "size-10 [&_svg:not([class*='size-'])]:size-5",
        "icon-sm": "size-8",
      },
    },
    defaultVariants: {
      variant: "primary",
      size: "md",
    },
  },
);

/**
 * Jambo's button. An icon-only button (`size="icon"` or `"icon-sm"`) needs an
 * `aria-label`, because a screen reader has no text to read.
 */
function Button({
  className,
  variant = "primary",
  size = "md",
  ...props
}: ButtonPrimitive.Props & VariantProps<typeof buttonVariants>) {
  return (
    <ButtonPrimitive
      data-slot="button"
      className={cn(buttonVariants({ variant, size, className }))}
      {...props}
    />
  );
}

export { Button, buttonVariants };
