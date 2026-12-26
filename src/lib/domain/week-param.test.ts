import { describe, expect, test } from "vitest";
import {
  isAllowedDay,
  isWeekStart,
  nextWeek,
  previousWeek,
  resolveWeekParam,
} from "./week-param";

const SUNDAY_START = 0;
const MONDAY_START = 1;
// December 26, 2026 is a Saturday.
const TODAY = "2026-12-26";

const show = (weekStart: string) => ({ kind: "show", weekStart });
const redirect = (weekStart: string | null) => ({
  kind: "redirect",
  weekStart,
});

describe("resolveWeekParam", () => {
  test("no parameter shows the week holding today", () => {
    expect(resolveWeekParam(undefined, TODAY, MONDAY_START)).toEqual(
      show("2026-12-21"),
    );
    expect(resolveWeekParam(undefined, TODAY, SUNDAY_START)).toEqual(
      show("2026-12-20"),
    );
  });

  test("on a Sunday, a Monday-start and a Sunday-start store differ", () => {
    expect(resolveWeekParam(undefined, "2026-12-27", MONDAY_START)).toEqual(
      show("2026-12-21"),
    );
    expect(resolveWeekParam(undefined, "2026-12-27", SUNDAY_START)).toEqual(
      show("2026-12-27"),
    );
  });

  test("a week-start day is shown", () => {
    expect(resolveWeekParam("2026-12-28", TODAY, MONDAY_START)).toEqual(
      show("2026-12-28"),
    );
    expect(resolveWeekParam("2026-12-27", TODAY, SUNDAY_START)).toEqual(
      show("2026-12-27"),
    );
  });

  test("another day goes to the start of its week", () => {
    expect(resolveWeekParam("2026-12-24", TODAY, MONDAY_START)).toEqual(
      redirect("2026-12-21"),
    );
    // The same day can be a week start for one store and not for another.
    expect(resolveWeekParam("2026-12-21", TODAY, SUNDAY_START)).toEqual(
      redirect("2026-12-20"),
    );
  });

  test("works across a new year", () => {
    expect(resolveWeekParam("2027-01-01", TODAY, MONDAY_START)).toEqual(
      redirect("2026-12-28"),
    );
    expect(resolveWeekParam("2027-01-01", TODAY, SUNDAY_START)).toEqual(
      redirect("2026-12-27"),
    );
    expect(resolveWeekParam(undefined, "2027-01-02", MONDAY_START)).toEqual(
      show("2026-12-28"),
    );
  });

  test.each([
    ["empty", ""],
    ["a word", "today"],
    ["a day that does not exist", "2027-02-30"],
    ["written another way", "2026-1-5"],
    ["a day and a time", "2026-12-21T10:00"],
    ["code", "<script>alert(1)</script>"],
    ["given twice", ["2026-12-21", "2026-12-28"]],
    ["given twice with the same day", ["2026-12-21", "2026-12-21"]],
    ["an empty list", []],
    ["before the year 2000", "1999-12-27"],
    ["after the year 2100", "2101-01-03"],
  ])("%s goes to the page without a week", (_name, param) => {
    expect(resolveWeekParam(param, TODAY, MONDAY_START)).toEqual(
      redirect(null),
    );
  });

  test("the first and last allowed days", () => {
    // January 3, 2000 is a Monday. December 31, 2100 is a Friday.
    expect(resolveWeekParam("2000-01-03", TODAY, MONDAY_START)).toEqual(
      show("2000-01-03"),
    );
    expect(resolveWeekParam("2100-12-31", TODAY, MONDAY_START)).toEqual(
      redirect("2100-12-27"),
    );
  });

  test("never redirects to a week that would redirect again", () => {
    // January 1, 2000 is a Saturday, so its week starts in 1999.
    expect(resolveWeekParam("2000-01-01", TODAY, MONDAY_START)).toEqual(
      redirect(null),
    );
  });
});

describe("previousWeek and nextWeek", () => {
  test("move seven days", () => {
    expect(previousWeek("2026-12-21")).toBe("2026-12-14");
    expect(nextWeek("2026-12-21")).toBe("2026-12-28");
  });

  test("across a new year and the days the clocks change", () => {
    expect(nextWeek("2026-12-28")).toBe("2027-01-04");
    expect(previousWeek("2027-01-04")).toBe("2026-12-28");
    expect(nextWeek("2027-03-08")).toBe("2027-03-15");
    expect(previousWeek("2027-11-08")).toBe("2027-11-01");
  });
});

describe("isAllowedDay", () => {
  test.each([
    ["2026-12-26", true],
    ["2000-01-01", true],
    ["2100-12-31", true],
    ["1999-12-31", false],
    ["2101-01-01", false],
    ["2027-02-30", false],
    ["tomorrow", false],
  ])("%s: %s", (day, isAllowed) => {
    expect(isAllowedDay(day)).toBe(isAllowed);
  });
});

describe("isWeekStart", () => {
  test("only the first day of the store's own week", () => {
    expect(isWeekStart("2026-12-21", MONDAY_START)).toBe(true);
    expect(isWeekStart("2026-12-21", SUNDAY_START)).toBe(false);
    expect(isWeekStart("2026-12-20", SUNDAY_START)).toBe(true);
    expect(isWeekStart(TODAY, MONDAY_START)).toBe(false);
  });

  test.each(["", "2027-02-30", "2026-12-21T00:00", "1999-12-27", "next week"])(
    "%o is not a day at all, and does not throw",
    (text) => {
      expect(isWeekStart(text, MONDAY_START)).toBe(false);
    },
  );
});
