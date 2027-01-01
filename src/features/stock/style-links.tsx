import Link from "next/link";
import { BearMark } from "@/components/bear-mark";
import { Chip } from "@/components/ui/chip";
import type { StyleCategory } from "@/lib/domain/catalog-enums";
import { demandByStyle, type DemandRequest } from "@/lib/domain/missed-demand";
import { orderTiming } from "@/lib/domain/purchasing";
import { countOf } from "@/lib/domain/recommendation-words";
import { formatDayMedium } from "@/lib/time/format";
import { countedWords } from "@/features/missed-demand/demand-words";
import type { StockItem, StyleOrder } from "./queries";
import { unitWords } from "./stock-words";
import { StyleSection } from "./style-section";

const linkLook =
  "w-fit rounded-sm font-medium text-brand underline underline-offset-4";

/** What Jambo suggests for this style. Deciding happens on Today. */
export function StyleSuggestions({
  suggestions,
}: Pick<StockItem, "suggestions">) {
  return suggestions.map(({ id, title }) => (
    <div
      key={id}
      className="flex items-start gap-3 rounded-panel border bg-surface-inset p-4"
    >
      <BearMark size={24} />
      <div className="flex min-w-0 flex-col gap-1">
        <p>
          <span className="text-ink-muted">Jambo suggests: </span>
          <strong className="font-semibold">{title}</strong>
        </p>
        <Link href="/today" className={linkLook}>
          Decide on Today
        </Link>
      </div>
    </div>
  ));
}

/** What is still to come of this style. */
export function StyleOrders({
  orders,
  category,
  today,
}: {
  orders: readonly StyleOrder[];
  category: StyleCategory;
  today: string;
}) {
  return (
    <StyleSection title="On order">
      {orders.length === 0 ? (
        <p className="text-ink-muted">Nothing is on its way.</p>
      ) : (
        <ul className="flex flex-col gap-2">
          {orders.map(({ id, number, expectedOn, toCome }) => {
            const timing = orderTiming({ expectedOn, receivedOn: null }, today);
            return (
              <li
                key={id}
                className="flex flex-wrap items-center gap-x-2 gap-y-1 tabular-nums"
              >
                <strong className="font-semibold">
                  {unitWords(toCome, category)} to come
                </strong>
                <span className="text-ink-muted">
                  {number}, expected {formatDayMedium(expectedOn)}
                </span>
                {timing.kind === "late" && (
                  <Chip dot variant="danger">
                    {countOf(timing.daysLate, "day")} late
                  </Chip>
                )}
              </li>
            );
          })}
        </ul>
      )}
    </StyleSection>
  );
}

/** What customers asked for and did not get, today included. */
export function StyleDemand({
  requests,
}: {
  requests: readonly DemandRequest[];
}) {
  // All of them are about one style, so there is at most one entry.
  const [demand] = demandByStyle(requests);
  return (
    <StyleSection title="Asked for, last 30 days and today">
      {demand ? (
        <>
          <p className="tabular-nums">
            <strong className="font-semibold">
              {countOf(demand.totals.requests, "request")}
            </strong>
            <span className="text-ink-muted">
              {" · "}
              {demand.totals.left} left without buying
            </span>
          </p>
          {demand.sizes.length > 0 && (
            <p className="text-small text-ink-muted">
              Sizes: {countedWords(demand.sizes)}
            </p>
          )}
          <Link href="/missed-demand?period=month" className={linkLook}>
            See missed demand
          </Link>
        </>
      ) : (
        <p className="text-ink-muted">No request was written down.</p>
      )}
    </StyleSection>
  );
}
