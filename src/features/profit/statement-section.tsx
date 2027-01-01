import { Card } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";
import type { Statement } from "@/lib/domain/profit";
import { incompleteWords } from "@/lib/domain/profit-records";
import { daysWords } from "./profit-words";
import { StatementTable } from "./statement-table";

/** From sales down to what is left, a line for each step. */
export function StatementSection({
  statement,
  couldNotLoad,
  currency,
}: {
  statement: Statement | null;
  couldNotLoad: boolean;
  currency: string;
}) {
  const incomplete = statement && incompleteWords(statement);
  return (
    <Card role="region" aria-labelledby="statement" className="gap-3">
      <div className="px-(--card-spacing)">
        <h2 id="statement" className="text-title">
          From sales to what is left
        </h2>
        {statement && (
          <p className="mt-1 text-small text-ink-muted">
            {daysWords(statement.range)}, against the 30 days before (
            {daysWords(statement.comparedWith)}).
            {statement.daysWithSales < 30 &&
              ` Sales are recorded for ${statement.daysWithSales} of the 30 days.`}
          </p>
        )}
        {incomplete && (
          <p className="mt-2">
            {incomplete} What that touches is not compared with the days before.
          </p>
        )}
      </div>
      {statement ? (
        <StatementTable statement={statement} currency={currency} />
      ) : (
        <EmptyState
          title={couldNotLoad ? "Jambo couldn't load this" : undefined}
          message={
            couldNotLoad
              ? "Nothing was lost. Wait a moment, then reload the page."
              : "No sales are recorded for the last 30 days. The statement appears here once they are."
          }
        />
      )}
    </Card>
  );
}
