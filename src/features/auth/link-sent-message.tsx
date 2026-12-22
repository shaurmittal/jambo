"use client";

import { useEffect, useRef } from "react";
import { Button } from "@/components/ui/button";

/**
 * Shown after the form is sent. Every sentence has to be true whether or not
 * the address has an account, so never change it to "We sent you a link".
 */
export function LinkSentMessage({
  email,
  onStartOver,
}: {
  email: string;
  onStartOver: () => void;
}) {
  const headingRef = useRef<HTMLHeadingElement>(null);

  // The button that was pressed is gone. Moving the keyboard to the heading
  // also makes a screen reader read it, with the text below as its description.
  useEffect(() => headingRef.current?.focus(), []);

  return (
    <div className="flex flex-col gap-5">
      <div className="flex flex-col gap-2">
        {/* No outline: this is text to read, not a control. */}
        <h2
          ref={headingRef}
          tabIndex={-1}
          aria-describedby="link-sent-details"
          className="text-title outline-none"
        >
          Check your email
        </h2>
        <div
          id="link-sent-details"
          className="flex flex-col gap-2 text-body text-ink-muted"
        >
          <p>
            If{" "}
            <strong className="font-semibold wrap-anywhere text-ink">
              {email}
            </strong>{" "}
            has a Jambo account, a sign-in link is on its way. It works once and
            expires in an hour.
          </p>
          <p>Nothing arrived? Check the spelling and your spam folder.</p>
        </div>
      </div>
      <Button variant="secondary" onClick={onStartOver}>
        Use a different email
      </Button>
    </div>
  );
}
