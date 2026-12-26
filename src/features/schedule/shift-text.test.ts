import { describe, expect, test } from "vitest";
import { demoEmployees } from "@/lib/demo/schedule";
import type { TeamMember } from "@/lib/domain/schedule-types";
import type { ShiftView } from "@/lib/domain/schedule-view";
import { draftShift, TIME_ZONE } from "@/lib/domain/test-support/demo-week";
import { describeShift, issueSentence, shiftProblems } from "./shift-text";

const SATURDAY = "2026-12-26";

const sam: TeamMember = {
  id: demoEmployees.sam.id,
  fullName: "Sam Carter",
  roleTitle: "Sales associate, part-time",
  maxWeeklyHours: 24,
  color: "success",
  isActive: true,
};

const view = (change: Partial<ShiftView> = {}): ShiftView => ({
  shift: draftShift("s1", "sam", SATURDAY, "12:00", "16:00"),
  paidMinutes: 240,
  errors: [],
  warnings: [],
  ...change,
});

describe("describeShift", () => {
  test("says who, when, how long and that it is a draft", () => {
    expect(describeShift(view(), sam, SATURDAY, TIME_ZONE)).toBe(
      "Sam Carter, Saturday, December 26, 12 to 4 PM, 4 paid hours, draft",
    );
  });

  test("says when a shift is posted, and when Jambo suggested it", () => {
    const shift = {
      ...view().shift,
      status: "published" as const,
      source: "jambo" as const,
    };
    expect(describeShift(view({ shift }), sam, SATURDAY, TIME_ZONE)).toMatch(
      /4 paid hours, posted, suggested by Jambo$/,
    );
  });

  test("says that nobody has an open shift", () => {
    expect(describeShift(view(), null, SATURDAY, TIME_ZONE)).toMatch(
      /^Open shift, nobody assigned, Saturday/,
    );
  });
});

describe("shiftProblems", () => {
  const settings = { overtimeWeeklyHours: 40, minRestHours: 10 };

  test("puts the person's and the store's numbers in the sentences", () => {
    const problems = shiftProblems(
      view({
        errors: ["inactive"],
        warnings: ["over_max_hours", "short_rest"],
      }),
      sam,
      settings,
    );
    expect(problems.errors).toEqual(["Sam is deactivated."]);
    expect(problems.warnings).toEqual([
      "This puts Sam over their 24-hour week.",
      "Sam gets less than 10 hours of rest next to another shift.",
    ]);
  });

  test("a shift without problems has no sentences", () => {
    expect(shiftProblems(view(), sam, settings)).toEqual({
      errors: [],
      warnings: [],
    });
  });
});

describe("issueSentence", () => {
  const settings = { overtimeWeeklyHours: 40, minRestHours: 10 };
  const about = { shiftId: "s1", employeeId: sam.id, day: SATURDAY };

  test("is the sentence the shift itself shows", () => {
    expect(
      issueSentence(
        { ...about, severity: "error", code: "time_off" },
        sam,
        settings,
      ),
    ).toBe("Sam has time off that day.");
    expect(
      issueSentence(
        { ...about, severity: "warning", code: "over_max_hours" },
        sam,
        settings,
      ),
    ).toBe("This puts Sam over their 24-hour week.");
  });
});
