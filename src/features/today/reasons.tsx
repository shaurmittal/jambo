"use client";

import { ChevronDownIcon } from "lucide-react";
import { useId, useState } from "react";
import { cn } from "@/lib/utils";

type ReasonsProps = {
  /** What the reasons are about, for the name of the button. */
  title: string;
  /** Both are never empty: most important first. */
  reasonsFor: readonly string[];
  reasonsAgainst: readonly string[];
};

/** One reason for and one against, always. The rest opens below them. */
export function Reasons({ title, reasonsFor, reasonsAgainst }: ReasonsProps) {
  const id = useId();
  const [isOpen, setIsOpen] = useState(false);
  const [mainFor, ...moreFor] = reasonsFor;
  const [mainAgainst, ...moreAgainst] = reasonsAgainst;
  const hasMore = moreFor.length + moreAgainst.length > 0;

  return (
    <div className="flex flex-col items-start gap-2 text-small">
      <p>{mainFor}</p>
      <p className="text-ink-muted">
        <span className="font-medium">Watch out:</span> {mainAgainst}
      </p>
      {hasMore && (
        <>
          <button
            type="button"
            aria-expanded={isOpen}
            aria-controls={id}
            aria-label={`${isOpen ? "Show fewer reasons" : "See all reasons"}: ${title}`}
            onClick={() => setIsOpen(!isOpen)}
            className="inline-flex items-center gap-1 rounded-sm py-0.5 font-medium text-brand hover:underline"
          >
            {isOpen ? "Show fewer reasons" : "See all reasons"}
            <ChevronDownIcon
              aria-hidden
              className={cn(
                "size-4 transition-transform duration-150 ease-out",
                isOpen && "rotate-180",
              )}
            />
          </button>
          <div id={id} hidden={!isOpen} className="w-full">
            <div className="flex flex-col gap-3">
              <MoreReasons heading="Also for it" reasons={moreFor} />
              <MoreReasons heading="Also against it" reasons={moreAgainst} />
            </div>
          </div>
        </>
      )}
    </div>
  );
}

function MoreReasons({
  heading,
  reasons,
}: {
  heading: string;
  reasons: readonly string[];
}) {
  if (reasons.length === 0) return null;
  return (
    <div className="flex flex-col gap-1">
      <p className="font-medium">{heading}</p>
      <ul className="flex flex-col gap-1 text-ink-muted">
        {reasons.map((reason) => (
          <li key={reason}>{reason}</li>
        ))}
      </ul>
    </div>
  );
}
