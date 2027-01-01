import type { PurchaseOrder } from "@/lib/domain/purchasing";
import { OrderRow } from "./order-row";

/** More than this and the older ones are one press away. */
const SHOWN = 10;

type OrderListProps = {
  /** The id of the heading, which the list takes its name from. */
  id: string;
  title: string;
  /** In the order they are shown. */
  orders: readonly PurchaseOrder[];
  /** One sentence for when there are none. */
  empty: string;
  note?: string;
  today: string;
  currency: string;
};

/** A card with one row for each order. */
export function OrderList({
  id,
  title,
  orders,
  empty,
  note,
  today,
  currency,
}: OrderListProps) {
  const row = (order: PurchaseOrder) => (
    <OrderRow key={order.id} order={order} today={today} currency={currency} />
  );
  const older = orders.slice(SHOWN);
  return (
    <section aria-labelledby={id} className="flex flex-col gap-4">
      <div className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1">
        <h2 id={id} className="section-label">
          {title}
        </h2>
        {note && <p className="text-small text-ink-muted">{note}</p>}
      </div>
      <div className="rounded-card border bg-surface shadow-card">
        {orders.length === 0 ? (
          <p className="px-5 py-4 text-ink-muted sm:px-6">{empty}</p>
        ) : (
          <ul aria-labelledby={id}>{orders.slice(0, SHOWN).map(row)}</ul>
        )}
        {older.length > 0 && (
          <details className="group/older border-t">
            <summary className="rounded-card px-5 py-4 text-small font-medium text-brand sm:px-6">
              {older.length === 1
                ? "1 older order"
                : `${older.length} older orders`}
            </summary>
            <ul aria-label={`${title}, older`} className="border-t">
              {older.map(row)}
            </ul>
          </details>
        )}
      </div>
    </section>
  );
}
