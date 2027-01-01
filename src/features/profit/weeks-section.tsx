import { Card } from "@/components/ui/card";
import type { ProfitWeek } from "@/lib/domain/profit";
import { formatMoney } from "@/lib/money/format";
import { formatWeekRange } from "@/lib/time/format";
import { lastWeekMissing, weeksSummary } from "./profit-words";
import { WeeksChart } from "./weeks-chart";

/** Gross profit by week, with the last week's number as text. */
export function WeeksSection({
  weeks,
  currency,
}: {
  /** `null`: it could not be read. */
  weeks: readonly ProfitWeek[] | null;
  currency: string;
}) {
  const last = weeks?.at(-1);
  const whyNot = last && lastWeekMissing(last);
  const hasAny = weeks?.some((week) => week.grossProfitCents !== null);
  const isShort = weeks?.some((week) => week.grossProfitCents === null);
  return (
    <Card role="region" aria-labelledby="by-week">
      <div className="px-(--card-spacing)">
        <h2 id="by-week" className="text-title">
          Gross profit by week
        </h2>
        {last && last.grossProfitCents !== null && (
          <p className="mt-1 text-small text-ink-muted">
            <strong className="font-semibold text-ink tabular-nums">
              {formatMoney(last.grossProfitCents, currency)}
            </strong>{" "}
            in the last seven days, {formatWeekRange(last.range.from)}.
          </p>
        )}
        {whyNot && <p className="mt-1 text-small text-ink-muted">{whyNot}</p>}
      </div>
      <div className="px-(--card-spacing)">
        {weeks && hasAny ? (
          <>
            <WeeksChart
              aria-label={weeksSummary(weeks, currency)}
              weeks={weeks}
              currency={currency}
            />
            <p className="mt-2 text-small text-ink-subtle">
              Each bar is seven days from the date under it, counted back from
              yesterday. Running costs are not taken off.
              {isShort && " Weeks without full records have no bar."}
            </p>
          </>
        ) : (
          <p className="text-ink-muted">
            {weeks
              ? "No full week of sales is recorded yet."
              : "This couldn't be loaded. Wait a moment, then reload the page."}
          </p>
        )}
      </div>
    </Card>
  );
}
