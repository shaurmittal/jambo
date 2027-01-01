import { PlaceholderBar } from "@/features/shell/placeholder-bar";

/** The shape of the page while it loads, so nothing jumps when it arrives. */
export function AskSkeleton() {
  return (
    <div
      role="status"
      className="mx-auto flex min-h-[calc(100svh-5.5rem)] max-w-3xl flex-col items-center justify-center gap-6 md:min-h-[calc(100svh-7.5rem)]"
    >
      <span className="sr-only">Loading Ask Jambo</span>
      <PlaceholderBar className="size-34 rounded-full" />
      <PlaceholderBar className="h-9 w-96 max-w-full" />
      <div aria-hidden className="h-42 w-full rounded-card border bg-surface" />
      <PlaceholderBar className="h-10 w-full max-w-xl" />
    </div>
  );
}
