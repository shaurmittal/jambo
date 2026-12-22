import { describe, expect, test } from "vitest";
import type {
  AvailabilityWindow,
  OpeningHours,
  ScheduleShift,
  TimeOffRange,
} from "@/lib/domain/schedule-types";
import {
  checkAllShifts,
  checkShift,
  type ShiftCheckContext,
} from "@/lib/domain/shift-checks";
import { zonedTimeToUtc } from "@/lib/time/zoned";

const NEW_YORK = "America/New_York";
// December 21, 2026 is a Monday, and the store's week starts on Monday.
const MONDAY = "2026-12-21";
const TUESDAY = "2026-12-22";
const WEDNESDAY = "2026-12-23";
const FRIDAY = "2026-12-25";
const SATURDAY = "2026-12-26";
const SUNDAY = "2026-12-27";

function shift(
  day: string,
  from: string,
  to: string,
  {
    id = "candidate",
    employeeId = "sam" as string | null,
    breakMinutes = 0,
    endDay = day,
  } = {},
): ScheduleShift {
  return {
    id,
    employeeId,
    startsAt: zonedTimeToUtc(day, from, NEW_YORK),
    endsAt: zonedTimeToUtc(endDay, to, NEW_YORK),
    breakMinutes,
  };
}

function open(
  weekday: number,
  opensAt = "10:00:00",
  closesAt = "20:00:00",
): OpeningHours {
  return { weekday, opensAt, closesAt, isClosed: false };
}

function window(
  weekday: number,
  from: string,
  to: string,
  employeeId = "sam",
): AvailabilityWindow {
  return { employeeId, weekday, from, to };
}

const timeOff = (
  startsOn: string,
  endsOn: string,
  employeeId = "sam",
): TimeOffRange => ({ employeeId, startsOn, endsOn });

const everyWeekday = [0, 1, 2, 3, 4, 5, 6];
const allDayEveryDay = everyWeekday.map((day) => window(day, "00:00", "24:00"));

/** A store and a person for whom nothing is wrong. Each test breaks one thing. */
const fine: ShiftCheckContext = {
  settings: {
    timeZone: NEW_YORK,
    weekStartsOn: 1,
    overtimeWeeklyHours: 40,
    minRestHours: 10,
  },
  openingHours: everyWeekday.map((weekday) => open(weekday)),
  employee: { id: "sam", isActive: true, maxWeeklyHours: 60 },
  employeeShifts: [],
  availability: allDayEveryDay,
  timeOff: [],
};

/** The codes that fire, errors and warnings together. */
function codes(
  candidate: ScheduleShift,
  changes: Partial<ShiftCheckContext> = {},
): string[] {
  const { errors, warnings } = checkShift(candidate, { ...fine, ...changes });
  return [...errors, ...warnings];
}

test("a normal shift has no errors and no warnings", () => {
  expect(checkShift(shift(SATURDAY, "10:00", "18:00"), fine)).toEqual({
    errors: [],
    warnings: [],
  });
});

describe("invalid_range", () => {
  test("the end must be after the start", () => {
    expect(codes(shift(SATURDAY, "12:00", "12:00"))).toEqual(["invalid_range"]);
    expect(codes(shift(SATURDAY, "12:00", "10:00"))).toEqual(["invalid_range"]);
    expect(codes(shift(SATURDAY, "12:00", "12:15"))).toEqual([]);
  });

  test("16 hours is the longest shift", () => {
    const wideOpen = { openingHours: [open(6, "00:00", "24:00")] };
    expect(codes(shift(SATURDAY, "06:00", "22:00"), wideOpen)).toEqual([]);
    expect(codes(shift(SATURDAY, "06:00", "22:01"), wideOpen)).toEqual([
      "invalid_range",
    ]);
  });

  test("the break must be shorter than the shift", () => {
    const withBreak = (breakMinutes: number) =>
      shift(SATURDAY, "12:00", "13:00", { breakMinutes });
    expect(codes(withBreak(59))).toEqual([]);
    expect(codes(withBreak(60))).toEqual(["invalid_range"]);
    expect(codes(withBreak(61))).toEqual(["invalid_range"]);
  });

  test("a break cannot be less than nothing", () => {
    const withBreak = (breakMinutes: number) =>
      shift(SATURDAY, "12:00", "13:00", { breakMinutes });
    expect(codes(withBreak(0))).toEqual([]);
    expect(codes(withBreak(-1))).toEqual(["invalid_range"]);
  });

  test("a date that is not a real date is refused", () => {
    const broken = {
      ...shift(SATURDAY, "12:00", "13:00"),
      endsAt: new Date("nonsense"),
    };
    expect(codes(broken)).toEqual(["invalid_range"]);
  });

  test("hides every other problem, because they mean nothing yet", () => {
    const everythingWrong = {
      employee: { id: "sam", isActive: false, maxWeeklyHours: 1 },
      employeeShifts: [shift(SATURDAY, "01:00", "23:00", { id: "other" })],
      availability: [],
      openingHours: [],
      timeOff: [timeOff(SATURDAY, SATURDAY)],
    };
    const tooLong = shift(SATURDAY, "02:00", "22:00");
    expect(checkShift(tooLong, { ...fine, ...everythingWrong })).toEqual({
      errors: ["invalid_range"],
      warnings: [],
    });
  });
});

describe("overlap", () => {
  const noRest = { settings: { ...fine.settings, minRestHours: 0 } };
  const other = (from: string, to: string, id = "other") => ({
    ...noRest,
    employeeShifts: [shift(SATURDAY, from, to, { id })],
  });
  const candidate = shift(SATURDAY, "12:00", "16:00");

  test("fires when the person already has a shift at that time", () => {
    expect(codes(candidate, other("15:45", "20:00"))).toEqual(["overlap"]);
    expect(codes(candidate, other("10:00", "12:15"))).toEqual(["overlap"]);
  });

  test("does not fire for shifts that only touch", () => {
    expect(codes(candidate, other("16:00", "20:00"))).toEqual([]);
    expect(codes(candidate, other("10:00", "12:00"))).toEqual([]);
  });

  test("ignores the saved version of the shift being edited", () => {
    expect(codes(candidate, other("10:00", "14:00", "candidate"))).toEqual([]);
  });
});

describe("time_off", () => {
  const candidate = shift(SATURDAY, "10:00", "18:00");

  test("the first and last day of a range both count", () => {
    const on = (from: string, to: string) =>
      codes(candidate, { timeOff: [timeOff(from, to)] });
    expect(on(SATURDAY, SUNDAY)).toEqual(["time_off"]);
    expect(on(FRIDAY, SATURDAY)).toEqual(["time_off"]);
    expect(on(SATURDAY, SATURDAY)).toEqual(["time_off"]);
    expect(on(WEDNESDAY, FRIDAY)).toEqual([]);
    expect(on(SUNDAY, "2026-12-30")).toEqual([]);
  });

  test("looks at the day the shift starts on, not the day it ends", () => {
    const late = {
      openingHours: everyWeekday.map((day) => open(day, "10:00", "24:00")),
    };
    const pastMidnight = shift(SATURDAY, "20:00", "01:00", { endDay: SUNDAY });
    const off = (day: string) =>
      codes(pastMidnight, { ...late, timeOff: [timeOff(day, day)] });
    expect(off(SATURDAY)).toEqual(["time_off"]);
    expect(off(SUNDAY)).toEqual([]);
  });
});

test("inactive fires for a person who is switched off", () => {
  const employee = { id: "sam", isActive: false, maxWeeklyHours: 60 };
  expect(codes(shift(SATURDAY, "10:00", "18:00"), { employee })).toEqual([
    "inactive",
  ]);
});

describe("outside_availability", () => {
  const during = (
    from: string,
    to: string,
    availability: AvailabilityWindow[],
  ) => codes(shift(SATURDAY, from, to), { availability });
  const outside = ["outside_availability"];

  test("the whole shift must fit, and filling the window exactly is fine", () => {
    const tenToSix = [window(6, "10:00", "18:00")];
    expect(during("10:00", "18:00", tenToSix)).toEqual([]);
    expect(during("09:45", "18:00", tenToSix)).toEqual(outside);
    expect(during("10:00", "18:15", tenToSix)).toEqual(outside);
  });

  test("reads times with and without seconds", () => {
    const evening = [window(6, "16:00:00", "20:00:00")];
    expect(during("16:00", "20:00", evening)).toEqual([]);
    expect(during("15:45", "20:00", evening)).toEqual(outside);
  });

  test("no window for that weekday means unavailable", () => {
    expect(during("10:00", "18:00", [])).toEqual(outside);
    expect(during("10:00", "18:00", [window(5, "00:00", "24:00")])).toEqual(
      outside,
    );
  });

  test("windows that touch or overlap work as one, in any order", () => {
    const touching = [window(6, "14:00", "18:00"), window(6, "10:00", "14:00")];
    const overlapping = [
      window(6, "10:00", "15:00"),
      window(6, "11:00", "12:00"),
      window(6, "14:00", "18:00"),
    ];
    expect(during("10:00", "18:00", touching)).toEqual([]);
    expect(during("10:00", "18:00", overlapping)).toEqual([]);
  });

  test("a hole between two windows is not available", () => {
    const split = [window(6, "10:00", "13:00"), window(6, "14:00", "18:00")];
    expect(during("10:00", "18:00", split)).toEqual(outside);
    expect(during("14:00", "18:00", split)).toEqual([]);
  });

  test("a shift past midnight needs both days", () => {
    const night = shift(FRIDAY, "22:00", "02:00", { endDay: SATURDAY });
    const openLate = {
      openingHours: [open(5, "10:00", "24:00")],
    };
    // Closing at midnight, ending at 2 AM: more than an hour after closing.
    const late = "outside_store_hours";
    const check = (availability: AvailabilityWindow[]) =>
      codes(night, { ...openLate, availability });

    const friday = window(5, "22:00", "24:00");
    const saturday = window(6, "00:00", "02:00");
    expect(check([friday, saturday])).toEqual([late]);
    expect(check([friday])).toEqual([...outside, late]);
    expect(check([saturday])).toEqual([...outside, late]);
    expect(check([friday, window(6, "00:00", "01:45")])).toEqual([
      ...outside,
      late,
    ]);
    expect(check([window(5, "22:00", "23:45"), saturday])).toEqual([
      ...outside,
      late,
    ]);
  });

  test("a shift that ends at midnight does not need the next day", () => {
    const evening = shift(SATURDAY, "16:00", "24:00");
    const openLate = { openingHours: [open(6, "10:00", "24:00")] };
    const availability = [window(6, "16:00", "24:00")];
    expect(codes(evening, { ...openLate, availability })).toEqual([]);
  });
});

describe("over_max_hours and overtime", () => {
  // Monday to Wednesday, 8 paid hours each.
  const threeDays = [MONDAY, TUESDAY, WEDNESDAY].map((day) =>
    shift(day, "10:00", "18:30", { id: day, breakMinutes: 30 }),
  );
  /** Checks a Saturday shift from 10:00 on top of those 24 hours. */
  function saturdayUntil(
    to: string,
    limits: { max?: number; overtime?: number },
    breakMinutes = 0,
  ) {
    return codes(shift(SATURDAY, "10:00", to, { breakMinutes }), {
      employee: {
        id: "sam",
        isActive: true,
        maxWeeklyHours: limits.max ?? 60,
      },
      settings: {
        ...fine.settings,
        overtimeWeeklyHours: limits.overtime ?? 60,
      },
      employeeShifts: threeDays,
    });
  }

  test("over_max_hours: exactly the maximum is fine, more is not", () => {
    expect(saturdayUntil("18:00", { max: 32 })).toEqual([]);
    expect(saturdayUntil("18:15", { max: 32 })).toEqual(["over_max_hours"]);
  });

  test("overtime: exactly the threshold is fine, more is not", () => {
    expect(saturdayUntil("18:00", { overtime: 32 })).toEqual([]);
    expect(saturdayUntil("18:15", { overtime: 32 })).toEqual(["overtime"]);
  });

  test("both fire when both limits are passed", () => {
    expect(saturdayUntil("18:00", { max: 30, overtime: 31 })).toEqual([
      "over_max_hours",
      "overtime",
    ]);
  });

  test("breaks are not counted", () => {
    expect(saturdayUntil("18:30", { max: 32 }, 30)).toEqual([]);
    expect(saturdayUntil("18:30", { max: 32 }, 29)).toEqual(["over_max_hours"]);
  });

  test("computer rounding does not fire it at exactly the maximum", () => {
    // 4.1 hours is 246 minutes, but 4.1 × 60 comes out as 245.99999999999997.
    const employee = { id: "sam", isActive: true, maxWeeklyHours: 4.1 };
    expect(codes(shift(SATURDAY, "10:00", "14:06"), { employee })).toEqual([]);
  });

  test("shifts of other weeks do not count", () => {
    const employee = { id: "sam", isActive: true, maxWeeklyHours: 8 };
    const employeeShifts = [
      shift("2026-12-20", "10:00", "18:00", { id: "sunday before" }),
      shift("2026-12-28", "10:00", "18:00", { id: "monday after" }),
    ];
    const check = (weekStartsOn: number) =>
      codes(shift(SATURDAY, "10:00", "18:00"), {
        employee,
        employeeShifts,
        settings: { ...fine.settings, weekStartsOn },
      });
    expect(check(1)).toEqual([]);
    // With weeks from Sunday, the Sunday before is in the same week.
    expect(check(0)).toEqual(["over_max_hours"]);
  });

  test("an edited shift is counted once", () => {
    const employee = { id: "sam", isActive: true, maxWeeklyHours: 8 };
    const employeeShifts = [shift(SATURDAY, "10:00", "14:00")];
    expect(
      codes(shift(SATURDAY, "10:00", "18:00"), { employee, employeeShifts }),
    ).toEqual([]);
  });
});

describe("short_rest", () => {
  const candidate = shift(SATURDAY, "10:00", "18:00");
  const withShifts = (...employeeShifts: ScheduleShift[]) =>
    codes(candidate, { employeeShifts });
  const wednesday = shift(WEDNESDAY, "10:00", "18:00", { id: "wednesday" });

  test("before the shift: exactly the minimum is fine, less is not", () => {
    const evening = (to: string) =>
      shift(FRIDAY, "16:00", to, { id: "friday", endDay: SATURDAY });
    expect(withShifts(wednesday, evening("00:00"))).toEqual([]);
    expect(withShifts(wednesday, evening("00:15"))).toEqual(["short_rest"]);
  });

  test("after the shift: exactly the minimum is fine, less is not", () => {
    const sunday = (from: string) =>
      shift(SUNDAY, from, "12:00", { id: "sunday" });
    expect(withShifts(wednesday, sunday("04:00"))).toEqual([]);
    expect(withShifts(wednesday, sunday("03:45"))).toEqual(["short_rest"]);
  });

  test("a second shift on the same day counts as short rest", () => {
    const evening = shift(SATURDAY, "18:00", "20:00", { id: "evening" });
    expect(withShifts(evening)).toEqual(["short_rest"]);
  });

  test("an overlapping shift is only an overlap", () => {
    const overlapping = shift(SATURDAY, "17:00", "20:00", { id: "evening" });
    expect(withShifts(overlapping)).toEqual(["overlap"]);
  });
});

describe("outside_store_hours", () => {
  // The store is open 10 AM to 8 PM.
  const outside = ["outside_store_hours"];

  test("up to an hour before opening is fine", () => {
    expect(codes(shift(SATURDAY, "09:00", "14:00"))).toEqual([]);
    expect(codes(shift(SATURDAY, "08:45", "14:00"))).toEqual(outside);
  });

  test("up to an hour after closing is fine", () => {
    expect(codes(shift(SATURDAY, "14:00", "21:00"))).toEqual([]);
    expect(codes(shift(SATURDAY, "14:00", "21:15"))).toEqual(outside);
  });

  test("a shift past midnight is measured against the day it starts on", () => {
    const openingHours = [open(6, "10:00", "24:00"), open(0, "11:00", "18:00")];
    const until = (to: string) =>
      codes(shift(SATURDAY, "18:00", to, { endDay: SUNDAY }), { openingHours });
    expect(until("01:00")).toEqual([]);
    expect(until("01:15")).toEqual(outside);
  });

  test("a day the store is closed", () => {
    const candidate = shift(SATURDAY, "10:00", "18:00");
    const closed = { ...open(6), isClosed: true };
    expect(codes(candidate, { openingHours: [closed] })).toEqual(outside);
    expect(codes(candidate, { openingHours: [open(5)] })).toEqual(outside);
  });
});

describe("an open shift", () => {
  const nobody = {
    employee: null,
    availability: [],
    employeeShifts: [],
  };
  const openShift = (from: string, to: string) =>
    shift(SATURDAY, from, to, { employeeId: null });

  test("is only checked for its length and the store's hours", () => {
    expect(codes(openShift("10:00", "18:00"), nobody)).toEqual([]);
    expect(codes(openShift("08:00", "18:00"), nobody)).toEqual([
      "outside_store_hours",
    ]);
    expect(codes(openShift("18:00", "10:00"), nobody)).toEqual([
      "invalid_range",
    ]);
  });
});

test("several problems come back in the order of the lists", () => {
  const result = checkShift(shift(SATURDAY, "06:00", "18:00"), {
    ...fine,
    settings: { ...fine.settings, overtimeWeeklyHours: 5 },
    employee: { id: "sam", isActive: false, maxWeeklyHours: 5 },
    employeeShifts: [
      shift(SATURDAY, "17:00", "19:00", { id: "overlapping" }),
      shift(FRIDAY, "18:00", "23:00", { id: "the evening before" }),
    ],
    availability: [],
    timeOff: [timeOff(SATURDAY, SATURDAY)],
  });
  expect(result).toEqual({
    errors: ["overlap", "time_off", "inactive"],
    warnings: [
      "outside_availability",
      "over_max_hours",
      "overtime",
      "short_rest",
      "outside_store_hours",
    ],
  });
});

describe("the days the clocks change in 2027", () => {
  test.each(["2027-03-14", "2027-11-07"])(
    "10 AM to 6 PM on %s is a normal 8-hour shift",
    (day) => {
      const candidate = shift(day, "10:00", "18:00");
      const eightHours = { id: "sam", isActive: true, maxWeeklyHours: 8 };
      const sevenHours = { ...eightHours, maxWeeklyHours: 7.75 };
      const tenToSix = [window(0, "10:00", "18:00")];
      const openTenToSix = [open(0, "10:00", "18:00")];
      expect(codes(candidate, { employee: eightHours })).toEqual([]);
      expect(codes(candidate, { employee: sevenHours })).toEqual([
        "over_max_hours",
      ]);
      expect(codes(candidate, { availability: tenToSix })).toEqual([]);
      expect(codes(candidate, { openingHours: openTenToSix })).toEqual([]);
    },
  );

  // 8 PM to 6 AM looks like 10 hours on the clock, which is the minimum.
  test.each([
    ["2027-03-13", "2027-03-14", 9, ["short_rest"]],
    ["2027-11-06", "2027-11-07", 11, []],
  ])(
    "from 8 PM on %s to 6 AM on %s is %i hours of rest",
    (dayBefore, day, hoursOfRest, expected) => {
      const openEarly = { openingHours: [open(0, "06:00", "20:00")] };
      const evening = shift(dayBefore, "12:00", "20:00", { id: "evening" });
      const morning = shift(day, "06:00", "14:00");
      const withRest = (minRestHours: number) =>
        codes(morning, {
          ...openEarly,
          employeeShifts: [evening],
          settings: { ...fine.settings, minRestHours },
        });
      expect(withRest(10)).toEqual(expected);
      expect(withRest(hoursOfRest)).toEqual([]);
      expect(withRest(hoursOfRest + 0.25)).toEqual(["short_rest"]);
    },
  );
});

describe("checkAllShifts", () => {
  const person = (id: string) => ({ id, isActive: true, maxWeeklyHours: 60 });

  test("checks each person against their own shifts, windows and time off", () => {
    const { settings, openingHours } = fine;
    const results = checkAllShifts({
      settings,
      openingHours,
      employees: [person("sam"), person("lena")],
      availability: [...allDayEveryDay, window(6, "12:00", "20:00", "lena")],
      timeOff: [timeOff(FRIDAY, FRIDAY, "sam")],
      shifts: [
        shift(SATURDAY, "10:00", "14:00", { id: "sam 1" }),
        shift(SATURDAY, "13:00", "18:00", { id: "sam 2" }),
        shift(FRIDAY, "10:00", "14:00", { id: "sam off" }),
        shift(SATURDAY, "12:00", "18:00", { id: "lena 1", employeeId: "lena" }),
        shift(FRIDAY, "10:00", "14:00", { id: "lena 2", employeeId: "lena" }),
        shift(SATURDAY, "10:00", "18:00", { id: "open 1", employeeId: null }),
        shift(SATURDAY, "10:00", "21:15", { id: "open 2", employeeId: null }),
      ],
    });
    expect(results).toEqual({
      "sam 1": { errors: ["overlap"], warnings: [] },
      "sam 2": { errors: ["overlap"], warnings: [] },
      "sam off": { errors: ["time_off"], warnings: [] },
      "lena 1": { errors: [], warnings: [] },
      "lena 2": { errors: [], warnings: ["outside_availability"] },
      "open 1": { errors: [], warnings: [] },
      "open 2": { errors: [], warnings: ["outside_store_hours"] },
    });
  });

  test("refuses a shift whose employee is missing from the list", () => {
    const { settings, openingHours, availability } = fine;
    const check = () =>
      checkAllShifts({
        settings,
        openingHours,
        availability,
        timeOff: [],
        employees: [person("lena")],
        shifts: [shift(SATURDAY, "10:00", "14:00")],
      });
    expect(check).toThrow(/employee/);
  });
});
