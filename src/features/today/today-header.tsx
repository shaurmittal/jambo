import Link from "next/link";
import type { ReactNode } from "react";
import { buttonVariants } from "@/components/ui/button";
import type { KpiPeriod } from "@/lib/domain/kpis";
import { subline, type DayWeather } from "@/lib/domain/today-words";
import { cn } from "@/lib/utils";
import { PeriodControl } from "./period-control";
import { WeatherCard } from "./weather-card";

type TodayHeaderProps = {
  greeting: string;
  weather: DayWeather | null;
  /** `null` when the suggestions could not be read. */
  pendingCount: number | null;
  period: KpiPeriod;
};

export function TodayHeader({
  greeting,
  weather,
  pendingCount,
  period,
}: TodayHeaderProps) {
  return (
    <HeaderFrame>
      <div className="flex min-w-0 flex-col gap-1">
        <h1 className="text-greeting text-ink">{greeting}</h1>
        <p className="text-body text-ink-muted">
          {subline(weather, pendingCount)}
        </p>
      </div>
      <HeaderTools>
        {weather && <WeatherCard weather={weather} />}
        <PeriodControl period={period} />
        <Link href="/ask" className={cn(buttonVariants())}>
          Ask Jambo
        </Link>
      </HeaderTools>
    </HeaderFrame>
  );
}

/** The skeleton uses these two as well, so the real header fits its place. */
export function HeaderFrame({ children }: { children: ReactNode }) {
  return (
    <header className="flex flex-col gap-4 xl:min-h-15 xl:flex-row xl:items-center xl:justify-between">
      {children}
    </header>
  );
}

export function HeaderTools({ children }: { children: ReactNode }) {
  return (
    <div className="flex flex-wrap items-center gap-3 xl:shrink-0 xl:flex-nowrap print:hidden">
      {children}
    </div>
  );
}
