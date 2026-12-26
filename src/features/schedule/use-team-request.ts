"use client";

import { useState } from "react";
import { toast } from "sonner";
import type { TeamActionResult } from "./team-schema";
import { useRequest } from "./use-request";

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
  const request = useRequest();
  const [error, setError] = useState<string | null>(null);

  function send(
    action: () => Promise<TeamActionResult>,
    success: string,
    onSaved?: (id: string) => void,
  ) {
    const isSent = request.send(action, (result, isOnPage) => {
      if (result.ok) {
        toast.success(success);
        if (isOnPage) onSaved?.(result.id);
      } else if (isOnPage) {
        setError(result.error);
      } else {
        toast.error(result.error);
      }
    });
    if (isSent) setError(null);
  }

  return {
    isBusy: request.isBusy,
    error,
    clearError: () => setError(null),
    send,
  };
}
