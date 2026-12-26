import { initials } from "@/lib/domain/initials";
import type { EmployeeColor } from "@/lib/domain/schedule-enums";
import { cn } from "@/lib/utils";

/** Written out in full, because Tailwind only finds whole class names. */
const colors: Record<EmployeeColor, string> = {
  brand: "bg-brand-tint text-brand-ink",
  mustard: "bg-mustard-tint text-mustard-ink",
  lilac: "bg-lilac-tint text-lilac-ink",
  success: "bg-success-tint text-success-ink",
};

type InitialCircleProps = {
  name: string;
  color: EmployeeColor;
  className?: string;
};

/**
 * A person's initials in their own color. Always put it next to their name: it
 * is decoration, so a screen reader skips it.
 */
export function InitialCircle({ name, color, className }: InitialCircleProps) {
  return (
    <span
      aria-hidden
      className={cn(
        "flex size-8 shrink-0 items-center justify-center rounded-full text-caption font-medium",
        colors[color],
        className,
      )}
    >
      {initials(name)}
    </span>
  );
}
