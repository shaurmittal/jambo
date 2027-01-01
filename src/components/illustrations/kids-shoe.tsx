import { cn } from "@/lib/utils";

/**
 * A plain kids' shoe: short, round at the toe, with two straps in place of
 * laces. For a product that has no photo. It is decoration: the name of the
 * style is always written next to it.
 */
export function KidsShoeIllustration({ className }: { className?: string }) {
  return (
    <svg
      viewBox="10 8 100 57"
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
        d="M20 50V20c0-4 3-6 6.5-5 6 2 12 2 18-1 3-1.5 6-1 8 1.5l7 8.5c4 4.5 9 6 16 6.5 14 1 24 7 24 19.5Z"
        fill="var(--surface)"
      />
      {/* The heel and the toe cap */}
      <path d="M20 31c7 1 12 7 12 19" />
      <path d="M84 31.5c-5 4-7.5 10-7.5 18.5" />
      {/* The two straps */}
      <path
        d="M38 30.5 54 18l6.5 7.5L46 38c-3 2.5-7 2-9-.5s-1.5-5 1-7Z"
        fill="var(--brand-tint)"
      />
      <path
        d="M47 41.5 62 28.5c3 1.5 6 2.3 10 2.7L55.5 47c-2.5 2.3-6.5 2-8.5-.3s-1.8-3.7 0-5.2Z"
        fill="var(--brand-tint)"
      />
      {/* The sole */}
      <path
        d="M17 50h85c0 7-3 11-9 11H25c-5.5 0-8-4-8-11Z"
        fill="var(--surface)"
      />
      <path d="M28 55.5h14" strokeWidth={3.5} />
      <path d="M52 55.5h40" strokeWidth={1.5} />
    </svg>
  );
}
