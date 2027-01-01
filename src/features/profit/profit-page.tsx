import { Card } from "@/components/ui/card";
import { PageHeader } from "@/features/pages/page-header";
import { CashSection } from "./cash-section";
import { ProfitCards } from "./profit-cards";
import { leftOutWords } from "./profit-words";
import type { ProfitData } from "./queries";
import { StatementSection } from "./statement-section";
import { StyleProfitsSection } from "./style-profits-section";
import { WeeksSection } from "./weeks-section";

export const PROFIT_TITLE = "Profit and loss";

/** The whole page, for an owner or a manager. */
export function ProfitPage({ currency, earnings, styles, cash }: ProfitData) {
  const statement = earnings.ok ? earnings.data.statement : null;
  return (
    <div className="flex flex-col gap-6">
      <PageHeader
        title={PROFIT_TITLE}
        description="What came in, what went out and what is left: the last 30 full days against the 30 before."
      />
      {/* Without them, the statement below says what went wrong. */}
      {earnings.ok && <ProfitCards statement={statement} currency={currency} />}
      <div className="grid items-start gap-4 xl:grid-cols-[3fr_2fr]">
        <div className="grid min-w-0 gap-4">
          <StatementSection
            statement={statement}
            couldNotLoad={!earnings.ok}
            currency={currency}
          />
          <Card className="gap-1 px-(--card-spacing)">
            <h2 className="section-label">What this is not</h2>
            <p className="text-ink-muted">
              This is not an accountant&apos;s statement.{" "}
              {leftOutWords(statement?.running ?? null)} Use it to see which way
              the store is going. For taxes or a bank, use your
              accountant&apos;s numbers.
            </p>
          </Card>
        </div>
        <div className="grid min-w-0 gap-4">
          <WeeksSection
            weeks={earnings.ok ? earnings.data.weeks : null}
            currency={currency}
          />
          <CashSection cash={cash} currency={currency} />
        </div>
      </div>
      <StyleProfitsSection styles={styles} currency={currency} />
    </div>
  );
}
