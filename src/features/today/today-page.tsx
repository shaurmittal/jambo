import { CalendarDaysIcon } from "lucide-react";
import Link from "next/link";
import { buttonVariants } from "@/components/ui/button";
import { EmptyState } from "@/components/ui/empty-state";
import { AskBar } from "@/features/ask/ask-bar";
import { cn } from "@/lib/utils";
import { ComingUpPanel } from "./coming-up-panel";
import { FloorPanel } from "./floor-panel";
import { KpiCards } from "./kpi-cards";
import type { TodayData } from "./queries";
import {
  RecommendationsFrame,
  RecommendationsSection,
} from "./recommendations-section";
import { TodayHeader } from "./today-header";

/** The whole Today page, for an owner or a manager. */
export function TodayPage({
  greeting,
  weather,
  period,
  currency,
  timeZone,
  kpis,
  suggestions,
  floor,
  activity,
  comingUp,
}: TodayData) {
  return (
    <div className="flex flex-col gap-6">
      <TodayHeader
        greeting={greeting}
        weather={weather}
        period={period}
        pendingCount={
          suggestions.ok ? suggestions.data.recommendations.length : null
        }
      />
      <KpiCards kpis={kpis} currency={currency} />
      {suggestions.ok ? (
        <RecommendationsSection
          suggestions={suggestions.data}
          currency={currency}
          timeZone={timeZone}
        />
      ) : (
        <RecommendationsFrame count={null}>
          <EmptyState
            className="rounded-card border bg-surface shadow-card"
            title="Jambo couldn't load its suggestions"
            message="Nothing was decided or lost. Wait a moment, then reload the page."
          />
        </RecommendationsFrame>
      )}
      <div className="grid items-start gap-4 lg:grid-cols-2 lg:items-stretch">
        <FloorPanel floor={floor} activity={activity} />
        <ComingUpPanel {...comingUp} />
      </div>
      <AskBar />
    </div>
  );
}

/** What staff see: who the page is for, and where they can go. */
export function TodayForStaff({ greeting }: { greeting: string }) {
  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-greeting text-ink">{greeting}</h1>
      <EmptyState
        className="rounded-card border bg-surface shadow-card"
        message="Today is for the store's owner and managers. Your shifts are on the Schedule page."
        action={
          <Link href="/schedule" className={cn(buttonVariants())}>
            <CalendarDaysIcon aria-hidden />
            Open the schedule
          </Link>
        }
      />
    </div>
  );
}
