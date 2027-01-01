import "server-only";
import type { createClient } from "@/lib/supabase/server";
import type { WeatherProvider } from "./provider";

type ServerClient = Awaited<ReturnType<typeof createClient>>;

/**
 * The weather saved in `weather_daily`, read as the signed-in person. It is the
 * only adapter there is. Until a job refreshes the table, only the demo stores
 * have rows, and every other store simply has no weather.
 */
export function savedWeather(supabase: ServerClient): WeatherProvider {
  return {
    async dayWeather(storeId, day) {
      const { data } = await supabase
        .from("weather_daily")
        .select("condition, temp_now_f, temp_high_f, temp_low_f")
        .eq("store_id", storeId)
        .eq("forecast_date", day)
        .maybeSingle()
        .throwOnError();
      return (
        data && {
          condition: data.condition,
          nowF: data.temp_now_f,
          highF: data.temp_high_f,
          lowF: data.temp_low_f,
        }
      );
    },
  };
}
