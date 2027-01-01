"use client";

import { SegmentedControl } from "@/components/ui/segmented-control";
import { PageHeader } from "@/features/pages/page-header";
import { useAddress } from "@/features/pages/use-address";
import {
  buildDemandView,
  demandPeriodDays,
  demandPeriods,
  parseDemandPeriod,
  type DemandPeriod,
} from "@/lib/domain/missed-demand";
import { formatDayRange } from "@/lib/time/format";
import { DemandCards } from "./demand-cards";
import { LogRequestButton } from "./log-request-button";
import type { DemandData } from "./queries";
import { RequestList } from "./request-list";
import { StyleRanking } from "./style-ranking";

const readPeriod = (params: { get(name: string): string | null }) => ({
  period: parseDemandPeriod(params.get("period")),
});
/** The week is the usual one, so it is not in the address. */
const hrefOf = ({ period }: { period: DemandPeriod }) =>
  period === "week" ? "/missed-demand" : `/missed-demand?period=${period}`;

/** The whole Missed demand page, for an owner or a manager. */
export function DemandPage({
  requests,
  styles,
  today,
  currency,
  timeZone,
}: DemandData) {
  const [{ period }, choose] = useAddress(readPeriod, hrefOf);
  const view = buildDemandView(requests, period, today);
  return (
    <div className="flex flex-col gap-6">
      <PageHeader
        title="Missed demand"
        description="What people asked for and you couldn't sell them. A register never sees this."
      >
        <div className="flex flex-wrap items-center gap-3">
          <SegmentedControl
            aria-label="Period"
            options={demandPeriods.map((value) => ({
              value,
              label: `${demandPeriodDays[value]} days`,
            }))}
            value={period}
            onValueChange={(value) =>
              choose({ period: parseDemandPeriod(value) })
            }
          />
          <LogRequestButton styles={styles} currency={currency} />
        </div>
      </PageHeader>
      <div className="flex flex-col gap-3">
        <DemandCards view={view} currency={currency} />
        <p className="max-w-3xl text-small text-ink-muted">
          These numbers cover {formatDayRange(view.range.from, view.range.to)}{" "}
          and stop at yesterday, like the ones on Today. The dollars are the
          full price of what was asked for. Not all of it would have been sold.
        </p>
      </div>
      {/* The keys make a new period start at the top of its own lists. */}
      <div className="grid items-start gap-4 lg:grid-cols-2">
        <StyleRanking
          key={`styles-${period}`}
          styles={view.styles}
          currency={currency}
        />
        <RequestList
          key={`requests-${period}`}
          requests={view.list}
          today={today}
          currency={currency}
          timeZone={timeZone}
        />
      </div>
    </div>
  );
}
