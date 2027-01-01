import type { ReactNode } from "react";
import type {
  ExpenseLine,
  Statement,
  StatementLine,
} from "@/lib/domain/profit";
import { formatMoney } from "@/lib/money/format";
import { cn } from "@/lib/utils";
import { ChangeNote } from "./change-note";
import { changeWords, expenseNames, leftName } from "./profit-words";

export function StatementTable({
  statement,
  currency,
}: {
  statement: Statement;
  currency: string;
}) {
  const { sales, costOfGoods, grossProfit, running } = statement;
  return (
    <div className="px-(--card-spacing)">
      <table className="w-full">
        <caption className="sr-only">
          Sales, costs and what is left over the last 30 days
        </caption>
        <thead>
          <tr className="text-left text-small text-ink-muted">
            <th scope="col" className="py-2 font-normal">
              <span className="sr-only">Line</span>
            </th>
            <th scope="col" className="py-2 pl-3 text-right font-normal">
              30 days
            </th>
            <th scope="col" className="w-[36%] py-2 pl-4 font-normal">
              Change
            </th>
          </tr>
        </thead>
        <tbody>
          <Row name="Sales" line={sales} currency={currency} isStrong />
          <Row
            name="Cost of the goods sold"
            line={costOfGoods}
            currency={currency}
            isCost
          />
          <Row
            name="Gross profit"
            line={grossProfit}
            currency={currency}
            isStrong
          />
          {running && <RunningRows running={running} currency={currency} />}
        </tbody>
      </table>
      {!running && (
        <p className="border-t py-3 text-ink-muted">
          No running costs such as rent and wages are recorded for these days,
          so Jambo can&apos;t say what is left.
        </p>
      )}
    </div>
  );
}

function RunningRows({
  running: { lines, beforeOwnerPay, ownerPay, left },
  running,
  currency,
}: {
  running: NonNullable<Statement["running"]>;
  currency: string;
}) {
  return (
    <>
      {lines.map((line) => (
        <Row
          key={line.category}
          name={<ExpenseName line={line} currency={currency} />}
          line={line}
          currency={currency}
          isCost
        />
      ))}
      {ownerPay && (
        <>
          <Row
            name="Left before the owner's pay"
            line={beforeOwnerPay}
            currency={currency}
            isStrong
          />
          <Row
            name={expenseNames.owner_pay}
            line={ownerPay}
            currency={currency}
            isCost
          />
        </>
      )}
      <Row
        name={`${leftName(running)}${left.cents < 0 ? " (a loss)" : ""}`}
        line={left}
        currency={currency}
        isResult
      />
    </>
  );
}

type RowProps = {
  name: ReactNode;
  line: StatementLine;
  currency: string;
  /** Taken off. Written with a minus, so that adding up the column works. */
  isCost?: boolean;
  /** A step on the way down. */
  isStrong?: boolean;
  /** The last line. */
  isResult?: boolean;
};

function Row({
  name,
  line: { cents, change },
  currency,
  isCost = false,
  isStrong = false,
  isResult = false,
}: RowProps) {
  const isBold = isStrong || isResult;
  return (
    <tr
      className={cn(
        "border-t align-baseline",
        isResult && "border-t-2 border-ink",
      )}
    >
      <th
        scope="row"
        className={cn(
          "py-2.5 text-left wrap-break-word",
          isBold ? "font-semibold" : "font-normal",
        )}
      >
        {name}
      </th>
      <td
        className={cn(
          "py-2.5 pl-3 text-right whitespace-nowrap tabular-nums",
          isBold && "font-semibold",
        )}
      >
        {formatMoney(isCost ? -cents : cents, currency)}
      </td>
      <td className="py-2.5 pl-4 text-small text-ink-muted">
        {change ? (
          <ChangeNote
            text={changeWords(change, currency)}
            verdict={change.verdict}
          />
        ) : (
          <>
            <span aria-hidden>–</span>
            <span className="sr-only">Nothing to compare with yet</span>
          </>
        )}
      </td>
    </tr>
  );
}

/** A cost made of several things opens to show them. */
function ExpenseName({
  line: { category, parts },
  currency,
}: {
  line: ExpenseLine;
  currency: string;
}) {
  const name = expenseNames[category];
  if (parts.length < 2) return name;
  return (
    <details>
      <summary className="w-fit cursor-pointer">{name}</summary>
      <ul className="mt-2 flex flex-col gap-1.5 pl-4 text-small text-ink-muted">
        {parts.map(({ note, cents }) => (
          <li key={note}>
            {note}: {formatMoney(cents, currency)}
          </li>
        ))}
      </ul>
    </details>
  );
}
