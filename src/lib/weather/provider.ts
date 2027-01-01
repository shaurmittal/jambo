import type { DayWeather } from "@/lib/domain/today-words";

/**
 * Where the weather comes from. Pages only know this, so a real weather service
 * can take the place of the saved rows without a page changing.
 *
 * An adapter that calls a service outside Jambo belongs in a job that refreshes
 * `weather_daily`. A page must never wait for one.
 */
export type WeatherProvider = {
  /**
   * The weather of one of the store's calendar days, such as "2026-12-23".
   * `null` when it is not known.
   */
  dayWeather: (storeId: string, day: string) => Promise<DayWeather | null>;
};
