"use client";

import { startTransition, useEffect, useRef, useState } from "react";
import { answerOf } from "./answer-of";

type Refusal = { ok: false; error: string };

/**
 * Sends one request at a time to a Server Action.
 *
 * `onAnswer` runs together with the new data arriving on the page, so what it
 * shows and what the page shows never disagree. Its second value says whether
 * the person is still on this page: the answer can come after they have gone on
 * to something else.
 */
export function useRequest() {
  const [isBusy, setIsBusy] = useState(false);
  // State only changes with the next drawing of the page. This stops a second
  // press before that, which would send the same thing twice.
  const isSending = useRef(false);
  const isOnPage = useRef(false);
  useEffect(() => {
    isOnPage.current = true;
    return () => {
      isOnPage.current = false;
    };
  }, []);

  /** Answers whether it was sent: not while another request is on its way. */
  function send<Result extends { ok: true } | Refusal>(
    action: () => Promise<Result>,
    onAnswer: (result: Result | Refusal, isOnPage: boolean) => void,
  ): boolean {
    if (isSending.current) return false;
    isSending.current = true;
    setIsBusy(true);
    startTransition(async () => {
      const result = await answerOf(action);
      isSending.current = false;
      // After an "await" React needs to be told again that this belongs to the
      // same change as the new data.
      startTransition(() => {
        setIsBusy(false);
        onAnswer(result, isOnPage.current);
      });
    });
    return true;
  }

  return { isBusy, send };
}
