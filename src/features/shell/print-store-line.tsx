import type { ShellStore } from "./types";

/**
 * The first line on paper, in place of the top bar: whose page this is, and
 * that its numbers are demo data when they are. It never shows on screen.
 */
export function PrintStoreLine({
  store,
}: {
  store: Pick<ShellStore, "name" | "isDemo">;
}) {
  return (
    <div className="mb-1 hidden items-center justify-between gap-6 text-small text-ink print:flex">
      <p className="font-semibold">{store.name}</p>
      {store.isDemo && (
        <p className="shrink-0 rounded-full border border-ink px-2.5 text-caption font-semibold">
          Demo data
        </p>
      )}
    </div>
  );
}
