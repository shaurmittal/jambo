import { cn } from "@/lib/utils";

/**
 * A plain sneaker, for a product that has no photo. It is decoration: the name
 * of the style is always written next to it.
 */
export function SneakerIllustration({ className }: { className?: string }) {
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
      {/* The upper */}
      <path
        d="M10 50V22c0-4 3-6.5 6.5-5.5 5 1.5 10 2.5 15 1.5 3.5-.7 6-3 8.5-6l3-3.5c1.5-1.7 4-1.8 5.6-.2L67 27c5.5 5.4 12.5 8.3 20 9.8l9 1.8C105 40.4 111 44 111 50Z"
        fill="var(--surface)"
      />
      {/* The heel, the toe and the panel in the middle */}
      <path d="M10 34c8 0 14 5 15 16" />
      <path d="M91 37.6c-5 2.4-8 7-8.5 12.4" />
      <path
        d="M36 50c2-10 9-16.5 19-18.5l8.5-1.6c8 7.5 15 10.6 24 12.6-2.5 2-4.2 4.6-4.9 7.5Z"
        fill="var(--brand-tint)"
      />
      {/* The laces */}
      <path d="m47 16-7 5M53 21.5l-7 5M59 27l-7 5" />
      {/* The sole, with a window in the heel */}
      <path
        d="M8 50h104c0 7-3 11-9 11H16c-5.5 0-8-4-8-11Z"
        fill="var(--surface)"
      />
      <path d="M20 55.5h18" stroke="var(--brand)" strokeWidth={3.5} />
      <path d="M48 55.5h54" strokeWidth={1.5} />
    </svg>
  );
}
