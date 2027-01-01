import {
  CloudFogIcon,
  CloudIcon,
  CloudLightningIcon,
  CloudRainIcon,
  CloudSnowIcon,
  CloudSunIcon,
  SunIcon,
  type LucideIcon,
} from "lucide-react";
import type { WeatherCondition } from "@/lib/domain/recommendation-enums";
import {
  formatDegrees,
  weatherWords,
  type DayWeather,
} from "@/lib/domain/today-words";
import { cn } from "@/lib/utils";

const icons: Record<WeatherCondition, LucideIcon> = {
  sunny: SunIcon,
  mostly_sunny: SunIcon,
  partly_cloudy: CloudSunIcon,
  cloudy: CloudIcon,
  fog: CloudFogIcon,
  rain: CloudRainIcon,
  snow: CloudSnowIcon,
  thunderstorm: CloudLightningIcon,
};

/** Today's weather at the store. */
export function WeatherCard({
  weather: { condition, nowF, highF },
}: {
  weather: DayWeather;
}) {
  const Icon = icons[condition];
  return (
    <div
      role="group"
      aria-label="Weather today"
      className="flex items-center gap-3 rounded-panel border bg-surface px-4 py-2 shadow-card"
    >
      <Icon
        aria-hidden
        strokeWidth={1.75}
        className={cn(
          "size-7 shrink-0 text-mustard-ink",
          Icon === SunIcon && "fill-mustard",
        )}
      />
      <div className="flex flex-col">
        <p className="text-body leading-5 font-semibold tabular-nums">
          {nowF === null ? weatherWords(condition) : formatDegrees(nowF)}
        </p>
        <p className="text-chip font-normal whitespace-nowrap text-ink-muted">
          {nowF !== null && `${weatherWords(condition)} · `}
          High {formatDegrees(highF)}
        </p>
      </div>
    </div>
  );
}
