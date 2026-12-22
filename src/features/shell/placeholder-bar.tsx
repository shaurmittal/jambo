import { cn } from "@/lib/utils";

/**
 * A plain bar that holds the place of one line of text while it loads. Give it
 * the height and a likely width of the text, so nothing jumps afterwards.
 */
export function PlaceholderBar({ className }: { className: string }) {
  return (
    <span
      aria-hidden
      className={cn("block shrink-0 rounded-full bg-border", className)}
    />
  );
}
