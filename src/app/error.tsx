"use client";

import { useEffect, useTransition } from "react";
import { Button } from "@/components/ui/button";
import { EmptyState } from "@/components/ui/empty-state";

type ErrorPageProps = {
  error: unknown;
  /** Asks the server for the page again. */
  retry: () => void;
};

/**
 * Shown when a page or the frame around it breaks, for example because the
 * database is not answering. It sits above the `(app)` layout, because an
 * error page inside that folder would not catch the layout's own errors.
 */
export default function ErrorPage({ error, retry }: ErrorPageProps) {
  const [isRetrying, startRetry] = useTransition();

  // For whoever looks into it. In production the message says nothing private:
  // Next.js replaces it with a code that matches the full error in the logs.
  useEffect(() => console.error(error), [error]);

  return (
    <main className="mx-auto flex w-full max-w-xl flex-1 flex-col justify-center gap-6 px-4 py-8">
      <h1 className="text-center text-greeting text-balance text-ink">
        Jambo couldn&apos;t load this page
      </h1>
      <EmptyState
        className="rounded-card border bg-surface shadow-card"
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
    </main>
  );
}
