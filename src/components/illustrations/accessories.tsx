import { cn } from "@/lib/utils";

type IllustrationProps = { className?: string };

const line = {
  "aria-hidden": true,
  fill: "none",
  stroke: "var(--brand)",
  strokeWidth: 2,
  strokeLinecap: "round",
  strokeLinejoin: "round",
} as const;

/**
 * A sock with a striped cuff. Like the shoes, it stands in for a photo and is
 * decoration: the name of the style is always written next to it.
 */
export function SockIllustration({ className }: IllustrationProps) {
  return (
    <svg
      viewBox="0 0 84 92"
      {...line}
      className={cn("h-auto w-full", className)}
    >
      {/* The leg and the foot */}
      <path
        d="M28 22h27v26c0 3 1 5 3.5 7L73 66c5 4 6 10 2.5 15s-10 6-15.5 3L36 70.5C30 67 28 62 28 56Z"
        fill="var(--surface)"
      />
      {/* The heel and the toe */}
      <path
        d="M28 49c8 0 13 6 12 13.5L36.5 70.5C30 67 28 62 28 56Z"
        fill="var(--brand-tint)"
      />
      <path d="M67 61.5c-6 3-9.5 9.5-9 20.5" />
      {/* The cuff */}
      <path
        d="M26 8c0-1.7 1.3-3 3-3h25c1.7 0 3 1.3 3 3v11c0 1.7-1.3 3-3 3H29c-1.7 0-3-1.3-3-3Z"
        fill="var(--brand-tint)"
      />
      <path d="M26 13.5h31" />
    </svg>
  );
}

/** A box with a lid, for shoe care and anything else that is not worn. */
export function BoxIllustration({ className }: IllustrationProps) {
  return (
    <svg
      viewBox="0 0 104 76"
      {...line}
      className={cn("h-auto w-full", className)}
    >
      <path
        d="M14 28h76v36c0 3.3-2.7 6-6 6H20c-3.3 0-6-2.7-6-6Z"
        fill="var(--surface)"
      />
      <path
        d="M12 10c.5-2.4 2.6-4 5-4h70c2.4 0 4.5 1.6 5 4l3 14c.4 2-1 4-3 4H12c-2 0-3.4-2-3-4Z"
        fill="var(--brand-tint)"
      />
      {/* The label on the side */}
      <path
        d="M36 41h32c1.7 0 3 1.3 3 3v9c0 1.7-1.3 3-3 3H36c-1.7 0-3-1.3-3-3v-9c0-1.7 1.3-3 3-3Z"
        fill="var(--surface)"
      />
      <path d="M41 48.5h22" />
    </svg>
  );
}
