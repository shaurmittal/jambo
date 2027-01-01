"use client";

import { CopyIcon } from "lucide-react";
import { useId, useState, type ReactNode } from "react";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";

type CopyOrderButtonProps = {
  /** What the order is for, so two buttons on a page have two names. */
  style: string;
  text: string;
  /** What stands beside the button. */
  children?: ReactNode;
};

/**
 * Puts an approved order on the clipboard. "Copied" only shows after the
 * browser said so. When it refuses, the same text is there to select by hand.
 */
export function CopyOrderButton({
  style,
  text,
  children,
}: CopyOrderButtonProps) {
  const id = useId();
  const [outcome, setOutcome] = useState<"copied" | "refused" | null>(null);

  async function copy() {
    // So that a second press is answered again, also by a screen reader.
    setOutcome(null);
    try {
      // Without a secure connection there is no clipboard at all, and this
      // throws like a refusal does.
      await navigator.clipboard.writeText(text);
      setOutcome("copied");
    } catch {
      setOutcome("refused");
    }
  }

  return (
    <>
      <Button aria-label={`Copy order: ${style}`} onClick={copy}>
        <CopyIcon aria-hidden />
        Copy order
      </Button>
      {children}
      <p role="status" className="text-small text-success-ink empty:hidden">
        {outcome === "copied" && "Copied"}
      </p>
      {outcome === "refused" && (
        <div className="flex w-full flex-col gap-2">
          <label htmlFor={id} className="text-small">
            <span role="alert">
              Your browser didn&apos;t let Jambo copy. Select this text and copy
              it yourself.
            </span>
          </label>
          <Textarea
            id={id}
            readOnly
            value={text}
            rows={text.split("\n").length}
            onFocus={({ target }) => target.select()}
            className="text-small"
          />
        </div>
      )}
    </>
  );
}
