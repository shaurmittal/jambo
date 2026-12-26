import { describe, expect, test } from "vitest";
import { weekCopyReport } from "./copy-report";
import type { WeekCopySkip } from "./copy-week";

// The week of Monday, December 28.
const [MON, TUE, , THU, FRI, SAT, SUN] = [
  "2026-12-28",
  "2026-12-29",
  "2026-12-30",
  "2026-12-31",
  "2027-01-01",
  "2027-01-02",
  "2027-01-03",
];
const people = [
  { id: "lena", fullName: "Lena Novak" },
  { id: "sam", fullName: "Sam Carter" },
  { id: "marcus", fullName: "Marcus Bell" },
];
const skip = (
  employeeId: string | null,
  day: string,
  reason: WeekCopySkip["reason"] = "time_off",
): WeekCopySkip => ({ employeeId, day, reason });

const report = (copied: number, skipped: WeekCopySkip[] = []) =>
  weekCopyReport({ copied, skipped }, people);

describe("weekCopyReport", () => {
  test("nothing skipped", () => {
    expect(report(24)).toBe("Copied 24 shifts.");
    expect(report(1)).toBe("Copied 1 shift.");
  });

  test("the example from the spec", () => {
    expect(report(22, [skip("lena", THU), skip("lena", FRI)])).toBe(
      "Copied 22 shifts. Skipped 2: Lena is off Thursday and Friday.",
    );
  });

  test("one skipped", () => {
    expect(report(23, [skip("lena", THU)])).toBe(
      "Copied 23 shifts. Skipped 1: Lena is off Thursday.",
    );
  });

  test("three days or more", () => {
    const days = [skip("sam", FRI), skip("sam", MON), skip("sam", TUE)];
    // In the order of the week, whatever order they came in.
    expect(report(5, days)).toBe(
      "Copied 5 shifts. Skipped 3: Sam is off Monday, Tuesday and Friday.",
    );
  });

  test("two shifts on one day count twice, and the day is said once", () => {
    expect(report(5, [skip("sam", FRI), skip("sam", FRI)])).toBe(
      "Copied 5 shifts. Skipped 2: Sam is off Friday.",
    );
  });

  test("several people, one after the other", () => {
    expect(
      report(20, [
        skip("lena", THU),
        skip("marcus", THU, "inactive"),
        skip("lena", FRI),
        skip("marcus", FRI, "inactive"),
      ]),
    ).toBe(
      "Copied 20 shifts. Skipped 4: Lena is off Thursday and Friday; Marcus is no longer on the team.",
    );
  });

  test("a conflict says what would have gone wrong", () => {
    expect(report(3, [skip("sam", MON, "overlap")])).toBe(
      "Copied 3 shifts. Skipped 1: Sam would have two shifts at once on Monday.",
    );
    expect(report(3, [skip("sam", SUN, "invalid_range")])).toBe(
      "Copied 3 shifts. Skipped 1: Sam can't keep the same times on Sunday, because the clocks change.",
    );
  });

  test("two reasons for the same person", () => {
    expect(
      report(3, [skip("sam", MON), skip("sam", SAT, "invalid_range")]),
    ).toBe(
      "Copied 3 shifts. Skipped 2: Sam is off Monday and can't keep the same times on Saturday, because the clocks change.",
    );
  });

  test("open shifts have no name", () => {
    expect(report(3, [skip(null, SUN, "invalid_range")])).toBe(
      "Copied 3 shifts. Skipped 1: an open shift can't keep the same times on Sunday, because the clocks change.",
    );
  });

  test("everything skipped does not sound like a copy", () => {
    expect(report(0, [skip("lena", THU), skip("lena", FRI)])).toBe(
      "No shifts were copied. Skipped 2: Lena is off Thursday and Friday.",
    );
  });

  test("nothing to copy at all", () => {
    expect(report(0)).toBe("There were no shifts to copy.");
  });

  test("somebody the page does not know still gets a sentence", () => {
    expect(report(1, [skip("unknown", THU)])).toBe(
      "Copied 1 shift. Skipped 1: somebody is off Thursday.",
    );
  });
});
