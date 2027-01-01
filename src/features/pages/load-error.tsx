"use client";

import { useEffect, useTransition } from "react";
import { Button } from "@/components/ui/button";
import { EmptyState } from "@/components/ui/empty-state";

type LoadErrorProps = {
  /** The page's name, as in the sidebar. */
  page: string;
  error: unknown;
  /** Asks the server for the page again. */
  retry: () => void;
};

/**
 * Shown in place of a page that could not be loaded. Each page's `error.tsx`
 * hands it what Next.js gives. The top bar and the sidebar stay.
 */
export function LoadError({ page, error, retry }: LoadErrorProps) {
  const [isRetrying, startRetry] = useTransition();

  // In production Next.js replaces the message with a code that matches the
  // full error in the logs, so nothing private reaches the browser.
  useEffect(() => console.error(error), [error]);

  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-greeting text-ink">{page}</h1>
      <EmptyState
        className="rounded-card border bg-surface shadow-card"
        title={`Jambo couldn't load ${page}`}
        message="Something went wrong on our side, or your connection dropped. Wait a moment, then try again."
        action={
          <Button
            onClick={() => startRetry(() => retry())}
            disabled={isRetrying}
            focusableWhenDisabled
          >
            {isRetrying ? "Trying again…" : "Try again"}
          </Button>
        }
      />
    </div>
  );
}
