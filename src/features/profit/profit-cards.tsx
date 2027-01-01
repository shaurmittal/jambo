import { StatCard, StatRow } from "@/features/pages/stat-card";
import type { Change, Statement } from "@/lib/domain/profit";
import { incompleteWords } from "@/lib/domain/profit-records";
import { formatMoneyCompact, formatPercent } from "@/lib/money/format";
import { ChangeNote } from "./change-note";
import { changeWords, leftName, pointsWords } from "./profit-words";

/** The four numbers at the top. Each is also a line of the statement. */
export function ProfitCards({
  statement,
  currency,
}: {
  statement: Statement | null;
  currency: string;
}) {
  const notCompared =
    statement && incompleteWords(statement)
      ? "Not compared, see below"
      : "No comparison yet";
  const noteOn = (change: Change | null) =>
    change ? (
      <ChangeNote
        text={changeWords(change, currency)}
        verdict={change.verdict}
      />
    ) : (
      notCompared
    );
  const margin = statement?.margin;
  const running = statement?.running ?? null;

  return (
    <StatRow aria-label="The last 30 days in four numbers">
      <StatCard
        label="Sales"
        value={statement && formatMoneyCompact(statement.sales.cents, currency)}
        note={statement && noteOn(statement.sales.change)}
      />
      <StatCard
        label="Gross profit"
        value={
          statement && formatMoneyCompact(statement.grossProfit.cents, currency)
        }
        note={statement && noteOn(statement.grossProfit.change)}
      />
      <StatCard
        label="Gross margin"
        value={margin ? formatPercent(margin.wholePct, 0) : null}
        note={
          margin && margin.changePoints !== null ? (
            <ChangeNote
              text={pointsWords(margin.changePoints)}
              verdict={margin.verdict}
            />
          ) : (
            notCompared
          )
        }
      />
      <StatCard
        isMain
        label={leftName(running)}
        value={running && formatMoneyCompact(running.left.cents, currency)}
        note={running && noteOn(running.left.change)}
      />
    </StatRow>
  );
}
