import { cn } from "@/lib/utils";

/**
 * A plain sandal with two straps, for a product that has no photo. It is
 * decoration: the name of the style is always written next to it.
 */
export function SandalIllustration({ className }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 120 72"
      aria-hidden
      fill="none"
      stroke="var(--brand)"
      strokeWidth={2}
      strokeLinecap="round"
      strokeLinejoin="round"
      className={cn("h-auto w-full", className)}
    >
      {/* The back strap */}
      <path
        d="M44 45c-1-12 3-22 11-27l12 5c-3 7-4 14-3 22Z"
        fill="var(--brand-tint)"
      />
      {/* The front strap */}
      <path
        d="M74 45c0-9 4-17 11-21l13 7c-3 4-4.5 9-4 14Z"
        fill="var(--brand-tint)"
      />
      {/* The buckles */}
      <path d="M51 27h7v7h-7ZM81 33h7v6h-7Z" fill="var(--surface)" />
      {/* The footbed, with its raised heel */}
      <path
        d="M8 46c0-5 4-8 9-7 8 1.5 15 6 27 6h62c4 0 7 2 7 5v3H10c-1.5 0-2-3-2-7Z"
        fill="var(--surface)"
      />
      {/* The sole */}
      <path d="M9 53h104c0 6-3 9-8 9H17c-5 0-8-3-8-9Z" fill="var(--surface)" />
      <path d="M20 57.5h16" strokeWidth={3.5} />
    </svg>
  );
}
