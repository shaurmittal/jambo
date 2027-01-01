import Link from "next/link";
import type { ReactNode } from "react";
import { buttonVariants } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Chip } from "@/components/ui/chip";
import { countOf } from "@/lib/domain/recommendation-words";
import type { SupplierSummary } from "@/lib/domain/suppliers";
import { formatMoney } from "@/lib/money/format";
import { formatMonthDay } from "@/lib/time/format";
import { cn } from "@/lib/utils";
import { leadTimeWords, onTimeWords, termsWords } from "./supplier-words";

type SupplierCardProps = {
  summary: SupplierSummary;
  today: string;
  currency: string;
};

/** How one supplier has done, and what is open with them. */
export function SupplierCard({
  summary: {
    supplier,
    openCount,
    lateCount,
    onTime,
    arrival,
    measuredLeadDays,
    nextBill,
  },
  today,
  currency,
}: SupplierCardProps) {
  const { name, minimumOrderCents, orderEmail, notes } = supplier;
  const hasOrders = openCount > 0 || onTime.received > 0;
  const isOverdue = nextBill !== null && nextBill.dueOn < today;
  return (
    <Card size="sm" className="h-full gap-4">
      <div className="flex flex-wrap items-center justify-between gap-2 px-5">
        <h3 className="min-w-0 text-title wrap-break-word">{name}</h3>
        <div className="flex flex-wrap gap-1.5">
          {openCount > 0 && <Chip>{countOf(openCount, "open order")}</Chip>}
          {lateCount > 0 && (
            <Chip variant="danger" dot>
              {lateCount} late
            </Chip>
          )}
        </div>
      </div>

      <dl className="flex flex-col px-5 text-small">
        <Fact label="On time" {...onTimeWords(onTime)} />
        <Fact
          label="Arrived"
          value={
            onTime.received === 0
              ? "Nothing yet"
              : `${arrival.arrived} of ${countOf(arrival.ordered, arrival.noun)}`
          }
        />
        <Fact
          label="Lead time"
          {...leadTimeWords(supplier, measuredLeadDays, onTime)}
        />
        <Fact
          label="Next bill"
          value={
            nextBill ? formatMoney(nextBill.amountCents, currency) : "None"
          }
          note={
            nextBill &&
            (isOverdue ? (
              <span className="font-medium text-danger">
                was due {formatMonthDay(nextBill.dueOn)}
              </span>
            ) : (
              `due ${formatMonthDay(nextBill.dueOn)}`
            ))
          }
        />
        <Fact label="Bill is due" value={termsWords(supplier)} />
        <Fact
          label="Smallest order"
          value={
            minimumOrderCents === null
              ? "Any size"
              : formatMoney(minimumOrderCents, currency)
          }
        />
      </dl>

      {(orderEmail || notes) && (
        <div className="flex flex-col gap-1 px-5 text-small text-ink-muted">
          {orderEmail && <p className="break-all">{orderEmail}</p>}
          {notes && <p>{notes}</p>}
        </div>
      )}

      <div className="mt-auto px-5">
        {hasOrders ? (
          <Link
            href={`/purchasing?supplier=${supplier.id}`}
            className={cn(buttonVariants({ variant: "secondary", size: "sm" }))}
          >
            See orders <span className="sr-only">from {name}</span>
          </Link>
        ) : (
          <p className="text-small text-ink-muted">
            No orders in the last 12 months.
          </p>
        )}
      </div>
    </Card>
  );
}

/** One line: what it is, the value, and what the value stands on. */
function Fact({
  label,
  value,
  note,
}: {
  label: string;
  value: string;
  note?: ReactNode;
}) {
  return (
    <div className="flex items-baseline justify-between gap-4 border-t py-2 first:border-t-0 first:pt-0">
      <dt className="shrink-0 text-ink-muted">{label}</dt>
      <dd className="text-right tabular-nums">
        <span className="font-semibold">{value}</span>
        {note && <span className="text-ink-muted">, {note}</span>}
      </dd>
    </div>
  );
}
