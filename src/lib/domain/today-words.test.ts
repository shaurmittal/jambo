import { describe, expect, test } from "vitest";
import { zonedTimeToUtc } from "@/lib/time/zoned";
import { weatherConditions } from "./recommendation-enums";
import {
  formatDegrees,
  greeting,
  subline,
  timeAgo,
  weatherWords,
  type DayWeather,
} from "./today-words";

const ZONE = "America/New_York";
const DAY = "2026-12-23";
const at = (time: string, day = DAY) => zonedTimeToUtc(day, time, ZONE);

describe("greeting", () => {
  test.each([
    ["00:00", "Good morning, Maya."],
    ["11:59", "Good morning, Maya."],
    ["12:00", "Good afternoon, Maya."],
    ["16:59", "Good afternoon, Maya."],
    ["17:00", "Good evening, Maya."],
    ["23:59", "Good evening, Maya."],
  ])("at %s", (time, expected) => {
    expect(greeting(at(time), ZONE, "Maya Okonkwo")).toBe(expected);
  });

  test("goes by the store's clock, not the one in another place", () => {
    // 1 PM in New York is 10 AM in Los Angeles and 6 PM in London.
    const now = at("13:00");
    expect(greeting(now, "America/Los_Angeles", "Maya")).toBe(
      "Good morning, Maya.",
    );
    expect(greeting(now, "Europe/London", "Maya")).toBe("Good evening, Maya.");
  });

  test("without a name", () => {
    expect(greeting(at("09:00"), ZONE, null)).toBe("Good morning.");
    expect(greeting(at("09:00"), ZONE, "  ")).toBe("Good morning.");
  });
});

describe("the line under the greeting", () => {
  const weather: DayWeather = {
    condition: "mostly_sunny",
    nowF: 42,
    highF: 52,
    lowF: 36,
  };

  test("says the weather and what is waiting", () => {
    expect(subline(weather, 3)).toBe(
      "Mostly sunny today, 42° · 3 decisions need your approval.",
    );
    expect(subline(weather, 1)).toBe(
      "Mostly sunny today, 42° · 1 decision needs your approval.",
    );
    expect(subline(weather, 0)).toBe(
      "Mostly sunny today, 42° · You're all caught up.",
    );
  });

  test("leaves out what is not known", () => {
    expect(subline(null, 2)).toBe("2 decisions need your approval.");
    expect(subline({ ...weather, nowF: null }, 2)).toBe(
      "Mostly sunny today · 2 decisions need your approval.",
    );
    expect(subline(weather, null)).toBe("Mostly sunny today, 42°");
    expect(subline(null, null)).toBe("");
  });

  test("has words for every kind of weather, and none is a code", () => {
    for (const condition of weatherConditions) {
      expect(weatherWords(condition)).toMatch(/^[A-Z][a-z ]+$/);
    }
  });

  test("degrees are whole", () => {
    expect(formatDegrees(41.5)).toBe("42°");
    expect(formatDegrees(-0.4)).toBe("0°");
    expect(formatDegrees(-7)).toBe("-7°");
  });
});

describe("timeAgo", () => {
  const now = at("15:00");

  test.each([
    ["15:00", "just now"],
    ["14:59", "1 min ago"],
    ["14:40", "20 min ago"],
    ["14:01", "59 min ago"],
    ["14:00", "1 hour ago"],
    ["12:30", "2 hours ago"],
    ["11:01", "3 hours ago"],
    ["11:00", "this morning"],
    ["09:00", "this morning"],
  ])("%s, seen at 3 PM", (time, expected) => {
    expect(timeAgo(at(time), now, ZONE)).toBe(expected);
  });

  test("the afternoon, seen in the evening", () => {
    expect(timeAgo(at("13:00"), at("19:00"), ZONE)).toBe("this afternoon");
  });

  test("a moment ahead of the clock is now", () => {
    expect(timeAgo(at("15:02"), now, ZONE)).toBe("just now");
  });

  test("earlier days", () => {
    expect(timeAgo(at("18:00", "2026-12-22"), now, ZONE)).toBe("yesterday");
    expect(timeAgo(at("18:00", "2026-12-20"), now, ZONE)).toBe("3 days ago");
    expect(timeAgo(at("18:00", "2026-12-16"), now, ZONE)).toBe("Dec 16");
  });

  test("two hours ago stays two hours ago across midnight", () => {
    const late = at("23:30", "2026-12-22");
    expect(timeAgo(late, at("01:30"), ZONE)).toBe("2 hours ago");
  });
});
