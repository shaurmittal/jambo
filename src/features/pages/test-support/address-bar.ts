import { useMemo, useSyncExternalStore } from "react";

const listeners = new Set<() => void>();
const replaceState = window.history.replaceState.bind(window.history);

/** Next.js does the same: what reads the address follows `replaceState`. */
window.history.replaceState = (...args) => {
  replaceState(...args);
  for (const listener of listeners) listener();
};

/** Stands in for Next's `useSearchParams` in a component test. */
export function useSearchParams(): URLSearchParams {
  const search = useSyncExternalStore(
    (listener) => {
      listeners.add(listener);
      return () => listeners.delete(listener);
    },
    () => window.location.search,
  );
  return useMemo(() => new URLSearchParams(search), [search]);
}
