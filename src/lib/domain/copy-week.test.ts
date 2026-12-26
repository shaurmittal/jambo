import { describe, expect, test } from "vitest";
import { demoStores } from "@/lib/demo/accounts";
import {
  buildDemoSchedule,
  demoEmployees,
  demoWeeks,
  type DemoStoreFacts,
} from "@/lib/demo/schedule";
import { addDays } from "@/lib/time/calendar-day";
import { utcToZoned, zonedTimeToUtc } from "@/lib/time/zoned";
import { planWeekCopy, withoutBlockedShifts } from "./copy-week";
import type { ScheduleEmployee, ScheduleShift } from "./schedule-types";
import { shiftMinutes } from "./shifts";

const NEW_YORK = "America/New_York";
const settings = { timeZone: NEW_YORK };
// Both are Mondays.
const SOURCE = "2026-12-21";
const TARGET = "2026-12-28";

const person = (id: string, isActive = true): ScheduleEmployee => ({
  id,
  isActive,
  maxWeeklyHours: 40,
});
const employees = [person("ana"), person("ben"), person("gone", false)];

function shift(
  day: string,
  from: string,
  to: string,
  { employeeId = "ana" as string | null, breakMinutes = 0, endDay = day } = {},
): ScheduleShift {
  return {
    id: `${employeeId}-${day}-${from}`,
    employeeId,
    startsAt: zonedTimeToUtc(day, from, NEW_YORK),
    endsAt: zonedTimeToUtc(endDay, to, NEW_YORK),
    breakMinutes,
  };
}

/** Copies from the week of December 21 into the next one, unless changed. */
const plan = (
  sourceShifts: ScheduleShift[],
  changes: Partial<Parameters<typeof planWeekCopy>[0]> = {},
) =>
  planWeekCopy({
    sourceShifts,
    sourceWeekStart: SOURCE,
    targetWeekStart: TARGET,
    employees,
    timeOff: [],
    settings,
    ...changes,
  });

describe("planWeekCopy", () => {
  test("the same weekday, times and break, and nothing else", () => {
    const wednesday = shift("2026-12-23", "10:00", "18:00", {
      breakMinutes: 30,
    });
    // `toStrictEqual`, so an id or a note slipping through would fail.
    expect(plan([wednesday])).toStrictEqual({
      shifts: [
        {
          employeeId: "ana",
          startsAt: new Date("2026-12-30T15:00:00Z"),
          endsAt: new Date("2026-12-30T23:00:00Z"),
          breakMinutes: 30,
        },
      ],
      skipped: [],
    });
  });

  test("a week without shifts gives an empty plan", () => {
    expect(plan([])).toEqual({ shifts: [], skipped: [] });
  });

  test("ignores shifts that start outside the source week", () => {
    const outside = [
      // Starts the day before and runs into the week.
      shift("2026-12-20", "20:00", "02:00", { endDay: SOURCE }),
      shift(TARGET, "00:00", "08:00"),
      // Nobody is missing: these are not being copied.
      shift(TARGET, "10:00", "18:00", { employeeId: "unknown" }),
    ];
    expect(plan(outside)).toEqual({ shifts: [], skipped: [] });
  });

  test("an open shift is copied as an open shift", () => {
    const open = shift(SOURCE, "12:00", "16:00", { employeeId: null });
    const { shifts, skipped } = plan([open], {
      timeOff: [{ employeeId: "ana", startsOn: TARGET, endsOn: TARGET }],
    });
    expect(shifts).toEqual([
      {
        employeeId: null,
        startsAt: zonedTimeToUtc(TARGET, "12:00", NEW_YORK),
        endsAt: zonedTimeToUtc(TARGET, "16:00", NEW_YORK),
        breakMinutes: 0,
      },
    ]);
    expect(skipped).toEqual([]);
  });

  test("sorts by start, then by employee, with open shifts last", () => {
    const { shifts } = plan([
      shift("2026-12-22", "09:00", "17:00"),
      shift(SOURCE, "10:00", "14:00", { employeeId: null }),
      shift(SOURCE, "10:00", "14:00", { employeeId: "ben" }),
      shift(SOURCE, "10:00", "14:00", { employeeId: "ana" }),
      shift(SOURCE, "09:00", "10:00", { employeeId: "ben" }),
    ]);
    expect(
      shifts.map(({ employeeId, startsAt }) => {
        const { day, time } = utcToZoned(startsAt, NEW_YORK);
        return [day, time, employeeId];
      }),
    ).toEqual([
      [TARGET, "09:00", "ben"],
      [TARGET, "10:00", "ana"],
      [TARGET, "10:00", "ben"],
      [TARGET, "10:00", null],
      ["2026-12-29", "09:00", "ana"],
    ]);
  });

  test("skips an inactive employee, on the target day", () => {
    const theirs = shift(SOURCE, "10:00", "18:00", { employeeId: "gone" });
    expect(plan([theirs])).toEqual({
      shifts: [],
      skipped: [{ employeeId: "gone", day: TARGET, reason: "inactive" }],
    });
  });

  test("inactive wins over time off", () => {
    const theirs = shift(SOURCE, "10:00", "18:00", { employeeId: "gone" });
    const { skipped } = plan([theirs], {
      timeOff: [{ employeeId: "gone", startsOn: TARGET, endsOn: TARGET }],
    });
    expect(skipped.map(({ reason }) => reason)).toEqual(["inactive"]);
  });

  test("time off counts on its first and last day, and only for that person", () => {
    const days = ["2026-12-21", "2026-12-22", "2026-12-23", "2026-12-24"];
    const { shifts, skipped } = plan(
      days.flatMap((day) => [
        shift(day, "10:00", "14:00"),
        shift(day, "10:00", "14:00", { employeeId: "ben" }),
      ]),
      {
        timeOff: [
          { employeeId: "ana", startsOn: "2026-12-29", endsOn: "2026-12-30" },
        ],
      },
    );
    expect(skipped).toEqual([
      { employeeId: "ana", day: "2026-12-29", reason: "time_off" },
      { employeeId: "ana", day: "2026-12-30", reason: "time_off" },
    ]);
    expect(shifts).toHaveLength(6);
  });

  test("time off in the source week does not matter", () => {
    const { shifts, skipped } = plan([shift(SOURCE, "10:00", "14:00")], {
      timeOff: [{ employeeId: "ana", startsOn: SOURCE, endsOn: "2026-12-27" }],
    });
    expect(shifts).toHaveLength(1);
    expect(skipped).toEqual([]);
  });

  test("two skipped shifts on one day are listed twice", () => {
    const { skipped } = plan([
      shift(SOURCE, "09:00", "12:00", { employeeId: "gone" }),
      shift(SOURCE, "15:00", "18:00", { employeeId: "gone" }),
    ]);
    expect(skipped).toHaveLength(2);
  });

  test("an unknown employee is a mistake in the caller", () => {
    const theirs = shift(SOURCE, "10:00", "18:00", { employeeId: "unknown" });
    expect(() => plan([theirs])).toThrow(/unknown employee/);
  });

  test("a shift over midnight on the last day keeps its end", () => {
    const sundayNight = shift("2026-12-27", "20:00", "02:00", {
      endDay: "2026-12-28",
    });
    expect(plan([sundayNight]).shifts).toEqual([
      {
        employeeId: "ana",
        startsAt: zonedTimeToUtc("2027-01-03", "20:00", NEW_YORK),
        endsAt: zonedTimeToUtc("2027-01-04", "02:00", NEW_YORK),
        breakMinutes: 0,
      },
    ]);
  });
});

describe("into a week where the clocks change", () => {
  test.each([
    ["forward", "2027-03-01", "2027-03-08", "2027-03-14T14:00:00Z", 7],
    ["back", "2027-10-25", "2027-11-01", "2027-11-07T15:00:00Z", 9],
  ])(
    "%s: clock times stay the same",
    (_name, sourceWeekStart, targetWeekStart, sundayStart, nightHours) => {
      const saturday = addDays(sourceWeekStart, 5);
      const sunday = addDays(sourceWeekStart, 6);
      const { shifts } = plan(
        [
          shift(saturday, "20:00", "04:00", { endDay: sunday }),
          shift(sunday, "10:00", "18:00", { employeeId: "ben" }),
        ],
        { sourceWeekStart, targetWeekStart },
      );
      const [night, day] = shifts;
      expect(day.startsAt).toEqual(new Date(sundayStart));
      expect(shiftMinutes(day)).toBe(8 * 60);
      // The clocks change during the night shift, so its real length changes.
      expect(utcToZoned(night.startsAt, NEW_YORK).time).toBe("20:00");
      expect(utcToZoned(night.endsAt, NEW_YORK).time).toBe("04:00");
      expect(shiftMinutes(night)).toBe(nightHours * 60);
    },
  );
});

describe("withoutBlockedShifts", () => {
  /** What the checks need besides the plan. Nothing here causes an error. */
  const rows = {
    settings: {
      timeZone: NEW_YORK,
      weekStartsOn: 1,
      overtimeWeeklyHours: 40,
      minRestHours: 10,
    },
    openingHours: [],
    availability: [],
    timeOff: [],
    employees,
    shifts: [] as ScheduleShift[],
  };
  const FORWARD = {
    sourceWeekStart: "2027-03-01",
    targetWeekStart: "2027-03-08",
  };
  const BACK = { sourceWeekStart: "2027-10-25", targetWeekStart: "2027-11-01" };

  test("a plan without problems stays the same, warnings or not", () => {
    // Closed all week and nobody available: warnings, which never stop a copy.
    const planned = plan([
      shift(SOURCE, "10:00", "18:00"),
      shift(SOURCE, "12:00", "16:00", { employeeId: null }),
      shift(SOURCE, "10:00", "18:00", { employeeId: "gone" }),
    ]);
    expect(withoutBlockedShifts(planned, rows)).toStrictEqual(planned);
  });

  test("a saved overnight shift can reach into the week's first morning", () => {
    const planned = plan([
      shift(SOURCE, "05:00", "09:00"),
      shift(SOURCE, "05:00", "09:00", { employeeId: "ben" }),
    ]);
    const sundayNight = shift("2026-12-27", "22:00", "06:00", {
      endDay: TARGET,
    });
    const { shifts, skipped } = withoutBlockedShifts(planned, {
      ...rows,
      shifts: [sundayNight],
    });
    expect(shifts.map(({ employeeId }) => employeeId)).toEqual(["ben"]);
    expect(skipped).toEqual([
      { employeeId: "ana", day: TARGET, reason: "overlap" },
    ]);
  });

  test("a copied overnight shift can reach into the week after", () => {
    const planned = plan([
      shift("2026-12-27", "22:00", "06:00", { endDay: "2026-12-28" }),
    ]);
    const { shifts, skipped } = withoutBlockedShifts(planned, {
      ...rows,
      shifts: [shift("2027-01-04", "05:00", "09:00")],
    });
    expect(shifts).toEqual([]);
    expect(skipped).toEqual([
      { employeeId: "ana", day: "2027-01-03", reason: "overlap" },
    ]);
  });

  test("a shift that would end before it starts, when an hour is skipped", () => {
    // 2:30 never happens on March 14 and becomes 3:30, after the end at 3.
    const planned = plan(
      [
        shift("2027-03-07", "02:30", "03:00"),
        shift("2027-03-07", "02:30", "03:00", { employeeId: null }),
        shift("2027-03-07", "10:00", "14:00"),
      ],
      FORWARD,
    );
    expect(planned.shifts).toHaveLength(3);
    const { shifts, skipped } = withoutBlockedShifts(planned, rows);
    expect(shifts).toHaveLength(1);
    expect(skipped).toEqual([
      { employeeId: "ana", day: "2027-03-14", reason: "invalid_range" },
      { employeeId: null, day: "2027-03-14", reason: "invalid_range" },
    ]);
  });

  test("two copied shifts that run into each other are both left out", () => {
    // The first one's end, 2:30, becomes 3:30. Jambo does not pick a winner.
    const planned = plan(
      [
        shift("2027-03-06", "22:00", "02:30", { endDay: "2027-03-07" }),
        shift("2027-03-07", "03:00", "07:00"),
      ],
      FORWARD,
    );
    const { shifts, skipped } = withoutBlockedShifts(planned, rows);
    expect(shifts).toEqual([]);
    expect(skipped).toEqual([
      { employeeId: "ana", day: "2027-03-13", reason: "overlap" },
      { employeeId: "ana", day: "2027-03-14", reason: "overlap" },
    ]);
  });

  test("a 16-hour night gets too long when the clocks go back", () => {
    const planned = plan(
      [shift("2027-10-30", "16:00", "08:00", { endDay: "2027-10-31" })],
      BACK,
    );
    expect(withoutBlockedShifts(planned, rows)).toEqual({
      shifts: [],
      skipped: [
        { employeeId: "ana", day: "2027-11-06", reason: "invalid_range" },
      ],
    });
  });

  test("keeps what was skipped before", () => {
    const planned = plan(
      [
        shift("2027-03-07", "10:00", "14:00", { employeeId: "gone" }),
        shift("2027-03-07", "02:30", "03:00"),
      ],
      FORWARD,
    );
    const { skipped } = withoutBlockedShifts(planned, rows);
    expect(skipped.map(({ reason }) => reason)).toEqual([
      "inactive",
      "invalid_range",
    ]);
  });
});

describe.each([
  ["a Monday", "2026-12-21"],
  ["a Saturday", "2026-12-26"],
  ["a Sunday", "2026-12-27"],
  // The clocks change on the last day of the week being copied.
  ["the week the clocks go forward", "2027-03-10"],
  ["the week the clocks go back", "2027-11-03"],
  // The clocks change on the last day of the empty week.
  ["the week before they go forward", "2027-03-03"],
  ["the week before they go back", "2027-10-27"],
])("the seeded demo store, seeded on %s (%s)", (_name, seedDay) => {
  const northside: DemoStoreFacts = {
    storeId: demoStores.northside.storeId,
    timeZone: NEW_YORK,
    weekStartsOn: 1,
    openingHours: [0, 1, 2, 3, 4, 5, 6].map((weekday) => ({
      weekday,
      opensAt: weekday === 0 ? "11:00" : "10:00",
      closesAt: weekday === 0 ? "18:00" : "20:00",
      isClosed: false,
    })),
  };
  const built = buildDemoSchedule("northside", seedDay, northside);
  const { thisWeekStart, emptyWeekStart } = demoWeeks(seedDay, 1);
  const { shifts, skipped } = planWeekCopy({
    // Last week's shifts are in here too, and must be left out.
    sourceShifts: built.shifts.map((row, index) => ({
      id: `shift-${index}`,
      employeeId: row.employee_id,
      startsAt: new Date(row.starts_at),
      endsAt: new Date(row.ends_at),
      breakMinutes: row.break_minutes,
    })),
    sourceWeekStart: thisWeekStart,
    targetWeekStart: emptyWeekStart,
    employees: built.employees.map((row) => ({
      id: row.id,
      isActive: row.is_active,
      maxWeeklyHours: row.max_weekly_hours,
    })),
    timeOff: built.timeOff.map((row) => ({
      employeeId: row.employee_id,
      startsOn: row.starts_on,
      endsOn: row.ends_on,
    })),
    settings,
  });

  test("skips only Lena's Thursday and Friday", () => {
    const lena = demoEmployees.lena.id;
    expect(skipped).toEqual([
      {
        employeeId: lena,
        day: addDays(emptyWeekStart, 3),
        reason: "time_off",
      },
      {
        employeeId: lena,
        day: addDays(emptyWeekStart, 4),
        reason: "time_off",
      },
    ]);
  });

  test("copies the other 22 of the 24 shifts", () => {
    expect(shifts).toHaveLength(22);
    // The week template: 3, 3, 4, 4, 4, 4 and 2 shifts, less Lena's two.
    const perDay = [0, 1, 2, 3, 4, 5, 6].map(
      (offset) =>
        shifts.filter(
          ({ startsAt }) =>
            utcToZoned(startsAt, NEW_YORK).day ===
            addDays(emptyWeekStart, offset),
        ).length,
    );
    expect(perDay).toEqual([3, 3, 4, 3, 3, 4, 2]);
  });

  test("Sunday is still 11 AM to 6 PM", () => {
    const sunday = shifts.slice(-2);
    for (const { startsAt, endsAt, breakMinutes } of sunday) {
      expect(utcToZoned(startsAt, NEW_YORK).time).toBe("11:00");
      expect(utcToZoned(endsAt, NEW_YORK).time).toBe("18:00");
      expect(breakMinutes).toBe(30);
    }
  });
});
