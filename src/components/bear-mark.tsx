import Image from "next/image";

type BearMarkProps = {
  /** Width and height in pixels. */
  size?: number;
  /**
   * What a screen reader says. Leave it out when the bear sits next to text
   * that already says the same thing (for example the "jambo" wordmark).
   */
  label?: string;
  className?: string;
};

/**
 * The Jambo bear logo. It draws `public/brand/jambo-bear.svg`, so swapping
 * that file for the final art updates every bear in the app.
 */
export function BearMark({ size = 24, label = "", className }: BearMarkProps) {
  return (
    <Image
      src="/brand/jambo-bear.svg"
      alt={label}
      width={size}
      height={size}
      // An SVG is already as small and sharp as it gets, so skip Next's
      // image resizing.
      unoptimized
      className={className}
    />
  );
}
