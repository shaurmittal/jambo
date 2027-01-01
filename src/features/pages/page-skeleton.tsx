import { PlaceholderBar } from "@/features/shell/placeholder-bar";

/** The shape of a page while its rows load: a title, four cards and a list. */
export function PageSkeleton({ page }: { page: string }) {
  return (
    <div role="status" className="flex flex-col gap-6">
      <span className="sr-only">Loading {page}</span>
      <div aria-hidden className="flex flex-col gap-2">
        <PlaceholderBar className="h-9 w-56" />
        <PlaceholderBar className="h-5 w-80 max-w-full" />
      </div>
      <div
        aria-hidden
        className="grid grid-cols-2 gap-3 sm:gap-4 lg:grid-cols-4"
      >
        {[0, 1, 2, 3].map((card) => (
          <div key={card} className="h-34 rounded-card border bg-surface" />
        ))}
      </div>
      <div aria-hidden className="h-96 rounded-card border bg-surface" />
    </div>
  );
}
