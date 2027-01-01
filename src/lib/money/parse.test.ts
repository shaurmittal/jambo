import { describe, expect, test } from "vitest";
import {
  formatRateInput,
  MAX_HOURLY_RATE_CENTS,
  parseAmount,
  parseHourlyRate,
} from "./parse";

describe("parseHourlyRate", () => {
  test.each([
    ["21", 2100],
    ["21.5", 2150],
    ["21.50", 2150],
    ["$21.50", 2150],
    ["$ 21.50", 2150],
    ["CA$21.50", 2150],
    ["  21.50  ", 2150],
    ["21.05", 2105],
    ["021", 2100],
    // Still being typed.
    ["21.", 2100],
    // The decimal comma of French Canada.
    ["21,50", 2150],
    ["21,5", 2150],
    ["0", 0],
    ["200", MAX_HOURLY_RATE_CENTS],
  ])('"%s" is %d cents', (text, cents) => {
    expect(parseHourlyRate(text)).toEqual({ ok: true, cents });
  });

  test("every amount to the cent comes out exact", () => {
    // Multiplying by 100 gets some of these wrong: 16.1 * 100 is
    // 1610.0000000000002 and 1.15 * 100 is 114.99999999999999.
    for (let cents = 0; cents <= MAX_HOURLY_RATE_CENTS; cents += 1) {
      const text = `${Math.floor(cents / 100)}.${String(cents % 100).padStart(2, "0")}`;
      expect(parseHourlyRate(text)).toEqual({ ok: true, cents });
    }
  });

  test.each(["", "   ", "$"])('"%s" is missing', (text) => {
    expect(parseHourlyRate(text)).toEqual({ ok: false, reason: "missing" });
  });

  test.each(["-5", "-$5", "$-5", "- 5.50", "−5"])(
    '"%s" is negative',
    (text) => {
      expect(parseHourlyRate(text)).toEqual({ ok: false, reason: "negative" });
    },
  );

  test.each([
    "abc",
    "21 an hour",
    "21.505",
    "1.2.3",
    "21 50",
    // It could mean one thousand two hundred fifty, or one and a quarter.
    "1,250",
    "1e3",
    "0x10",
    ".50",
    "NaN",
    "Infinity",
    "€21",
    "21$50",
  ])('"%s" is unclear', (text) => {
    expect(parseHourlyRate(text)).toEqual({ ok: false, reason: "unclear" });
  });

  test.each(["200.01", "2150", "99999999999999999999"])(
    '"%s" is too high',
    (text) => {
      expect(parseHourlyRate(text)).toEqual({ ok: false, reason: "too_high" });
    },
  );
});

describe("formatRateInput", () => {
  test.each([
    [2100, "21.00"],
    [2150, "21.50"],
    [2105, "21.05"],
    [5, "0.05"],
    [0, "0.00"],
  ])("%d cents is %s, and reads back the same", (cents, text) => {
    expect(formatRateInput(cents)).toBe(text);
    expect(parseHourlyRate(text)).toEqual({ ok: true, cents });
  });

  test.each([16.5, -1, Number.NaN])("refuses %d", (cents) => {
    expect(() => formatRateInput(cents)).toThrow(/Not a rate/);
  });
});

test("parseAmount reads the same way, up to the limit it is given", () => {
  expect(parseAmount("$420", 500_00)).toEqual({ ok: true, cents: 420_00 });
  expect(parseAmount("500.01", 500_00)).toEqual({
    ok: false,
    reason: "too_high",
  });
});
