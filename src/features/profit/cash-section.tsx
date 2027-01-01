import { Card } from "@/components/ui/card";
import type { Part } from "@/features/today/part";
import type { BillDay, CashAhead } from "@/lib/domain/profit";
import { countOf } from "@/lib/domain/recommendation-words";
import { listOf } from "@/lib/domain/words";
import { formatMoney } from "@/lib/money/format";
import { formatDayMedium } from "@/lib/time/format";
import { CashChart } from "./cash-chart";
import { cashIntro, cashLineSummary } from "./profit-words";

/** The cash outlook, and the bills that fall on each of its days. */
export function CashSection({
  cash,
  currency,
}: {
  cash: Part<CashAhead>;
  currency: string;
}) {
  return (
    <Card role="region" aria-labelledby="cash">
      <div className="px-(--card-spacing)">
        <h2 id="cash" className="text-title">
          Cash and the bills ahead
        </h2>
        <p className="mt-1 max-w-3xl text-small text-ink-muted">
          {cash.ok
            ? cashIntro(cash.data, currency)
            : "This couldn't be loaded. Wait a moment, then reload the page."}
        </p>
      </div>
      {cash.ok && <Details cash={cash.data} currency={currency} />}
    </Card>
  );
}

function Details({ cash, currency }: { cash: CashAhead; currency: string }) {
  const { outlook, billDays, overdue } = cash;
  return (
    <div className="flex flex-col gap-6 px-(--card-spacing)">
      {outlook && outlook.points.length > 1 && (
        <div className="min-w-0">
          <CashChart
            aria-label={cashLineSummary(outlook, currency)}
            points={outlook.points}
            billDays={billDays.map(({ day }) => day)}
            currency={currency}
          />
          {billDays.length > 0 && (
            <p className="mt-2 text-small text-ink-subtle">
              A dot is a day with a bill. Other money comes in and goes out too,
              so the bills alone don&apos;t add up to the line.
            </p>
          )}
        </div>
      )}
      <div className="flex min-w-0 flex-col gap-4">
        {overdue.length > 0 && (
          <p>
            <strong className="font-semibold">
              {countOf(overdue.length, "bill")} past due:
            </strong>{" "}
            {listOf(
              overdue.map(
                ({ payee, amountCents }) =>
                  `${payee}, ${formatMoney(amountCents, currency)}`,
              ),
            )}
            .
          </p>
        )}
        {billDays.length > 0 && (
          <ul aria-label="Bills by day" className="flex flex-col divide-y">
            {billDays.map((billDay) => (
              <BillRow key={billDay.day} {...billDay} currency={currency} />
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}

function BillRow({
  day,
  bills,
  totalCents,
  balanceCents,
  currency,
}: BillDay & { currency: string }) {
  const payees =
    bills.length === 1
      ? bills[0].payee
      : listOf(
          bills.map(
            ({ payee, amountCents }) =>
              `${payee} (${formatMoney(amountCents, currency)})`,
          ),
        );
  return (
    <li className="flex items-baseline justify-between gap-4 py-2.5 first:pt-0 last:pb-0">
      <div className="min-w-0">
        <p className="font-medium">{payees}</p>
        <p className="text-small text-ink-muted">{formatDayMedium(day)}</p>
      </div>
      <p className="shrink-0 text-right tabular-nums">
        <span className="font-medium">{formatMoney(totalCents, currency)}</span>
        {balanceCents !== null && (
          <span className="block text-small text-ink-muted">
            {formatMoney(balanceCents, currency)} expected that day
          </span>
        )}
      </p>
    </li>
  );
}
