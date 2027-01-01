import { describe, expect, test } from "vitest";
import { cashAhead, type Statement } from "@/lib/domain/profit";
import {
  cashIntro,
  lastWeekMissing,
  changeWords,
  leftName,
  leftOutWords,
  pointsWords,
  weeksSummary,
} from "./profit-words";

const line = (cents: number) => ({ cents, change: null });
const running = (ownerPay: number | null): Statement["running"] => ({
  lines: [],
  total: line(0),
  beforeOwnerPay: line(0),
  ownerPay: ownerPay === null ? null : line(ownerPay),
  left: line(0),
});

test.each([
  [{ cents: 1240_00, pct: 3 }, "+$1,240 (+3%)"],
  [{ cents: -85_40, pct: -2 }, "-$85 (-2%)"],
  [{ cents: -219_00, pct: 0 }, "-$219 (under 1%)"],
  [{ cents: 500_00, pct: null }, "+$500"],
  [{ cents: 0, pct: 0 }, "No change"],
  [{ cents: -49, pct: 0 }, "No change"],
])("a change of %j is %s", (change, words) => {
  expect(changeWords({ ...change, verdict: null }, "USD")).toBe(words);
});

test.each([
  [0.8, "+0.8 points"],
  [-1, "-1 point"],
  [0, "No change"],
])("%s points is %s", (points, words) => {
  expect(pointsWords(points)).toBe(words);
});

describe("what is left out", () => {
  test("never says the owner's pay is left out when it is counted", () => {
    expect(leftOutWords(running(1000_00))).toBe(
      "It leaves out income tax and paying back loans.",
    );
    expect(leftName(running(1000_00))).toBe("Left after the owner's pay");
  });

  test("says when none is recorded", () => {
    expect(leftOutWords(running(null))).toContain(
      "no pay for the owner is recorded",
    );
    expect(leftName(running(null))).toBe("What is left");
  });
});

test("the chart of weeks says the last one and the highest", () => {
  const week = (from: string, to: string, grossProfitCents: number | null) => ({
    range: { from, to },
    daysRecorded: 7,
    grossProfitCents,
  });
  expect(
    weeksSummary(
      [
        week("2026-12-11", "2026-12-17", null),
        week("2026-12-18", "2026-12-24", 17_100_00),
        week("2026-12-25", "2026-12-31", 17_020_00),
      ],
      "USD",
    ),
  ).toBe(
    "Gross profit by week, $17,020 in the last full one. The highest was $17,100, Dec 18 – 24.",
  );
});

describe("the last seven days", () => {
  const week = (daysRecorded: number, grossProfitCents: number | null) => ({
    range: { from: "2026-12-25", to: "2026-12-31" },
    daysRecorded,
    grossProfitCents,
  });
  test.each([
    [
      week(1, null),
      "Sales are recorded for 1 of the last seven days, Dec 25 – 31, so there is no number for them yet.",
    ],
    [
      week(0, null),
      "No sales are recorded for the last seven days, Dec 25 – 31.",
    ],
    [week(6, 100_00), null],
  ])("%j", (last, words) => {
    expect(lastWeekMissing(last)).toBe(words);
  });
});

test("an outlook from an earlier day says which day, and for which", () => {
  const ahead = cashAhead({
    today: "2027-01-05",
    cash: {
      asOfDay: "2027-01-01",
      horizonDays: 14,
      cashAfterBillsCents: 18_400_00,
      points: [],
    },
    bills: [],
  });
  expect(cashIntro(ahead, "USD")).toBe(
    "About $18,400 is expected to be left on Fri, Jan 15. That was worked out on Fri, Jan 1 and has not been updated since. No bill is recorded as due by Tue, Jan 19.",
  );
});

test("without an outlook it says so, and still says what is due", () => {
  const ahead = {
    range: { from: "2027-01-01", to: "2027-01-15" },
    outlook: null,
    billDays: [],
    billsCents: 0,
    overdue: [],
  };
  expect(cashIntro(ahead, "USD")).toBe(
    "There is no cash outlook for these days, so Jambo can't say how much you will have. No bill is recorded as due by Fri, Jan 15.",
  );
});
