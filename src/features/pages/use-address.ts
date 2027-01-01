"use client";

import { useSearchParams } from "next/navigation";
import { startTransition, useOptimistic } from "react";

type Params = { get(name: string): string | null };

/**
 * The choices a page keeps in its address, such as a filter, a search and which
 * side sheet is open. A reload and a shared link then show the same thing.
 *
 * For choices the browser can carry out by itself, from rows it already has. The
 * address follows each key press without a visit to the server. A choice that
 * needs new rows uses the router instead (see `PeriodControl` on Today).
 *
 * The choice shows at once, and the address is the one place it is kept: a link
 * to this page with other choices is followed even while the page is open.
 *
 * `read` and `hrefOf` are pure functions from the page's file in
 * `src/lib/domain/`.
 */
export function useAddress<Choices extends object>(
  read: (params: Params) => Choices,
  hrefOf: (choices: Choices) => string,
): [Choices, (change: Partial<Choices>) => void] {
  const [shown, setShown] = useOptimistic(
    read(useSearchParams()),
    (current, change: Partial<Choices>) => ({ ...current, ...change }),
  );

  function choose(change: Partial<Choices>) {
    startTransition(() => {
      setShown(change);
      // From the address as it is this moment, so that two quick choices do not
      // undo each other. Replace, so that Back leaves the page.
      const now = read(new URLSearchParams(window.location.search));
      window.history.replaceState(null, "", hrefOf({ ...now, ...change }));
    });
  }

  return [shown, choose];
}
