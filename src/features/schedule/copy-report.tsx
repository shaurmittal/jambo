"use client";

import { useRef } from "react";
import { Notice } from "@/components/ui/notice";
import type { CopyNotice } from "./use-week-copy";

/** What "Copy last week" did, above the schedule. */
export function CopyReport({
  notice,
  onDismiss,
}: {
  notice: CopyNotice | null;
  onDismiss: () => void;
}) {
  const regionRef = useRef<HTMLDivElement>(null);
  return (
    // Always there, so that a screen reader says what appears in it. While it
    // is empty it takes no room, not even the gap to the next block.
    <div
      ref={regionRef}
      role="status"
      tabIndex={-1}
      className="empty:-mt-6 empty:outline-none"
    >
      {notice && (
        <Notice
          kind={notice.kind}
          onDismiss={() => {
            // The button is about to go. From here, Tab goes on to what comes
            // after the message.
            regionRef.current?.focus();
            onDismiss();
          }}
        >
          {notice.text}
        </Notice>
      )}
    </div>
  );
}
