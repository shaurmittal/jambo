import { describe, expect, test } from "vitest";
import { UNKNOWN_WEEK, weekSchema } from "./week-schema";

const check = (input: unknown, weekStartsOn = 1) =>
  weekSchema(weekStartsOn).safeParse(input);

describe("weekSchema", () => {
  test("takes the first day of the store's week, and nothing else with it", () => {
    const sent = { weekStart: "2026-12-28", storeId: "store-2" };
    expect(check(sent).data).toEqual({ weekStart: "2026-12-28" });
    expect(check({ weekStart: "2026-12-27" }, 0).success).toBe(true);
  });

  test.each([
    ["a day inside the week", { weekStart: "2026-12-30" }],
    ["another store's first day", { weekStart: "2026-12-27" }],
    ["a day that does not exist", { weekStart: "2027-02-30" }],
    ["a year the page cannot show", { weekStart: "1999-12-27" }],
    ["a moment", { weekStart: "2026-12-28T00:00:00Z" }],
    ["a date object", { weekStart: new Date("2026-12-28") }],
    ["no week", {}],
    ["nothing", undefined],
  ])("refuses %s in plain words", (_name, input) => {
    const result = check(input);
    expect(result.error?.issues.map(({ message }) => message)).toEqual([
      UNKNOWN_WEEK,
    ]);
  });
});
