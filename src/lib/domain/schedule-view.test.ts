import { describe, expect, test } from "vitest";
import type { PlannedShift } from "@/lib/domain/schedule-types";
import {
  buildWeekView,
  type WeekView,
  type WeekViewInput,
} from "@/lib/domain/schedule-view";
import {
  demoWeekInput,
  demoWeekStart,
  draftShift,
  TIME_ZONE,
} from "@/lib/domain/test-support/demo-week";
import { demoEmployees, type DemoEmployeeKey } from "@/lib/demo/schedule";
import { addDays, weekDays } from "@/lib/time/calendar-day";
import { zonedTimeToUtc } from "@/lib/time/zoned";

// The expected numbers of the seeded week are the hand calculation in
// src/lib/demo/seeded-week.test.ts. They were not read off this code.

const SEED_DAY = "2026-12-22"; // A Tuesday.
const [MON, TUE, WED, THU, FRI, SAT, SUN] = [0, 1, 2, 3, 4, 5, 6];

const idOf = (who: DemoEmployeeKey) => demoEmployees[who].id;

/** The same week with more shifts in it. */
const withShifts = (
  input: WeekViewInput,
  ...added: PlannedShift[]
): WeekViewInput => ({ ...input, shifts: [...input.shifts, ...added] });

/** The same week with one person changed. */
const withPerson = (
  input: WeekViewInput,
  who: DemoEmployeeKey,
  change: Partial<WeekViewInput["employees"][number]>,
): WeekViewInput => ({
  ...input,
  employees: input.employees.map((person) =>
    person.id === idOf(who) ? { ...person, ...change } : person,
  ),
});

function rowOf(view: WeekView, who: DemoEmployeeKey) {
  const row = view.rows.find(({ employee }) => employee.id === idOf(who));
  if (!row) throw new Error(`${who} has no row`);
  return row;
}

const shiftIds = (shifts: readonly { shift: PlannedShift }[]) =>
  shifts.map(({ shift }) => shift.id);

/** The ids of every shift anywhere in the view. */
const allShiftIds = (view: WeekView) => [
  ...view.openShifts.flatMap(({ shifts }) => shiftIds(shifts)),
  ...view.rows.flatMap(({ cells }) =>
    cells.flatMap(({ shifts }) => shiftIds(shifts)),
  ),
];

const sum = (numbers: readonly (number | null)[]) =>
  numbers.reduce<number>((total, number) => total + (number ?? 0), 0);

/** The day columns must always add up to the summary strip. */
function expectDaysToAddUp(view: WeekView) {
  const { days, summary } = view;
  expect(sum(days.map((day) => day.paidMinutes))).toBe(summary.paidMinutes);
  expect(sum(days.map((day) => day.costCents))).toBe(summary.costCents);
  expect(sum(days.map((day) => day.shiftCount))).toBe(summary.shiftCount);
}

/** Visits every value in the output, with the name of the key that holds it. */
function walk(value: unknown, visit: (key: string, value: unknown) => void) {
  const step = (key: string, current: unknown) => {
    visit(key, current);
    if (typeof current !== "object" || current === null) return;
    for (const [name, child] of Object.entries(current)) {
      // A list item is known by the name of its list.
      step(Array.isArray(current) ? key : name, child);
    }
  };
  step("", value);
}

describe.each([
  ["a Tuesday", SEED_DAY],
  // "This week" is the one that starts the next day.
  ["a Sunday", "2026-12-27"],
])("the seeded week as the owner, seeded on %s (%s)", (_name, seedDay) => {
  const view = buildWeekView(demoWeekInput(seedDay));
  const days = weekDays(demoWeekStart(seedDay, "this"));

  test("the summary strip", () => {
    expect(view.summary).toEqual({
      paidMinutes: 8790, // 146.5 hours
      costCents: 262350, // $2,623.50
      laborPct: expect.closeTo(6.8356, 4),
      forecastSalesCents: 3838000, // $38,380
      laborTargetPct: 14,
      isOverTarget: false,
      shiftCount: 24,
      openShiftCount: 0,
      issueCount: 0,
      unpricedShiftCount: 0,
    });
    expect(view.issues).toEqual([]);
    expect(view.status).toEqual({ kind: "posted" });
    expect(view.hasShifts).toBe(true);
    expect(view.canSeePay).toBe(true);
  });

  test("the day columns", () => {
    expect(
      view.days.map((day) => [
        day.day,
        day.forecastSalesCents,
        day.paidMinutes,
        day.costCents,
        day.shiftCount,
        day.isClosed,
      ]),
    ).toEqual([
      [days[MON], 475000, 1140, 35700, 3, false],
      [days[TUE], 475000, 1140, 35700, 3, false],
      [days[WED], 475000, 1380, 39100, 4, false],
      [days[THU], 475000, 1380, 42100, 4, false],
      [days[FRI], 513000, 1380, 41300, 4, false],
      [days[SAT], 931000, 1590, 47650, 4, false],
      [days[SUN], 494000, 780, 20800, 2, false],
    ]);
    expectDaysToAddUp(view);
  });

  test("only Saturday is short, from 12 to 4 PM", () => {
    const noonToFour = {
      start: zonedTimeToUtc(days[SAT], "12:00", TIME_ZONE),
      end: zonedTimeToUtc(days[SAT], "16:00", TIME_ZONE),
      startTime: "12:00",
      endTime: "16:00",
      hours: 4,
      missingStaffHours: 4,
      peakShort: 1,
    };
    const covered = { kind: "covered" };
    expect(view.days.map(({ coverage }) => coverage)).toEqual([
      covered,
      covered,
      covered,
      covered,
      covered,
      { kind: "short", largest: noonToFour, runs: [noonToFour] },
      covered,
    ]);
    expect(
      view.days[SAT].coverageHours.map(({ needed, scheduled }) => [
        needed,
        scheduled,
      ]),
    ).toEqual([
      [2, 2],
      [2, 2],
      [4, 3],
      [4, 3],
      [4, 3],
      [4, 3],
      [3, 4],
      [3, 4],
      [2, 2],
      [1, 2],
    ]);
    expect(view.days[SUN].coverageHours).toHaveLength(7);
  });

  test("six rows, by role and then by name", () => {
    expect(
      view.rows.map((row) => [
        row.employee.roleTitle,
        row.employee.fullName,
        row.weekPaidMinutes,
        row.isOverMax,
        row.isDeactivated,
      ]),
    ).toEqual([
      ["Assistant manager", "Priya Shah", 2250, false, false],
      ["Sales associate", "Diego Ramirez", 1800, false, false],
      ["Sales associate, part-time", "Aisha Khan", 870, false, false],
      ["Sales associate, part-time", "Lena Novak", 1110, false, false],
      ["Sales associate, part-time", "Sam Carter", 960, false, false],
      ["Stock and sales", "Marcus Bell", 1800, false, false],
    ]);
  });

  test("Priya's shifts are in the right day cells", () => {
    const { cells } = rowOf(view, "priya");
    expect(cells.map(({ day }) => day)).toEqual(days);
    expect(
      cells.map(({ shifts }) =>
        shifts.map(({ shift, ...rest }) => ({
          startsAt: shift.startsAt,
          endsAt: shift.endsAt,
          ...rest,
        })),
      ),
    ).toEqual(
      days.map((day, index) =>
        // She is off on Wednesday and Sunday.
        index === WED || index === SUN
          ? []
          : [
              {
                startsAt: zonedTimeToUtc(day, "10:00", TIME_ZONE),
                endsAt: zonedTimeToUtc(day, "18:00", TIME_ZONE),
                paidMinutes: 450,
                errors: [],
                warnings: [],
              },
            ],
      ),
    );
  });

  test("every shift of the week is shown exactly once", () => {
    const ids = allShiftIds(view);
    expect(ids).toHaveLength(24);
    expect(new Set(ids).size).toBe(24);
    expect(view.openShifts).toEqual(days.map((day) => ({ day, shifts: [] })));
  });
});

describe("today", () => {
  test("marks only the day that is today", () => {
    const { days } = buildWeekView(demoWeekInput(SEED_DAY));
    expect(days.filter((day) => day.isToday).map(({ day }) => day)).toEqual([
      SEED_DAY,
    ]);
  });

  test("marks nothing when today is outside the week", () => {
    // Seeded on a Sunday, "this week" starts the next day.
    for (const input of [
      demoWeekInput("2026-12-27"),
      demoWeekInput(SEED_DAY, "last"),
    ]) {
      const { days } = buildWeekView(input);
      expect(days.filter((day) => day.isToday)).toEqual([]);
    }
  });
});

describe("the empty week", () => {
  const view = buildWeekView(demoWeekInput(SEED_DAY, "empty"));

  test("is a draft with no shifts and no labor", () => {
    expect(view.status).toEqual({ kind: "draft" });
    expect(view.hasShifts).toBe(false);
    expect(allShiftIds(view)).toEqual([]);
    expect(view.rows).toHaveLength(6);
    expect(view.summary).toMatchObject({
      paidMinutes: 0,
      costCents: 0,
      laborPct: 0,
      isOverTarget: false,
      shiftCount: 0,
      forecastSalesCents: 3581500, // $35,815, with a normal Saturday
    });
  });

  test("shows Lena's Thursday and Friday off, and nobody else's", () => {
    const daysOff = view.rows.flatMap(({ employee, cells }) =>
      cells
        .map(({ isTimeOff }, index) => ({ who: employee.id, index, isTimeOff }))
        .filter(({ isTimeOff }) => isTimeOff)
        .map(({ who, index }) => [who, index]),
    );
    expect(daysOff).toEqual([
      [idOf("lena"), THU],
      [idOf("lena"), FRI],
    ]);
  });

  test("is short from opening to closing every day", () => {
    // Expected sales divided by 4 and rounded up, added over the day:
    //   Mon to Thu 1+1+2+2+1+1+2+2+2+1 = 15
    //   Fri        1+1+2+2+1+2+2+2+2+1 = 16
    //   Sat        1+2+3+3+3+3+2+2+2+1 = 22
    //   Sun        2 x 7 = 14
    const allDay = (missingStaffHours: number, peakShort: number) => ({
      startTime: "10:00",
      endTime: "20:00",
      hours: 10,
      missingStaffHours,
      peakShort,
    });
    const sunday = {
      startTime: "11:00",
      endTime: "18:00",
      hours: 7,
      missingStaffHours: 14,
      peakShort: 2,
    };
    expect(view.days.map(({ coverage }) => coverage)).toMatchObject(
      [
        allDay(15, 2),
        allDay(15, 2),
        allDay(15, 2),
        allDay(15, 2),
        allDay(16, 2),
        allDay(22, 3),
        sunday,
      ].map((run) => ({ kind: "short", largest: run, runs: [run] })),
    );
  });
});

describe("the week's status", () => {
  const input = demoWeekInput(SEED_DAY);
  const saturday = weekDays(input.weekStart)[SAT];
  const samOnSaturday = draftShift("new", "sam", saturday, "12:00", "16:00");

  test("a draft added to a posted week is one unposted change", () => {
    const view = buildWeekView(withShifts(input, samOnSaturday));
    expect(view.status).toEqual({
      kind: "posted_with_changes",
      unpostedChanges: 1,
    });
    // It also closes the gap. 4 h x $18 = $72 more.
    expect(view.days[SAT].coverage).toEqual({ kind: "covered" });
    expect(view.summary.costCents).toBe(269550);
    expect(shiftIds(rowOf(view, "sam").cells[SAT].shifts)).toEqual(["new"]);
    expect(rowOf(view, "sam").weekPaidMinutes).toBe(1200);
  });

  test("removed shifts are added to the drafts", () => {
    const posting = {
      publishedAt: new Date("2026-12-18T22:00:00Z"),
      removedSincePublished: 2,
    };
    expect(
      buildWeekView({ ...withShifts(input, samOnSaturday), posting }).status,
    ).toEqual({ kind: "posted_with_changes", unpostedChanges: 3 });
  });

  test("a draft on the day before or after the week does not count", () => {
    const view = buildWeekView(
      withShifts(
        input,
        draftShift(
          "before",
          "sam",
          addDays(input.weekStart, -1),
          "12:00",
          "16:00",
        ),
        draftShift(
          "after",
          "sam",
          addDays(input.weekStart, 7),
          "16:00",
          "20:00",
        ),
      ),
    );
    expect(view.status).toEqual({ kind: "posted" });
    expect(view.summary.shiftCount).toBe(24);
  });
});

describe("open shifts", () => {
  const input = demoWeekInput(SEED_DAY);
  const saturday = weekDays(input.weekStart)[SAT];

  test("count in the hours and the cost, at the average rate, but not in a row", () => {
    const view = buildWeekView(
      withShifts(input, draftShift("open", null, saturday, "12:00", "16:00")),
    );
    expect(view.summary).toMatchObject({
      paidMinutes: 9030, // 8790 + 240
      costCents: 269350, // $2,623.50 + 4 h x $17.50
      openShiftCount: 1,
      shiftCount: 25,
    });
    expect(view.openShifts.map(({ shifts }) => shiftIds(shifts))).toEqual([
      [],
      [],
      [],
      [],
      [],
      ["open"],
      [],
    ]);
    expect(view.rows.flatMap(({ cells }) => cells)).not.toContainEqual(
      expect.objectContaining({
        shifts: expect.arrayContaining([
          expect.objectContaining({
            shift: expect.objectContaining({ id: "open" }),
          }),
        ]),
      }),
    );
    // Nobody is in it yet, so the gap stays.
    expect(view.days[SAT].coverage.kind).toBe("short");
    expectDaysToAddUp(view);
  });

  test("are ordered by start, whatever order they are loaded in", () => {
    const view = buildWeekView(
      withShifts(
        input,
        draftShift("late", null, saturday, "16:00", "20:00"),
        draftShift("b", null, saturday, "10:00", "14:00"),
        draftShift("a", null, saturday, "10:00", "14:00"),
        draftShift("short", null, saturday, "10:00", "12:00"),
      ),
    );
    // The same start: the shorter first, then by id, so blocks never swap.
    expect(shiftIds(view.openShifts[SAT].shifts)).toEqual([
      "short",
      "a",
      "b",
      "late",
    ]);
  });
});

describe("a deactivated employee", () => {
  const input = withPerson(demoWeekInput(SEED_DAY), "aisha", {
    isActive: false,
  });

  test("keeps a row, after everyone else, while they still have a shift", () => {
    const view = buildWeekView(input);
    expect(
      view.rows.map((row) => [row.employee.fullName, row.isDeactivated]),
    ).toEqual([
      ["Priya Shah", false],
      ["Diego Ramirez", false],
      ["Lena Novak", false],
      ["Sam Carter", false],
      ["Marcus Bell", false],
      ["Aisha Khan", true],
    ]);
    const { cells, weekPaidMinutes } = rowOf(view, "aisha");
    expect(weekPaidMinutes).toBe(870);
    // Friday, Saturday and Sunday.
    expect(cells.flatMap(({ shifts }) => shifts)).toMatchObject([
      { errors: ["inactive"], warnings: [] },
      { errors: ["inactive"], warnings: [] },
      { errors: ["inactive"], warnings: [] },
    ]);
    expect(view.issues).toEqual(
      [FRI, SAT, SUN].map((index) => ({
        shiftId: cells[index].shifts[0].shift.id,
        employeeId: idOf("aisha"),
        day: cells[index].day,
        severity: "error",
        code: "inactive",
      })),
    );
    expect(view.summary.issueCount).toBe(3);
    // The shifts are still on the schedule, so they still cost money.
    expect(view.summary.costCents).toBe(262350);
  });

  test("has no row without a shift in this week", () => {
    const weekBegins = zonedTimeToUtc(input.weekStart, "00:00", TIME_ZONE);
    const shifts = input.shifts.filter(
      (shift) =>
        shift.employeeId !== idOf("aisha") || shift.startsAt < weekBegins,
    );
    // She still has one on the day before the week, which must not count.
    expect(
      shifts.filter((shift) => shift.employeeId === idOf("aisha")),
    ).toHaveLength(1);
    const view = buildWeekView({ ...input, shifts });
    expect(view.rows.map(({ employee }) => employee.id)).not.toContain(
      idOf("aisha"),
    );
    expect(view.rows).toHaveLength(5);
    expect(view.issues).toEqual([]);
  });
});

describe("issues", () => {
  test("time off added after the shift was made is an error on the shift", () => {
    const input = demoWeekInput(SEED_DAY);
    const thursday = weekDays(input.weekStart)[THU];
    const view = buildWeekView({
      ...input,
      timeOff: [
        { employeeId: idOf("lena"), startsOn: thursday, endsOn: thursday },
      ],
    });
    const cell = rowOf(view, "lena").cells[THU];
    expect(cell.isTimeOff).toBe(true);
    expect(cell.shifts).toMatchObject([{ errors: ["time_off"] }]);
    expect(view.issues).toEqual([
      {
        shiftId: cell.shifts[0].shift.id,
        employeeId: idOf("lena"),
        day: thursday,
        severity: "error",
        code: "time_off",
      },
    ]);
  });

  test("are ordered by day, then start, with errors before warnings", () => {
    const input = withPerson(demoWeekInput(SEED_DAY, "empty"), "sam", {
      isActive: false,
    });
    const [monday, tuesday] = weekDays(input.weekStart);
    const view = buildWeekView(
      withShifts(
        input,
        draftShift("tue-open", null, tuesday, "06:00", "09:00"),
        draftShift("mon-late", "marcus", monday, "11:00", "20:00", 30),
        // Sam is only free from 4 PM, and is not active any more.
        draftShift("mon-early", "sam", monday, "10:00", "14:00"),
      ),
    );
    const issue = (
      shiftId: string,
      who: DemoEmployeeKey | null,
      day: string,
      severity: string,
      code: string,
    ) => ({
      shiftId,
      employeeId: who === null ? null : idOf(who),
      day,
      severity,
      code,
    });
    expect(view.issues).toEqual([
      issue("mon-early", "sam", monday, "error", "inactive"),
      issue("mon-early", "sam", monday, "warning", "outside_availability"),
      issue("mon-late", "marcus", monday, "warning", "outside_availability"),
      issue("tue-open", null, tuesday, "warning", "outside_store_hours"),
    ]);
    expect(view.summary.issueCount).toBe(4);
  });

  test("a shift the day before the week can make its first shift a short rest", () => {
    const input = demoWeekInput(SEED_DAY);
    const sunday = addDays(input.weekStart, -1);
    const view = buildWeekView(
      // Ends at 1 AM on Monday, 9 hours before Priya starts again.
      withShifts(
        input,
        draftShift("before", "priya", sunday, "18:00", "01:00"),
      ),
    );
    const [mondayShift] = rowOf(view, "priya").cells[MON].shifts;
    expect(mondayShift.warnings).toEqual(["short_rest"]);
    expect(view.issues).toMatchObject([
      { shiftId: mondayShift.shift.id, code: "short_rest" },
    ]);
    expect(allShiftIds(view)).not.toContain("before");
    expect(view.summary).toMatchObject({
      paidMinutes: 8790,
      costCents: 262350,
      shiftCount: 24,
    });
    expect(rowOf(view, "priya").weekPaidMinutes).toBe(2250);
  });

  test("a shift the day after the week can make its last shift a short rest", () => {
    const input = demoWeekInput(SEED_DAY);
    const nextMonday = addDays(input.weekStart, 7);
    const view = buildWeekView(
      // Lena works until 6 PM on Sunday, 9 hours earlier.
      withShifts(
        input,
        draftShift("after", "lena", nextMonday, "03:00", "07:00"),
      ),
    );
    expect(view.issues).toMatchObject([
      { employeeId: idOf("lena"), code: "short_rest" },
    ]);
    expect(allShiftIds(view)).not.toContain("after");
  });
});

describe("weekly hours against the maximum", () => {
  const input = demoWeekInput(SEED_DAY);
  // Diego has 30 paid hours.
  test.each([
    [30, false],
    [29.5, true],
  ])("30 hours with a maximum of %s: over is %s", (maxWeeklyHours, isOver) => {
    const view = buildWeekView(withPerson(input, "diego", { maxWeeklyHours }));
    expect(rowOf(view, "diego").isOverMax).toBe(isOver);
    // The row and the warning on the shifts must agree.
    expect(view.issues.some(({ code }) => code === "over_max_hours")).toBe(
      isOver,
    );
  });

  test("compares hours, so exactly 4.1 hours is not over 4.1", () => {
    const empty = demoWeekInput(SEED_DAY, "empty");
    const view = buildWeekView(
      withShifts(
        withPerson(empty, "diego", { maxWeeklyHours: 4.1 }),
        // 4 h 15 min less 9 minutes = 246 minutes = 4.1 hours
        draftShift("exact", "diego", empty.weekStart, "10:00", "14:15", 9),
      ),
    );
    expect(rowOf(view, "diego").weekPaidMinutes).toBe(246);
    expect(rowOf(view, "diego").isOverMax).toBe(false);
  });
});

describe("the labor target", () => {
  const input = demoWeekInput(SEED_DAY, "empty");
  const { weekStart } = input;
  // One hour at $17 against a forecast of $100 is exactly 17%.
  const seventeenPercent = (laborTargetPct: number) =>
    buildWeekView({
      ...withShifts(
        input,
        draftShift("one", "diego", weekStart, "10:00", "11:00"),
      ),
      settings: { ...input.settings, laborTargetPct },
      forecastHours: [
        {
          hourStart: zonedTimeToUtc(weekStart, "10:00", TIME_ZONE),
          expectedTransactions: 1,
          expectedSalesCents: 10000,
          baselineTransactions: 1,
        },
      ],
    }).summary;

  test("on the target is not over it", () => {
    expect(seventeenPercent(17)).toMatchObject({
      laborPct: 17,
      isOverTarget: false,
    });
  });

  test("above the target is over it", () => {
    expect(seventeenPercent(16.9)).toMatchObject({ isOverTarget: true });
  });
});

describe("coverage", () => {
  const base = demoWeekInput(SEED_DAY, "empty");
  /** Open 10 to 2 every day, no forecast: one person is needed each hour. */
  const input: WeekViewInput = {
    ...base,
    forecastHours: [],
    openingHours: base.openingHours.map((hours) => ({
      ...hours,
      opensAt: "10:00",
      closesAt: "14:00",
    })),
  };
  const mondayWith = (from: string, to: string) =>
    buildWeekView(
      withShifts(input, draftShift("only", "priya", input.weekStart, from, to)),
    ).days[MON].coverage;

  test("the largest run is the one missing the most staff-hours", () => {
    expect(mondayWith("11:00", "12:00")).toMatchObject({
      kind: "short",
      largest: { startTime: "12:00", endTime: "14:00" },
      runs: [{ startTime: "10:00" }, { startTime: "12:00" }],
    });
  });

  test("the earliest run wins a tie", () => {
    expect(mondayWith("11:00", "13:00")).toMatchObject({
      kind: "short",
      largest: { startTime: "10:00", endTime: "11:00" },
      runs: [{ startTime: "10:00" }, { startTime: "13:00" }],
    });
  });

  test.each([
    ["marked closed", (weekday: number) => weekday === 1, [] as number[]],
    ["with no hours at all", () => false, [1]],
  ])("a day %s is closed", (_name, isClosed, missing) => {
    const seeded = demoWeekInput(SEED_DAY);
    const view = buildWeekView({
      ...seeded,
      openingHours: seeded.openingHours
        .filter(({ weekday }) => !missing.includes(weekday))
        .map((hours) => ({ ...hours, isClosed: isClosed(hours.weekday) })),
    });
    expect(view.days.map((day) => day.isClosed)).toEqual([
      true,
      false,
      false,
      false,
      false,
      false,
      false,
    ]);
    expect(view.days[MON]).toMatchObject({
      coverage: { kind: "closed" },
      coverageHours: [],
      // Its shifts are still there, and still counted.
      shiftCount: 3,
      paidMinutes: 1140,
    });
  });
});

describe.each([
  ["go forward", "2027-03-10", "2027-03-14"],
  ["go back", "2027-11-03", "2027-11-07"],
])("the week the clocks %s", (_name, seedDay, changeDay) => {
  const input = demoWeekInput(seedDay);

  test("a 10 AM to 6 PM shift on the change day is 8 hours, in that day's cell", () => {
    expect(weekDays(input.weekStart)[SUN]).toBe(changeDay);
    const view = buildWeekView(
      withShifts(
        input,
        draftShift("sunday", "priya", changeDay, "10:00", "18:00", 30),
      ),
    );
    const { cells } = rowOf(view, "priya");
    expect(cells[SUN].day).toBe(changeDay);
    expect(cells[SUN].shifts).toMatchObject([
      { shift: { id: "sunday" }, paidMinutes: 7.5 * 60 },
    ]);
    // 8790 + 450 minutes, and $2,623.50 + 7.5 h x $21
    expect(view.summary).toMatchObject({
      paidMinutes: 9240,
      costCents: 278100,
    });
    expectDaysToAddUp(view);
  });

  test("the edges of the 23 or 25 hour day are on the right side", () => {
    const view = buildWeekView(
      withShifts(
        input,
        draftShift("last", null, changeDay, "23:30", "23:45"),
        draftShift("next", null, addDays(changeDay, 1), "00:00", "00:15"),
        draftShift("first", null, changeDay, "00:00", "00:15"),
      ),
    );
    expect(shiftIds(view.openShifts[SUN].shifts)).toEqual(["first", "last"]);
    expect(view.summary.openShiftCount).toBe(2);
    expectDaysToAddUp(view);
  });
});

describe("without a forecast", () => {
  const view = buildWeekView({ ...demoWeekInput(SEED_DAY), forecastHours: [] });

  test("there is no percentage, but the hours and the cost stay", () => {
    expect(view.days.map((day) => day.forecastSalesCents)).toEqual(
      Array.from({ length: 7 }, () => null),
    );
    expect(view.summary).toMatchObject({
      forecastSalesCents: null,
      laborPct: null,
      isOverTarget: null,
      costCents: 262350,
      paidMinutes: 8790,
    });
  });
});

describe("who may see pay", () => {
  const input = demoWeekInput(SEED_DAY);
  const saturday = weekDays(input.weekStart)[SAT];
  const withOpenShift = withShifts(
    input,
    draftShift("open", null, saturday, "12:00", "16:00"),
  );
  const staff = buildWeekView({ ...withOpenShift, rates: null });
  const owner = buildWeekView(withOpenShift);

  /** Every number held under a key that sounds like money paid to people. */
  const payNumbers = (view: WeekView) => {
    const found: string[] = [];
    walk(view, (key, value) => {
      if (/cost|rate|laborPct/i.test(key) && typeof value === "number") {
        found.push(key);
      }
    });
    return found;
  };

  test("staff get no number that gives pay away, anywhere", () => {
    expect(payNumbers(staff)).toEqual([]);
    // The same walk does find them for the owner: 7 days, the week and the %.
    expect(payNumbers(owner)).toHaveLength(9);
  });

  test("for staff those figures are null, never 0", () => {
    expect(staff.canSeePay).toBe(false);
    expect(staff.summary).toMatchObject({
      costCents: null,
      laborPct: null,
      isOverTarget: null,
      unpricedShiftCount: null,
    });
    expect(staff.days.map((day) => day.costCents)).toEqual(
      Array.from({ length: 7 }, () => null),
    );
  });

  test("everything else is the same as for the owner", () => {
    expect({
      ...staff,
      canSeePay: true,
      days: staff.days.map((day, index) => ({
        ...day,
        costCents: owner.days[index].costCents,
      })),
      summary: {
        ...staff.summary,
        costCents: owner.summary.costCents,
        laborPct: owner.summary.laborPct,
        isOverTarget: owner.summary.isOverTarget,
        unpricedShiftCount: owner.summary.unpricedShiftCount,
      },
    }).toEqual(owner);
  });

  test("an owner with no pay entered may see pay, and is told what is missing", () => {
    const view = buildWeekView({ ...input, rates: {} });
    expect(view.canSeePay).toBe(true);
    expect(view.summary).toMatchObject({
      costCents: 0,
      unpricedShiftCount: 24,
    });
  });
});

describe("the output", () => {
  test("is plain data that can be sent to the browser", () => {
    const view = buildWeekView(demoWeekInput(SEED_DAY));
    walk(view, (key, value) => {
      expect(["function", "symbol", "bigint", "undefined"], key).not.toContain(
        typeof value,
      );
      if (typeof value !== "object" || value === null) return;
      expect(
        [Object.prototype, Array.prototype, Date.prototype],
        key,
      ).toContain(Object.getPrototypeOf(value));
    });
  });

  test("is the same whatever order the shifts and people come in", () => {
    const input = demoWeekInput(SEED_DAY);
    const reversed = {
      ...input,
      shifts: input.shifts.toReversed(),
      employees: input.employees.toReversed(),
    };
    expect(buildWeekView(reversed)).toEqual(buildWeekView(input));
  });

  test("leaves the input as it was", () => {
    const input = demoWeekInput(SEED_DAY);
    const before = structuredClone(input);
    buildWeekView(input);
    expect(input).toEqual(before);
  });
});
