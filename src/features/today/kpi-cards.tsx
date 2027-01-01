import {
  ArrowDownIcon,
  ArrowUpIcon,
  CheckIcon,
  TriangleAlertIcon,
} from "lucide-react";
import { MiniBars } from "@/components/charts/mini-bars";
import { Sparkline } from "@/components/charts/sparkline";
import { TargetBar } from "@/components/charts/target-bar";
import { Chip } from "@/components/ui/chip";
import type { Kpis } from "@/lib/domain/kpis";
import { countOf } from "@/lib/domain/recommendation-words";
import {
  formatMoney,
  formatMoneyCompact,
  formatPercent,
} from "@/lib/money/format";
import { KpiCard } from "./kpi-card";
import {
  cashAsOf,
  cashSummary,
  recordedNote,
  salesChange,
  salesLabels,
  seriesSummary,
} from "./kpi-words";
import type { Part } from "./part";

type CardProps = { kpis: Kpis; currency: string };

/** The store in four numbers. */
export function KpiCards({
  kpis,
  currency,
}: {
  kpis: Part<Kpis>;
  currency: string;
}) {
  return (
    <section aria-labelledby="key-numbers">
      <h2 id="key-numbers" className="sr-only">
        Key numbers
      </h2>
      <div className="grid grid-cols-2 gap-3 md:gap-4 xl:grid-cols-4">
        {kpis.ok ? (
          <>
            <SalesCard kpis={kpis.data} currency={currency} />
            <MarginCard kpis={kpis.data} />
            <MissedCard kpis={kpis.data} currency={currency} />
            <CashCard kpis={kpis.data} currency={currency} />
          </>
        ) : (
          [
            "Sales",
            "Gross margin",
            "Missed demand",
            "Cash after bills due",
          ].map((label) => (
            <KpiCard
              key={label}
              label={label}
              value={null}
              noValue="Couldn't load. Reload the page."
            />
          ))
        )}
      </div>
    </section>
  );
}

function SalesCard({ kpis, currency }: CardProps) {
  const { sales, salesSeries, period } = kpis;
  const change = sales && salesChange(sales, kpis);
  return (
    <KpiCard
      label={salesLabels[period]}
      value={sales && formatMoney(sales.salesCents, currency)}
      chip={change && <ChangeChip {...change} />}
      note={recordedNote(kpis)}
      chart={
        salesSeries && (
          <Sparkline
            aria-label={seriesSummary("Sales", salesSeries, currency)}
            values={salesSeries.map(({ cents }) => cents)}
            tone={change?.direction === "up" ? "success" : "brand"}
          />
        )
      }
    />
  );
}

/** The sign and the arrow say it too, so it does not hang on the color. */
function ChangeChip({ text, direction }: ReturnType<typeof salesChange>) {
  const look = {
    up: { variant: "success", icon: <ArrowUpIcon /> },
    down: { variant: "danger", icon: <ArrowDownIcon /> },
    flat: { variant: "neutral", icon: undefined },
  } as const;
  return (
    <Chip
      {...look[direction]}
      className="max-w-full whitespace-normal max-md:gap-1 max-md:px-2"
    >
      {text}
    </Chip>
  );
}

function MarginCard({ kpis }: Pick<CardProps, "kpis">) {
  const margin = kpis.grossMargin;
  if (!margin) return <KpiCard label="Gross margin" value={null} />;
  const { marginWholePct, targetPct, meetsTarget } = margin;
  const value = formatPercent(marginWholePct, 0);
  const target = formatPercent(targetPct);
  const standing = meetsTarget ? "on target" : "below target";
  return (
    <KpiCard
      label="Gross margin"
      value={value}
      chip={
        <Chip
          variant={meetsTarget ? "success" : "warning"}
          icon={meetsTarget ? <CheckIcon /> : <TriangleAlertIcon />}
        >
          Target {target}
          <span className="sr-only">, {standing}</span>
        </Chip>
      }
      note={recordedNote(kpis)}
      chart={
        <TargetBar
          aria-label={`Gross margin ${value} against a target of ${target}.`}
          value={marginWholePct}
          target={targetPct}
          tone={meetsTarget ? "success" : "warning"}
        />
      }
    />
  );
}

function MissedCard({ kpis, currency }: CardProps) {
  const { missedDemand, missedDemandSeries, highestMissedDay } = kpis;
  return (
    <KpiCard
      label="Missed demand"
      isBrand
      value={
        missedDemand && missedDemand.missedCents !== null
          ? formatMoney(missedDemand.missedCents, currency)
          : null
      }
      noValue={missedDemand ? "No price known" : undefined}
      note={
        missedDemand && missedDemand.withoutPrice > 0
          ? `${countOf(missedDemand.withoutPrice, "request")} without a price`
          : null
      }
      chip={
        missedDemand && (
          <Chip variant="brown">
            {countOf(missedDemand.requests, "request")}
          </Chip>
        )
      }
      chart={
        missedDemandSeries && (
          <MiniBars
            aria-label={seriesSummary(
              "Missed demand",
              missedDemandSeries,
              currency,
            )}
            values={missedDemandSeries.map(({ cents }) => cents)}
            highlightIndex={missedDemandSeries.findIndex(
              ({ day }) => day === highestMissedDay,
            )}
          />
        )
      }
    />
  );
}

function CashCard({ kpis: { cash, range }, currency }: CardProps) {
  return (
    <KpiCard
      label="Cash after bills due"
      value={cash && formatMoneyCompact(cash.cashAfterBillsCents, currency)}
      chip={cash && <Chip>Next {cash.horizonDays} days</Chip>}
      note={cash && cashAsOf(cash, range)}
      chart={
        cash &&
        cash.points.length > 1 && (
          <Sparkline
            aria-label={cashSummary(cash.points, currency)}
            values={cash.points.map(({ balanceCents }) => balanceCents)}
          />
        )
      }
    />
  );
}
