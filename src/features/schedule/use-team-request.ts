"use client";

import { startTransition, useEffect, useRef, useState } from "react";
import { toast } from "sonner";
import { answerOf } from "./answer-of";
import type { TeamActionResult } from "./team-schema";

/**
 * Sends one change to the team at a time, and says how it went.
 *
 * Nothing on the page changes until the server has said yes. Then `success` is
 * shown as a toast and `onSaved` runs, with the new data already on the page.
 * A no is for the caller to show next to the button that was pressed.
 *
 * The answer can come after the owner has gone on to something else. Then
 * `onSaved` does not run, because it would take them away from there, and a no
 * becomes a toast. It is never both: on a phone the toast would cover the
 * buttons.
 */
export function useTeamRequest() {
  const [isBusy, setIsBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  // State only changes with the next drawing of the page. This stops a second
  // press before that, which would add the same person twice.
  const isSending = useRef(false);
  const isOnPage = useRef(false);
  useEffect(() => {
    isOnPage.current = true;
    return () => {
      isOnPage.current = false;
    };
  }, []);

  function send(
    action: () => Promise<TeamActionResult>,
    success: string,
    onSaved?: (id: string) => void,
  ) {
    if (isSending.current) return;
    isSending.current = true;
    setIsBusy(true);
    setError(null);
    startTransition(async () => {
      const result = await answerOf(action);
      isSending.current = false;
      // After an "await" React needs to be told again that this belongs to the
      // same change as the new data.
      startTransition(() => {
        setIsBusy(false);
        if (result.ok) {
          toast.success(success);
          if (isOnPage.current) onSaved?.(result.id);
        } else if (isOnPage.current) {
          setError(result.error);
        } else {
          toast.error(result.error);
        }
      });
    });
  }

  return { isBusy, error, clearError: () => setError(null), send };
}
