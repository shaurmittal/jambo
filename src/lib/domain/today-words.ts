/**
 * The sentences at the top of the Today page, and how long ago something
 * happened. Everything is passed in, the moment it is now too, so the same
 * input always gives the same words.
 */
import { daysBetween } from "../time/calendar-day.ts";
import { formatMonthDay } from "../time/format.ts";
import { utcToZoned } from "../time/zoned.ts";
import type { WeatherCondition } from "./recommendation-enums.ts";
import { firstName } from "./shift-messages.ts";

const MINUTE_MS = 60 * 1000;
const NOON = 12 * 60;
const FIVE_PM = 17 * 60;

/**
 * "Good morning, Maya." by the store's clock. Without a name it is just "Good
 * morning.": an email address is not something to greet a person with.
 */
export function greeting(
  now: Date,
  timeZone: string,
  fullName: string | null,
): string {
  const { minutes } = utcToZoned(now, timeZone);
  const words =
    minutes < NOON
      ? "Good morning"
      : minutes < FIVE_PM
        ? "Good afternoon"
        : "Good evening";
  const name = firstName(fullName ?? "");
  return name ? `${words}, ${name}.` : `${words}.`;
}

/** The weather of the store's day. Temperatures are in Fahrenheit. */
export type DayWeather = {
  condition: WeatherCondition;
  /** `null` when only the forecast for the day is known. */
  nowF: number | null;
  highF: number;
  lowF: number;
};

// `Record` makes TypeScript refuse a condition that has no words here.
const weatherNames: Record<WeatherCondition, string> = {
  sunny: "Sunny",
  mostly_sunny: "Mostly sunny",
  partly_cloudy: "Partly cloudy",
  cloudy: "Cloudy",
  fog: "Foggy",
  rain: "Rain",
  snow: "Snow",
  thunderstorm: "Thunderstorms",
};

export function weatherWords(condition: WeatherCondition): string {
  return weatherNames[condition];
}

/** Whole degrees: "42°". */
export function formatDegrees(degrees: number): string {
  // "+ 0" turns JavaScript's negative zero into an ordinary 0.
  return `${Math.round(degrees) + 0}°`;
}

/**
 * "Mostly sunny today, 42° · 3 decisions need your approval." Either half can
 * be missing: no weather is known, or the decisions could not be read (`null`).
 */
export function subline(
  weather: DayWeather | null,
  pendingCount: number | null,
): string {
  const parts: string[] = [];
  if (weather) {
    const { condition, nowF } = weather;
    const now = nowF === null ? "" : `, ${formatDegrees(nowF)}`;
    parts.push(`${weatherWords(condition)} today${now}`);
  }
  if (pendingCount !== null) parts.push(pendingWords(pendingCount));
  return parts.join(" · ");
}

function pendingWords(count: number): string {
  if (count === 0) return "You're all caught up.";
  return count === 1
    ? "1 decision needs your approval."
    : `${count} decisions need your approval.`;
}

/**
 * How long ago: "just now", "20 min ago", "1 hour ago". From four hours on it
 * says which part of the day it was, because "this morning" tells an owner more
 * than "7 hours ago". The day is the store's.
 */
export function timeAgo(then: Date, now: Date, timeZone: string): string {
  const minutes = Math.floor((now.getTime() - then.getTime()) / MINUTE_MS);
  // A moment that is a little ahead is a clock that is a little off.
  if (minutes < 1) return "just now";
  if (minutes < 60) return `${minutes} min ago`;
  const hours = Math.floor(minutes / 60);
  if (hours < 4) return hours === 1 ? "1 hour ago" : `${hours} hours ago`;

  const at = utcToZoned(then, timeZone);
  const days = daysBetween(at.day, utcToZoned(now, timeZone).day);
  if (days === 0) return at.minutes < NOON ? "this morning" : "this afternoon";
  if (days === 1) return "yesterday";
  return days < 7 ? `${days} days ago` : formatMonthDay(at.day);
}
