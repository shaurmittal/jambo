import { Card } from "@/components/ui/card";
import { Chip } from "@/components/ui/chip";
import type { BillKind } from "@/lib/domain/catalog-enums";
import { totalCents, type Bill } from "@/lib/domain/suppliers";
import { formatMoney } from "@/lib/money/format";
import { formatDayMedium } from "@/lib/time/format";

// `Record` makes TypeScript refuse a kind that has no words here.
const kindNames: Record<BillKind, string> = {
  supplier: "Supplier",
  rent: "Rent",
  wages: "Wages",
  utilities: "Utilities",
  other: "Other",
};

type BillsPanelProps = {
  /** Unpaid, and the day they were due has passed. */
  overdue: readonly Bill[];
  /** Due from today on, in order. */
  due: readonly Bill[];
  /** How many days ahead `due` looks. */
  days: number;
  currency: string;
};

/** What has to be paid soon, to suppliers and to everyone else. */
export function BillsPanel({ overdue, due, days, currency }: BillsPanelProps) {
  return (
    <Card role="region" aria-labelledby="bills" size="sm" className="gap-3">
      <div className="px-5">
        <h2 id="bills" className="section-label">
          Bills due in {days} days
        </h2>
        <p className="mt-1 text-small text-ink-muted">
          Every bill, not only suppliers. Jambo can&apos;t pay any of them: pay
          them the way you do now.
        </p>
      </div>
      {overdue.length > 0 && (
        <>
          <BillList
            label="Overdue bills"
            bills={overdue}
            currency={currency}
            isOverdue
          />
          <Total label="Overdue" bills={overdue} currency={currency} />
        </>
      )}
      {due.length === 0 ? (
        <p className="px-5 text-ink-muted">
          No bill is due in the next {days} days.
        </p>
      ) : (
        <>
          <BillList
            label={`Bills due in ${days} days`}
            bills={due}
            currency={currency}
          />
          <Total
            label={`Due in ${days} days`}
            bills={due}
            currency={currency}
          />
        </>
      )}
    </Card>
  );
}

function BillList({
  label,
  bills,
  currency,
  isOverdue = false,
}: {
  label: string;
  bills: readonly Bill[];
  currency: string;
  isOverdue?: boolean;
}) {
  return (
    <ul aria-label={label} className="flex flex-col px-5">
      {bills.map(({ id, payee, kind, amountCents, dueOn, orderNumber }) => (
        <li
          key={id}
          className="flex items-start justify-between gap-4 border-t py-2.5"
        >
          <div className="min-w-0">
            <p className="font-medium wrap-break-word">{payee}</p>
            <p className="text-small text-ink-muted">
              {formatDayMedium(dueOn)} · {kindNames[kind]}
              {orderNumber && ` · ${orderNumber}`}
            </p>
            {isOverdue && (
              <Chip variant="danger" dot className="mt-1">
                Overdue
              </Chip>
            )}
          </div>
          <p className="shrink-0 font-semibold tabular-nums">
            {formatMoney(amountCents, currency)}
          </p>
        </li>
      ))}
    </ul>
  );
}

function Total({
  label,
  bills,
  currency,
}: {
  label: string;
  bills: readonly Bill[];
  currency: string;
}) {
  return (
    <p className="mx-5 flex items-baseline justify-between gap-4 border-t border-border-strong pt-3">
      <span className="font-medium">{label}</span>
      <span className="text-title tabular-nums">
        {formatMoney(totalCents(bills), currency)}
      </span>
    </p>
  );
}
