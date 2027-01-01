import { cn } from "@/lib/utils";

/**
 * A plain lace-up boot, for a product that has no photo. It is decoration: the
 * name of the style is always written next to it.
 */
export function BootIllustration({ className }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 100 92"
      aria-hidden
      fill="none"
      stroke="var(--brand)"
      strokeWidth={2}
      strokeLinecap="round"
      strokeLinejoin="round"
      className={cn("h-auto w-full", className)}
    >
      {/* The shaft and the foot */}
      <path
        d="M20 12h32l1 24c.3 6 3.5 10 9 12l17 6c7 2.5 11 7 11 15v5H18V58c0-5 2.5-9 2.5-15Z"
        fill="var(--brand-tint)"
      />
      {/* The collar, and the loop to pull it on by */}
      <path
        d="M18 8c0-1.7 1.3-3 3-3h30c1.7 0 3 1.3 3 3v6c0 1.7-1.3 3-3 3H21c-1.7 0-3-1.3-3-3Z"
        fill="var(--surface)"
      />
      <path d="M24 5V2.5h6V5" />
      {/* The heel and the toe cap */}
      <path d="M18 56c10 .5 16 7 16 18" />
      <path d="M78 53.7C70 57 66 64 66 74" />
      {/* The tongue and the laces */}
      <path d="M40 17c-1 12 0 22 4 29 3 5 8 8 15 9" />
      <path d="M41 24h11M41 32h11.5M43 40l11.5-2M47.5 48.5l10-4.5" />
      {/* The sole */}
      <path
        d="M14 74h80v6c0 3-2 5-5 5H46l-4-4h-8v4H19c-3 0-5-2-5-5Z"
        fill="var(--surface)"
      />
    </svg>
  );
}
