import "server-only";
import { getPendingRecommendations } from "@/features/recommendations/queries";
import type { PendingRecommendations } from "@/features/recommendations/types";
import { getShellData } from "@/features/shell/queries";
import { requireViewer } from "@/lib/auth/current-store";
import { comingUp, type ComingUpRow } from "@/lib/domain/coming-up";
import type { FloorNow } from "@/lib/domain/floor-now";
import { parseKpiPeriod, type KpiPeriod, type Kpis } from "@/lib/domain/kpis";
import { canManageSchedule } from "@/lib/domain/roles";
import { greeting, type DayWeather } from "@/lib/domain/today-words";
import { todayInTimeZone } from "@/lib/time/calendar-day";
import { savedWeather } from "@/lib/weather/saved-weather";
import { part, type Part } from "./part";
import {
  readActivity,
  readAgenda,
  readFloor,
  readForecast,
  readIsNextWeekPosted,
  readKpis,
  type ActivityRow,
} from "./read-parts";

export type TodayData = {
  greeting: string;
  /** `null` when it is not known. The page then does without it. */
  weather: DayWeather | null;
  period: KpiPeriod;
  /** For example "USD". */
  currency: string;
  /** An IANA name such as "America/New_York". */
  timeZone: string;
  kpis: Part<Kpis>;
  suggestions: Part<PendingRecommendations>;
  floor: Part<FloorNow>;
  activity: Part<ActivityRow[]>;
  comingUp: {
    rows: ComingUpRow[];
    /** Something could not be read, so a row may be missing. */
    isIncomplete: boolean;
  };
};

export type TodayResult =
  | ({ kind: "today" } & TodayData)
  /** Staff. Nothing was read for them but their own name. */
  | { kind: "not_allowed"; greeting: string }
  /** Signed in, but in no store. `StoreGate` already explains that. */
  | { kind: "no_store" };

/**
 * Everything the Today page shows. `periodParam` is the `period` in the
 * address, exactly as Next gives it.
 *
 * It finds out who is asking by itself and reads as that person, so Row Level
 * Security applies to every row. It reads cookies, so call it only inside
 * `<Suspense>`.
 */
export async function getToday(
  periodParam: string | string[] | undefined,
): Promise<TodayResult> {
  const { supabase, membership } = await requireViewer();
  if (!membership) return { kind: "no_store" };

  const { role, store } = membership;
  const { user } = await getShellData();
  const now = new Date();
  const hello = greeting(
    now,
    store.timeZone,
    // Somebody without a name is called by their email address in the top bar.
    user.name === user.email ? null : user.name,
  );
  if (!canManageSchedule(role)) return { kind: "not_allowed", greeting: hello };

  const today = todayInTimeZone(store.timeZone, now);
  const period = parseKpiPeriod(periodParam);
  const reader = { supabase, store, now, today };
  const [
    weather,
    kpis,
    suggestions,
    floor,
    activity,
    forecast,
    isNextWeekPosted,
    agenda,
  ] = await Promise.all([
    part(savedWeather(supabase).dayWeather(store.id, today)),
    part(readKpis(reader, period)),
    part(getPendingRecommendations()),
    part(readFloor(reader)),
    part(readActivity(reader)),
    part(readForecast(reader)),
    part(readIsNextWeekPosted(reader)),
    part(readAgenda(reader)),
  ]);

  return {
    kind: "today",
    greeting: hello,
    weather: weather.ok ? weather.data : null,
    period,
    currency: store.currency,
    timeZone: store.timeZone,
    kpis,
    suggestions,
    floor,
    activity,
    comingUp: {
      rows: comingUp({
        today,
        timeZone: store.timeZone,
        weekStartsOn: store.weekStartsOn,
        forecastHours: forecast.ok ? forecast.data : [],
        pendingReorders: suggestions.ok ? reordersIn(suggestions.data) : [],
        isNextWeekPosted: isNextWeekPosted.ok ? isNextWeekPosted.data : null,
        agenda: agenda.ok ? agenda.data : [],
      }),
      isIncomplete: [forecast, suggestions, isNextWeekPosted, agenda].some(
        ({ ok }) => !ok,
      ),
    },
  };
}

function reordersIn({ recommendations }: PendingRecommendations) {
  return recommendations.flatMap((one) =>
    one.kind === "reorder"
      ? [
          {
            id: one.id,
            supplier: one.payload.supplier,
            arrivesOn: one.payload.arrivesOn,
          },
        ]
      : [],
  );
}
