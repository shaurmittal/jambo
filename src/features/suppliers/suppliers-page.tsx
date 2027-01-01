import { EmptyState } from "@/components/ui/empty-state";
import { PageHeader } from "@/features/pages/page-header";
import { StatCard, StatRow } from "@/features/pages/stat-card";
import {
  lateOrders,
  moneyOnOrderCents,
  openOrders,
} from "@/lib/domain/purchasing";
import { countOf } from "@/lib/domain/recommendation-words";
import {
  billsDue,
  onTimeRecord,
  overdueBills,
  supplierSummaries,
  totalCents,
  unpaidBills,
} from "@/lib/domain/suppliers";
import { formatMoney } from "@/lib/money/format";
import { addDays } from "@/lib/time/calendar-day";
import { BillsPanel } from "./bills-panel";
import type { SuppliersData } from "./queries";
import { SupplierCard } from "./supplier-card";
import { onTimeWords } from "./supplier-words";

/** How far ahead the bills look: today and this many days after it. */
const BILL_DAYS = 30;

/** The whole Suppliers page, for an owner or a manager. */
export function SuppliersPage({
  today,
  currency,
  suppliers,
  orders,
  bills,
}: SuppliersData) {
  const due = billsDue(bills, { from: today, to: addDays(today, BILL_DAYS) });
  const overdue = overdueBills(bills, today);
  const owed = unpaidBills(bills).filter(({ kind }) => kind === "supplier");
  const open = openOrders(orders);
  const late = lateOrders(orders, today);
  const record = onTimeRecord(orders);
  const onTime = onTimeWords(record);
  const summaries = supplierSummaries({ suppliers, orders, bills, today });

  return (
    <div className="flex flex-col gap-6">
      <PageHeader
        title="Suppliers"
        description="Who delivers what they promise, and who you owe."
      />
      <StatRow aria-label="Suppliers in numbers">
        <StatCard
          label={`Bills in ${BILL_DAYS} days`}
          value={formatMoney(totalCents(due), currency)}
          note={
            overdue.length > 0
              ? `Plus ${formatMoney(totalCents(overdue), currency)} overdue`
              : `${countOf(due.length, "bill")}, suppliers and others`
          }
          isMain
        />
        <StatCard
          label="Owed to suppliers"
          value={formatMoney(totalCents(owed), currency)}
          note={`${countOf(owed.length, "unpaid bill")}, for goods that arrived`}
        />
        <StatCard
          label="Money on order"
          value={formatMoney(moneyOnOrderCents(orders), currency)}
          note={
            late.length > 0
              ? `${countOf(open.length, "open order")}, ${late.length} late`
              : countOf(open.length, "open order")
          }
        />
        <StatCard
          label="On time"
          value={record.received === 0 ? null : onTime.value}
          note={`${onTime.note}, all suppliers`}
        />
      </StatRow>

      <div className="grid items-start gap-6 lg:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]">
        {/* First on a phone: the cards of the suppliers are a long way down. */}
        <div className="min-w-0 lg:order-last">
          <BillsPanel
            overdue={overdue}
            due={due}
            days={BILL_DAYS}
            currency={currency}
          />
        </div>
        <section
          aria-labelledby="suppliers"
          className="flex min-w-0 flex-col gap-4"
        >
          <div className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1">
            <h2 id="suppliers" className="section-label">
              {countOf(suppliers.length, "supplier")}
            </h2>
            <p className="text-small text-ink-muted">
              From orders of the last 12 months
            </p>
          </div>
          {summaries.length === 0 ? (
            <EmptyState
              className="rounded-card border bg-surface shadow-card"
              message="No suppliers yet. They show up here once the store's orders are in Jambo."
            />
          ) : (
            <ul
              aria-labelledby="suppliers"
              className="grid gap-4 md:grid-cols-2"
            >
              {summaries.map((summary) => (
                <li key={summary.supplier.id} className="min-w-0">
                  <SupplierCard
                    summary={summary}
                    today={today}
                    currency={currency}
                  />
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>
    </div>
  );
}
