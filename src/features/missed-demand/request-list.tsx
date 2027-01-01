"use client";

import type { Ref } from "react";
import { Card } from "@/components/ui/card";
import { Chip } from "@/components/ui/chip";
import type { DemandOutcome } from "@/lib/domain/catalog-enums";
import type { DemandRequest } from "@/lib/domain/missed-demand";
import { formatMoney } from "@/lib/money/format";
import { formatTime } from "@/lib/time/format";
import { dayWords, outcomeNames } from "./demand-words";
import { ShowMore, useShowMore } from "./show-more";

/** How many are shown before "Show more", and how many each press adds. */
const PAGE = 12;

type RequestListProps = {
  /** Newest first. */
  requests: readonly DemandRequest[];
  today: string;
  currency: string;
  timeZone: string;
};

const outcomeLooks = {
  left: "danger",
  bought_other: "neutral",
  will_wait: "warning",
} as const satisfies Record<DemandOutcome, string>;

/** Every request by itself, under the day it was made. */
export function RequestList({
  requests,
  today,
  currency,
  timeZone,
}: RequestListProps) {
  const { limit, firstNew, firstNewRef, showMore } = useShowMore<HTMLLIElement>(
    PAGE,
    requests.length,
  );
  const firstNewId = firstNew === null ? null : requests[firstNew]?.id;
  const shown = requests.slice(0, limit);
  const days = [...new Set(shown.map(({ day }) => day))];
  return (
    <Card role="region" aria-labelledby="requests" className="gap-5">
      <h2 id="requests" className="px-(--card-spacing) section-label">
        Requests, newest first
      </h2>
      {requests.length === 0 && (
        <p className="px-(--card-spacing) text-ink-muted">
          No requests yet. When somebody asks for something you don&apos;t have,
          press Log a request.
        </p>
      )}
      {days.map((day) => (
        <section
          key={day}
          aria-labelledby={`requests-${day}`}
          className="flex flex-col gap-1 px-(--card-spacing)"
        >
          <h3 id={`requests-${day}`} className="font-semibold">
            {dayWords(day, today)}
          </h3>
          <ul className="flex flex-col divide-y">
            {shown
              .filter((request) => request.day === day)
              .map((request) => (
                <RequestRow
                  key={request.id}
                  rowRef={request.id === firstNewId ? firstNewRef : undefined}
                  request={request}
                  currency={currency}
                  timeZone={timeZone}
                />
              ))}
          </ul>
        </section>
      ))}
      <ShowMore shown={limit} total={requests.length} onShowMore={showMore} />
    </Card>
  );
}

function RequestRow({
  request: {
    styleName,
    size,
    outcome,
    boughtInstead,
    valueCents,
    loggedBy,
    requestedAt,
  },
  rowRef,
  currency,
  timeZone,
}: {
  request: DemandRequest;
  /** Only for the row that takes the keyboard after "Show more". */
  rowRef: Ref<HTMLLIElement> | undefined;
  currency: string;
  timeZone: string;
}) {
  return (
    <li
      ref={rowRef}
      tabIndex={rowRef ? -1 : undefined}
      className="flex flex-col gap-1.5 py-3"
    >
      <div className="flex items-baseline justify-between gap-4">
        <span className="min-w-0 wrap-anywhere">
          {styleName}
          {size && <span className="text-ink-muted">, size {size}</span>}
        </span>
        <span className="shrink-0 tabular-nums">
          {valueCents === null ? (
            <span className="text-small text-ink-muted">No price</span>
          ) : (
            formatMoney(valueCents, currency)
          )}
        </span>
      </div>
      <div className="flex flex-wrap items-center gap-x-2.5 gap-y-1.5 text-small text-ink-muted">
        <Chip dot variant={outcomeLooks[outcome]}>
          {outcomeNames[outcome]}
        </Chip>
        {boughtInstead && (
          <span className="wrap-anywhere">Took {boughtInstead}</span>
        )}
        <span className="tabular-nums">
          Logged by {loggedBy}, {formatTime(new Date(requestedAt), timeZone)}
        </span>
      </div>
    </li>
  );
}
