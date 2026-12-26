"use client";

import { useLayoutEffect, useRef, useState } from "react";
import { ExplainedButton } from "@/components/ui/explained-button";
import {
  postBlockMessage,
  whyNotPost,
  type PostBlock,
} from "@/lib/domain/post-week";
import type { WeekView, WeekViewInput } from "@/lib/domain/schedule-view";
import { PostWeekDialog } from "./post-week-dialog";

const titles: Record<PostBlock["kind"], string> = {
  empty: "Nothing to post yet",
  unchanged: "Already posted",
  needs_fixing: "Can't post yet",
};

type PostWeekButtonProps = {
  input: WeekViewInput;
  view: WeekView;
  currency: string;
};

/** Asks before it marks the week as final. */
export function PostWeekButton({ input, view, currency }: PostWeekButtonProps) {
  const [isOpen, setIsOpen] = useState(false);
  const buttonRef = useRef<HTMLButtonElement>(null);
  const block = whyNotPost(input);

  // Next.js keeps this page around, hidden, when somebody goes to another one.
  // Without this the dialog would still be open when they come back.
  useLayoutEffect(() => () => setIsOpen(false), []);

  return (
    <>
      <ExplainedButton
        ref={buttonRef}
        whyOff={
          block && {
            title: titles[block.kind],
            reason: postBlockMessage(block),
          }
        }
        aria-haspopup="dialog"
        onClick={() => setIsOpen(true)}
      >
        Post to team
      </ExplainedButton>
      <PostWeekDialog
        weekStart={input.weekStart}
        view={view}
        currency={currency}
        isOpen={isOpen}
        onClose={() => setIsOpen(false)}
        finalFocus={buttonRef}
      />
    </>
  );
}
