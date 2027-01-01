"use client";

import {
  useEffect,
  useEffectEvent,
  useLayoutEffect,
  useRef,
  useState,
} from "react";
import { BearMark } from "@/components/bear-mark";
import { cn } from "@/lib/utils";
import { askJambo } from "./actions";
import { AskBox } from "./ask-box";
import { Conversation, type Turn } from "./conversation";
import { takeHandedOver } from "./handoff";
import type { AskData } from "./queries";
import { QuestionChips } from "./question-chips";
import type { AskResult } from "./types";

const NO_ANSWER: AskResult = {
  ok: false,
  error: "No answer came back. Check your connection, then ask again.",
};

/**
 * The Ask Jambo page. Questions and answers stack up until the page is left:
 * they are only kept here, and nothing of them is saved.
 */
export function AskPage({ opening, all, first }: AskData) {
  const [turns, setTurns] = useState<Turn[]>(
    first ? [{ id: 0, question: first.question, result: first.result }] : [],
  );
  const nextId = useRef(1);
  const isWaiting = turns.some(({ result }) => result === null);
  const newest = turns.at(-1)?.id;
  const clearing = useRef<ReturnType<typeof setTimeout>>(undefined);
  const wasCleared = useRef(false);

  // Next.js keeps a page that was left and shows it again later. Its answers
  // would then look like today's numbers, so they are cleared on leaving. Not
  // at once: development runs every effect twice, and the second run has to be
  // able to call it off.
  useLayoutEffect(() => {
    clearTimeout(clearing.current);
    return () => {
      clearing.current = setTimeout(() => {
        wasCleared.current = true;
        setTurns([]);
      });
    };
  }, []);

  // Shows the new question at the top of the screen, and again when its answer
  // is there, because only then is the page long enough to scroll that far.
  useEffect(() => {
    if (!newest) return;
    document.getElementById(`turn-${newest}`)?.scrollIntoView();
  }, [newest, isWaiting]);

  async function lookUp(id: number, question: string) {
    // Only a lost connection or a broken server gets to the second half.
    const result = await askJambo({ text: question }).catch(() => NO_ANSWER);
    setTurns((now) =>
      now.map((turn) => (turn.id === id ? { ...turn, result } : turn)),
    );
  }

  /** One at a time, so a double click does not ask twice. */
  function ask(question: string): boolean {
    if (isWaiting) return false;
    const id = nextId.current++;
    setTurns((now) => [...now, { id, question, result: null }]);
    void lookUp(id, question);
    return true;
  }

  // On arrival: the question typed on Today, or the one in the address when the
  // page was left since it was answered. It waits until nothing else does.
  const askOnArrival = useEffectEvent(() => {
    if (isWaiting) return;
    const question =
      takeHandedOver() ?? (wasCleared.current ? first?.question : undefined);
    wasCleared.current = false;
    if (question) ask(question);
  });
  useEffect(() => askOnArrival(), [isWaiting]);

  function askAgain({ id, question }: Turn) {
    if (isWaiting) return;
    setTurns((now) =>
      now.map((turn) => (turn.id === id ? { ...turn, result: null } : turn)),
    );
    void lookUp(id, question);
  }

  // The chips below are only there without turns, so nothing is waiting then.
  const hasTurns = turns.length > 0;
  return (
    <div className="mx-auto flex min-h-[calc(100svh-5.5rem)] max-w-3xl flex-col md:min-h-[calc(100svh-7.5rem)]">
      <header
        className={cn(
          "flex items-center",
          hasTurns
            ? "mb-6 gap-3"
            : "mt-auto flex-col gap-5 pt-4 pb-7 text-center",
        )}
      >
        <BearMark size={hasTurns ? 40 : 136} />
        <h1
          className={cn(
            "text-ink",
            hasTurns ? "text-title" : "text-greeting font-medium",
          )}
        >
          I&apos;m <span className="text-brand">Jambo</span>. What can I help
          with?
        </h1>
      </header>
      {hasTurns && (
        <Conversation
          turns={turns}
          isWaiting={isWaiting}
          onAsk={ask}
          onRetry={askAgain}
        />
      )}
      <div
        className={cn(
          hasTurns && "sticky bottom-0 z-10 mt-auto bg-bg pt-4 pb-2",
        )}
      >
        <AskBox onAsk={ask} isCompact={hasTurns} />
        {!hasTurns && (
          <QuestionChips
            aria-label="Questions to start with"
            questions={opening}
            onAsk={ask}
            className="mt-6 justify-center"
          />
        )}
      </div>
      <p
        className={cn(
          "text-center text-small text-ink-muted",
          hasTurns ? "pb-2" : "mt-6",
        )}
      >
        Jambo works these answers out from your store&apos;s numbers. Free
        conversation comes later.
      </p>
      {!hasTurns && (
        <details className="mt-4 mb-auto pb-4">
          <summary className="mx-auto w-fit cursor-pointer text-small font-medium text-brand">
            Everything you can ask
          </summary>
          <QuestionChips
            aria-label="Everything you can ask"
            questions={all}
            onAsk={ask}
            className="mt-4 justify-center"
          />
        </details>
      )}
    </div>
  );
}
