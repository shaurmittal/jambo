"use client";

import { useRouter } from "next/navigation";
import { useId, useRef, useState, type FormEvent } from "react";
import { BearMark } from "@/components/bear-mark";
import { Button } from "@/components/ui/button";
import { handOver } from "./handoff";
import { MAX_QUESTION_LENGTH } from "./schema";

/** The bar at the end of Today. It opens Ask Jambo with the question asked. */
export function AskBar() {
  const router = useRouter();
  const [text, setText] = useState("");
  const [isMissing, setIsMissing] = useState(false);
  const input = useRef<HTMLInputElement>(null);
  const hintId = useId();

  function send(event: FormEvent) {
    event.preventDefault();
    const question = text.trim();
    if (question === "") {
      setIsMissing(true);
      input.current?.focus();
      return;
    }
    handOver(question);
    setText("");
    router.push("/ask");
  }

  return (
    <form onSubmit={send} className="flex flex-col gap-2 print:hidden">
      <div className="flex gap-3">
        <div className="flex min-w-0 flex-1 items-center gap-3 rounded-control border border-border-strong bg-surface pl-4 shadow-card focus-within:outline-2 focus-within:outline-offset-2 focus-within:outline-ink">
          <BearMark size={24} className="shrink-0" />
          <input
            ref={input}
            type="text"
            aria-label="Ask Jambo about your store"
            aria-invalid={isMissing}
            aria-describedby={isMissing ? hintId : undefined}
            placeholder="Which sizes should I order more of?"
            maxLength={MAX_QUESTION_LENGTH}
            autoComplete="off"
            value={text}
            onChange={(event) => {
              setText(event.target.value);
              setIsMissing(false);
            }}
            className="h-12 min-w-0 flex-1 rounded-control bg-transparent pr-4 text-body text-ink outline-none placeholder:text-ink-subtle"
          />
        </div>
        <Button type="submit" className="h-12.5 px-6">
          Ask
        </Button>
      </div>
      {isMissing && (
        <p id={hintId} role="alert" className="text-small text-danger">
          Type a question first.
        </p>
      )}
    </form>
  );
}
