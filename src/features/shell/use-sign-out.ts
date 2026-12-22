"use client";

import { unstable_rethrow } from "next/navigation";
import { useState, useTransition } from "react";
import { signOut } from "@/features/auth/actions";

export const SIGN_OUT_FAILED =
  "We couldn't sign you out just now. Check your connection and try again.";

/** Signing out, with "is it busy" and "did it fail" for the control to show. */
export function useSignOut() {
  const [isPending, startTransition] = useTransition();
  const [hasFailed, setHasFailed] = useState(false);

  function start() {
    setHasFailed(false);
    startTransition(async () => {
      try {
        await signOut();
      } catch (error) {
        // Success arrives here too: Next.js moves to the login page by
        // throwing. This passes that on and only keeps real failures.
        unstable_rethrow(error);
        setHasFailed(true);
      }
    });
  }

  return { signOut: start, isPending, hasFailed };
}
