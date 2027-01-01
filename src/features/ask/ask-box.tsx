"use client";

import { ArrowUpIcon } from "lucide-react";
import { useId, useRef, useState, type KeyboardEvent } from "react";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { MAX_QUESTION_LENGTH } from "./schema";

type AskBoxProps = {
  /** `false`: it could not be asked now, so the text stays. */
  onAsk: (question: string) => boolean;
  /** Smaller, once there is a conversation above it. */
  isCompact: boolean;
};

/** Where the owner types. Enter asks, and Shift with Enter makes a new line. */
export function AskBox({ onAsk, isCompact }: AskBoxProps) {
  const [text, setText] = useState("");
  const [isMissing, setIsMissing] = useState(false);
  const box = useRef<HTMLTextAreaElement>(null);
  const hintId = useId();

  function send() {
    box.current?.focus();
    if (text.trim() === "") return setIsMissing(true);
    if (onAsk(text.trim())) setText("");
  }

  function onKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    // While somebody picks a character in Japanese, Enter chooses it.
    if (
      event.key !== "Enter" ||
      event.shiftKey ||
      event.nativeEvent.isComposing
    )
      return;
    event.preventDefault();
    send();
  }

  return (
    <form
      onSubmit={(event) => {
        event.preventDefault();
        send();
      }}
      className="rounded-card border border-border-strong bg-surface shadow-card"
    >
      <div
        className={cn(
          "flex gap-3 p-4",
          isCompact ? "items-end p-3" : "flex-col",
        )}
      >
        <textarea
          ref={box}
          aria-label="Ask Jambo about your store"
          aria-invalid={isMissing}
          aria-describedby={isMissing ? hintId : undefined}
          placeholder={
            isCompact
              ? "Ask another question"
              : "Ask about sales, stock, orders, cash or the schedule"
          }
          maxLength={MAX_QUESTION_LENGTH}
          rows={isCompact ? 1 : 3}
          value={text}
          onChange={(event) => {
            setText(event.target.value);
            setIsMissing(false);
          }}
          onKeyDown={onKeyDown}
          className={cn(
            "field-sizing-content max-h-40 min-w-0 flex-1 resize-none rounded-control bg-transparent px-2 text-ink placeholder:text-ink-subtle",
            isCompact
              ? "min-h-10 py-2 text-body"
              : "min-h-20 py-1 text-title font-normal",
          )}
        />
        <div className="flex items-center justify-end gap-3">
          {isMissing && (
            <p id={hintId} role="alert" className="text-small text-danger">
              Type a question first.
            </p>
          )}
          <Button
            type="submit"
            size="icon"
            aria-label="Ask"
            className="rounded-full bg-brand text-surface hover:bg-brand-ink"
          >
            <ArrowUpIcon aria-hidden />
          </Button>
        </div>
      </div>
    </form>
  );
}
