import { describe, expect, test } from "vitest";
import { demoEmployees } from "@/lib/demo/schedule";
import { listIssues } from "./schedule-issues";
import { buildWeekView } from "./schedule-view";
import { demoWeekInput, draftShift } from "./test-support/demo-week";

const SATURDAY = "2026-12-26";
const week = demoWeekInput(SATURDAY, "empty");

describe("listIssues", () => {
  test("a week without problems has none", () => {
    expect(listIssues(buildWeekView(demoWeekInput(SATURDAY)))).toEqual({
      errors: [],
      warnings: [],
    });
  });

  test("splits them, and says whose shift each one is about", () => {
    const view = buildWeekView({
      ...week,
      shifts: [
        // Outside opening hours, and nobody's.
        draftShift("open", null, "2026-12-29", "02:00", "05:00"),
        // Not available before 4 PM on a Wednesday.
        draftShift("sam", "sam", "2026-12-30", "12:00", "16:00"),
        // On her day off.
        draftShift("lena", "lena", "2026-12-31", "12:00", "16:00"),
      ],
    });
    const { errors, warnings } = listIssues(view);
    const short = (list: typeof errors) =>
      list.map(({ issue, shift, person }) => [
        issue.code,
        issue.day,
        shift.id,
        person?.fullName ?? null,
      ]);
    expect(short(errors)).toEqual([
      ["time_off", "2026-12-31", "lena", demoEmployees.lena.fullName],
    ]);
    expect(short(warnings)).toEqual([
      ["outside_store_hours", "2026-12-29", "open", null],
      ["outside_availability", "2026-12-30", "sam", demoEmployees.sam.fullName],
    ]);
    // Together they are the number on the card.
    expect(errors.length + warnings.length).toBe(view.summary.issueCount);
  });
});
