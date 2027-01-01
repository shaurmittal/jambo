"use client";

import { useEffect, useTransition } from "react";
import { Button } from "@/components/ui/button";
import { EmptyState } from "@/components/ui/empty-state";

type TodayErrorProps = {
  error: unknown;
  /** Asks the server for the page again. */
  retry: () => void;
};

/**
 * Shown in place of Today when it cannot be loaded. The top bar and the
 * sidebar stay, so the rest of Jambo is still a click away.
 */
export default function TodayError({ error, retry }: TodayErrorProps) {
  const [isRetrying, startRetry] = useTransition();

  // For whoever looks into it. In production the message says nothing private:
  // Next.js replaces it with a code that matches the full error in the logs.
  useEffect(() => console.error(error), [error]);

  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-greeting text-ink">Today</h1>
      <EmptyState
        className="rounded-card border bg-surface shadow-card"
        title="Jambo couldn't load Today"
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
