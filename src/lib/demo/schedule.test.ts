import { describe, expect, test } from "vitest";
import { addDays, weekDays, weekdayOf } from "../time/calendar-day";
import { utcToZoned } from "../time/zoned";
import { demoAccounts, demoStores } from "./accounts";
import {
  buildDemoSchedule,
  demoEmployees,
  demoWeeks,
  type DemoSchedule,
  type DemoStoreFacts,
} from "./schedule";

// The expected dates and numbers in this file are written out by hand from
// "The demo store" in docs/04-phase-1.md, not worked out by the code under test.
const MONDAY = "2026-12-21";
const WEDNESDAY = "2026-12-23";
const FRIDAY = "2026-12-25";
const SATURDAY = "2026-12-26";
const SUNDAY = "2026-12-27";
// The clocks change on the Sunday of these two weeks.
const CLOCKS_FORWARD = "2027-03-10";
const CLOCKS_BACK = "2027-11-03";
const SEED_DAYS = [
  MONDAY,
  WEDNESDAY,
  FRIDAY,
  SATURDAY,
  SUNDAY,
  CLOCKS_FORWARD,
  CLOCKS_BACK,
];

const openingHours = (
  weekday: [opensAt: string, closesAt: string],
  sunday: [opensAt: string, closesAt: string],
) =>
  [0, 1, 2, 3, 4, 5, 6].map((day) => {
    const [opensAt, closesAt] = day === 0 ? sunday : weekday;
    return { weekday: day, opensAt, closesAt, isClosed: false };
  });

const northside: DemoStoreFacts = {
  storeId: demoStores.northside.storeId,
  timeZone: "America/New_York",
  weekStartsOn: 1,
  // With seconds, which is how the database writes a time.
  openingHours: openingHours(
    ["10:00:00", "20:00:00"],
    ["11:00:00", "18:00:00"],
  ),
};
const lakeshore: DemoStoreFacts = {
  storeId: demoStores.lakeshore.storeId,
  timeZone: "America/Chicago",
  weekStartsOn: 1,
  openingHours: openingHours(
    ["10:00:00", "19:00:00"],
    ["12:00:00", "17:00:00"],
  ),
};

const buildNorthside = (seedDay: string) =>
  buildDemoSchedule("northside", seedDay, northside);
const buildLakeshore = (seedDay: string) =>
  buildDemoSchedule("lakeshore", seedDay, lakeshore);

/** The shifts as a person at the store would read them off the wall. */
function readShifts(built: DemoSchedule, timeZone: string) {
  const names = new Map(built.employees.map((row) => [row.id, row.full_name]));
  return built.shifts.map((shift) => {
    const start = utcToZoned(new Date(shift.starts_at), timeZone);
    const end = utcToZoned(new Date(shift.ends_at), timeZone);
    const minutes =
      (Date.parse(shift.ends_at) - Date.parse(shift.starts_at)) / 60_000;
    return {
      name: names.get(shift.employee_id),
      day: start.day,
      times: `${start.time}-${end.time}`,
      minutes,
      breakMinutes: shift.break_minutes,
    };
  });
}

function readForecast(built: DemoSchedule, timeZone: string) {
  return built.forecast.map((row) => {
    const { day, time } = utcToZoned(new Date(row.hour_start), timeZone);
    return {
      day,
      time,
      expected: row.expected_transactions,
      baseline: row.baseline_transactions,
      cents: row.expected_sales_cents,
    };
  });
}

const sum = (numbers: number[]) => numbers.reduce((a, b) => a + b, 0);

describe("demoWeeks", () => {
  const weekOfDecember21 = {
    storySaturday: "2026-12-26",
    lastWeekStart: "2026-12-14",
    thisWeekStart: "2026-12-21",
    emptyWeekStart: "2026-12-28",
    forecastFrom: "2026-10-26",
    forecastTo: "2027-01-11",
  };

  test.each([MONDAY, WEDNESDAY, FRIDAY])(
    "seeding on %s uses the calendar's current week",
    (seedDay) => {
      expect(demoWeeks(seedDay, 1)).toEqual(weekOfDecember21);
    },
  );

  // On the Saturday itself the shortage begins at noon, and Jambo does not
  // suggest a shift for a time that has begun. So the story moves on a day
  // early, and is always at least a day ahead.
  test.each([SATURDAY, SUNDAY])(
    "seeding on %s uses the week that starts the next Monday",
    (seedDay) => {
      expect(demoWeeks(seedDay, 1)).toEqual({
        storySaturday: "2027-01-02",
        lastWeekStart: "2026-12-21",
        thisWeekStart: "2026-12-28",
        emptyWeekStart: "2027-01-04",
        forecastFrom: "2026-11-02",
        forecastTo: "2027-01-18",
      });
    },
  );

  test.each(SEED_DAYS)(
    "the story Saturday is after the seed day when seeding on %s",
    (seedDay) => {
      const { storySaturday } = demoWeeks(seedDay, 1);
      expect(weekdayOf(storySaturday)).toBe(6);
      expect(storySaturday > seedDay).toBe(true);
      expect(storySaturday <= addDays(seedDay, 7)).toBe(true);
    },
  );

  test("the weeks where the clocks change", () => {
    expect(demoWeeks(CLOCKS_FORWARD, 1)).toEqual({
      storySaturday: "2027-03-13",
      lastWeekStart: "2027-03-01",
      thisWeekStart: "2027-03-08",
      emptyWeekStart: "2027-03-15",
      forecastFrom: "2027-01-11",
      forecastTo: "2027-03-29",
    });
    expect(demoWeeks(CLOCKS_BACK, 1)).toEqual({
      storySaturday: "2027-11-06",
      lastWeekStart: "2027-10-25",
      thisWeekStart: "2027-11-01",
      emptyWeekStart: "2027-11-08",
      forecastFrom: "2027-09-06",
      forecastTo: "2027-11-22",
    });
  });

  test("weeks that start on Sunday", () => {
    for (const seedDay of [MONDAY, WEDNESDAY, FRIDAY]) {
      expect(demoWeeks(seedDay, 0)).toEqual({
        storySaturday: "2026-12-26",
        lastWeekStart: "2026-12-13",
        thisWeekStart: "2026-12-20",
        emptyWeekStart: "2026-12-27",
        forecastFrom: "2026-10-25",
        forecastTo: "2027-01-10",
      });
    }
    // Here the Sunday is already the first day of the story week.
    for (const seedDay of [SATURDAY, SUNDAY]) {
      expect(demoWeeks(seedDay, 0)).toEqual({
        storySaturday: "2027-01-02",
        lastWeekStart: "2026-12-20",
        thisWeekStart: "2026-12-27",
        emptyWeekStart: "2027-01-03",
        forecastFrom: "2026-11-01",
        forecastTo: "2027-01-17",
      });
    }
  });
});

/** Everything the builder says about each employee, in one readable object. */
function readEmployees(built: DemoSchedule) {
  return built.employees.map((employee) => ({
    name: employee.full_name,
    role: employee.role_title,
    cents: built.pay
      .filter((row) => row.employee_id === employee.id)
      .map((row) => row.hourly_rate_cents),
    maxHours: employee.max_weekly_hours,
    color: employee.color,
    active: employee.is_active,
    availability: built.availability
      .filter((row) => row.employee_id === employee.id)
      .map((row) => `${row.weekday} ${row.available_from}-${row.available_to}`)
      .sort(),
  }));
}

describe("Northside Shoes", () => {
  test("has the six employees from the spec", () => {
    expect(readEmployees(buildNorthside(WEDNESDAY))).toEqual([
      {
        name: "Priya Shah",
        role: "Assistant manager",
        cents: [2100],
        maxHours: 40,
        color: "brand",
        active: true,
        availability: [
          "0 00:00-24:00",
          "1 00:00-24:00",
          "2 00:00-24:00",
          "3 00:00-24:00",
          "4 00:00-24:00",
          "5 00:00-24:00",
          "6 00:00-24:00",
        ],
      },
      {
        name: "Diego Ramirez",
        role: "Sales associate",
        cents: [1700],
        maxHours: 36,
        color: "lilac",
        active: true,
        availability: [
          "1 00:00-24:00",
          "2 00:00-24:00",
          "3 00:00-24:00",
          "4 00:00-24:00",
          "5 00:00-24:00",
          "6 00:00-24:00",
        ],
      },
      {
        name: "Marcus Bell",
        role: "Stock and sales",
        cents: [1700],
        maxHours: 32,
        color: "mustard",
        active: true,
        availability: [
          "0 12:00-24:00",
          "1 12:00-24:00",
          "2 12:00-24:00",
          "3 12:00-24:00",
          "4 12:00-24:00",
          "5 12:00-24:00",
          "6 12:00-24:00",
        ],
      },
      {
        name: "Sam Carter",
        role: "Sales associate, part-time",
        cents: [1800],
        maxHours: 24,
        color: "success",
        active: true,
        availability: [
          "1 16:00-24:00",
          "2 16:00-24:00",
          "3 16:00-24:00",
          "4 16:00-24:00",
          "5 16:00-24:00",
          "6 10:00-18:00",
        ],
      },
      {
        name: "Lena Novak",
        role: "Sales associate, part-time",
        cents: [1600],
        maxHours: 20,
        color: "brand",
        active: true,
        availability: [
          "0 00:00-24:00",
          "1 00:00-24:00",
          "2 00:00-24:00",
          "3 00:00-24:00",
          "4 00:00-24:00",
          "5 00:00-24:00",
        ],
      },
      {
        name: "Aisha Khan",
        role: "Sales associate, part-time",
        cents: [1600],
        maxHours: 20,
        color: "lilac",
        active: true,
        availability: [
          "0 00:00-24:00",
          "1 16:00-24:00",
          "2 16:00-24:00",
          "3 16:00-24:00",
          "4 16:00-24:00",
          "5 16:00-24:00",
          "6 00:00-24:00",
        ],
      },
    ]);
  });

  test("the week follows the template, in store time", () => {
    const { thisWeekStart, lastWeekStart } = demoWeeks(WEDNESDAY, 1);
    const shifts = readShifts(buildNorthside(WEDNESDAY), "America/New_York");
    const template = [
      [
        "Priya Shah 10:00-18:00",
        "Marcus Bell 12:00-20:00",
        "Sam Carter 16:00-20:00",
      ],
      [
        "Priya Shah 10:00-18:00",
        "Diego Ramirez 12:00-20:00",
        "Sam Carter 16:00-20:00",
      ],
      [
        "Diego Ramirez 10:00-18:00",
        "Lena Novak 10:00-14:00",
        "Marcus Bell 12:00-20:00",
        "Sam Carter 16:00-20:00",
      ],
      [
        "Priya Shah 10:00-18:00",
        "Lena Novak 10:00-14:00",
        "Marcus Bell 12:00-20:00",
        "Sam Carter 16:00-20:00",
      ],
      [
        "Priya Shah 10:00-18:00",
        "Lena Novak 10:00-14:00",
        "Diego Ramirez 12:00-20:00",
        "Aisha Khan 16:00-20:00",
      ],
      [
        "Priya Shah 10:00-18:00",
        "Diego Ramirez 10:00-18:00",
        "Marcus Bell 12:00-20:00",
        "Aisha Khan 16:00-20:00",
      ],
      ["Lena Novak 11:00-18:00", "Aisha Khan 11:00-18:00"],
    ]; // Monday to Sunday
    for (const weekStart of [lastWeekStart, thisWeekStart]) {
      const byDay = weekDays(weekStart).map((day) =>
        shifts
          .filter((shift) => shift.day === day)
          .map((shift) => `${shift.name} ${shift.times}`),
      );
      expect(byDay).toEqual(template);
    }
  });

  test.each(SEED_DAYS)("the story Saturday when seeding on %s", (seedDay) => {
    const { storySaturday } = demoWeeks(seedDay, 1);
    const shifts = readShifts(buildNorthside(seedDay), "America/New_York");
    expect(
      shifts
        .filter((shift) => shift.day === storySaturday)
        .map((shift) => `${shift.name} ${shift.times}`),
    ).toEqual([
      "Priya Shah 10:00-18:00",
      "Diego Ramirez 10:00-18:00",
      "Marcus Bell 12:00-20:00",
      "Aisha Khan 16:00-20:00",
    ]);
  });

  test("Sam works 16 paid hours this week, and not on the story Saturday", () => {
    const { thisWeekStart, storySaturday } = demoWeeks(WEDNESDAY, 1);
    const days = weekDays(thisWeekStart);
    const shifts = readShifts(
      buildNorthside(WEDNESDAY),
      "America/New_York",
    ).filter(
      (shift) => shift.name === "Sam Carter" && days.includes(shift.day),
    );
    expect(sum(shifts.map((s) => s.minutes - s.breakMinutes))).toBe(16 * 60);
    expect(shifts.map((shift) => shift.day)).not.toContain(storySaturday);
  });

  test.each(SEED_DAYS)("the shifts are sound when seeding on %s", (seedDay) => {
    const weeks = demoWeeks(seedDay, 1);
    const built = buildNorthside(seedDay);
    const shifts = readShifts(built, "America/New_York");
    const countIn = (weekStart: string) =>
      shifts.filter((shift) => weekDays(weekStart).includes(shift.day)).length;

    expect(countIn(weeks.lastWeekStart)).toBe(24);
    expect(countIn(weeks.thisWeekStart)).toBe(24);
    expect(countIn(weeks.emptyWeekStart)).toBe(0);
    expect(shifts).toHaveLength(48);

    const quarterHour = 15 * 60_000;
    for (const row of built.shifts) {
      expect(Date.parse(row.starts_at) % quarterHour).toBe(0);
      expect(Date.parse(row.ends_at) % quarterHour).toBe(0);
      expect(row).toMatchObject({
        store_id: northside.storeId,
        status: "published",
        source: "manual",
        note: null,
      });
    }
    for (const shift of shifts) {
      expect(shift.breakMinutes).toBe(shift.minutes >= 360 ? 30 : 0);
    }

    for (const { id } of built.employees) {
      const own = built.shifts
        .filter((row) => row.employee_id === id)
        .map((row) => [Date.parse(row.starts_at), Date.parse(row.ends_at)])
        .sort(([a], [b]) => a - b);
      for (let i = 1; i < own.length; i++) {
        expect(own[i][0]).toBeGreaterThanOrEqual(own[i - 1][1]);
      }
    }
  });

  test("both weeks were posted at 5 PM, three days before they start", () => {
    const built = buildNorthside(WEDNESDAY);
    // 5 PM in New York in December is 22:00 UTC.
    const lastWeek = "2026-12-11T22:00:00.000Z";
    const thisWeek = "2026-12-18T22:00:00.000Z";
    expect(built.scheduleWeeks).toEqual([
      {
        store_id: northside.storeId,
        week_start_date: "2026-12-14",
        published_at: lastWeek,
        removed_since_published: 0,
      },
      {
        store_id: northside.storeId,
        week_start_date: "2026-12-21",
        published_at: thisWeek,
        removed_since_published: 0,
      },
    ]);
    // Midnight on Monday, December 21 in New York is 05:00 UTC.
    for (const shift of built.shifts) {
      expect(shift.published_at).toBe(
        shift.starts_at < "2026-12-21T05:00:00.000Z" ? lastWeek : thisWeek,
      );
    }
  });

  test("Lena is off on the Thursday and Friday of the empty week", () => {
    expect(buildNorthside(WEDNESDAY).timeOff).toEqual([
      {
        store_id: northside.storeId,
        employee_id: demoEmployees.lena.id,
        starts_on: "2026-12-31",
        ends_on: "2027-01-01",
        reason: "Out of town",
      },
    ]);
  });

  test("the template follows the weekday, also when weeks start on Sunday", () => {
    const built = buildDemoSchedule("northside", WEDNESDAY, {
      ...northside,
      weekStartsOn: 0,
    });
    const shifts = readShifts(built, "America/New_York");
    const on = (day: string) =>
      shifts.filter((s) => s.day === day).map((s) => `${s.name} ${s.times}`);
    expect(on("2026-12-20")).toEqual([
      "Lena Novak 11:00-18:00",
      "Aisha Khan 11:00-18:00",
    ]);
    expect(on("2026-12-26")).toHaveLength(4);
    expect(on("2026-12-27")).toEqual([]);
    expect(built.timeOff[0]).toMatchObject({
      starts_on: "2026-12-31",
      ends_on: "2027-01-01",
    });
  });
});

describe("the Northside forecast", () => {
  const readDay = (seedDay: string, day: string) =>
    readForecast(buildNorthside(seedDay), "America/New_York").filter(
      (row) => row.day === day,
    );

  test.each(SEED_DAYS)("the story Saturday when seeding on %s", (seedDay) => {
    const rows = readDay(seedDay, demoWeeks(seedDay, 1).storySaturday);
    expect(rows.map((r) => [r.time, r.expected, r.baseline])).toEqual([
      ["10:00", 6, 4],
      ["11:00", 8, 6],
      ["12:00", 13, 9],
      ["13:00", 14, 10],
      ["14:00", 14, 10],
      ["15:00", 13, 10],
      ["16:00", 11, 8],
      ["17:00", 9, 6],
      ["18:00", 6, 5],
      ["19:00", 4, 3],
    ]);
    expect(sum(rows.map((row) => row.expected))).toBe(98);
    expect(sum(rows.map((row) => row.baseline))).toBe(71);
  });

  test.each([
    ["Monday", "2026-12-21", 10, [3, 4, 7, 6, 4, 4, 5, 7, 6, 4], 50],
    ["Tuesday", "2026-12-22", 10, [3, 4, 7, 6, 4, 4, 5, 7, 6, 4], 50],
    ["Wednesday", "2026-12-23", 10, [3, 4, 7, 6, 4, 4, 5, 7, 6, 4], 50],
    ["Thursday", "2026-12-24", 10, [3, 4, 7, 6, 4, 4, 5, 7, 6, 4], 50],
    ["Friday", "2026-12-25", 10, [3, 4, 7, 6, 4, 5, 6, 8, 7, 4], 54],
    ["Sunday", "2026-12-27", 11, [6, 8, 8, 8, 8, 8, 6], 52],
    [
      "Saturday before",
      "2026-12-19",
      10,
      [4, 6, 9, 10, 10, 10, 8, 6, 5, 3],
      71,
    ],
    ["Saturday after", "2027-01-02", 10, [4, 6, 9, 10, 10, 10, 8, 6, 5, 3], 71],
  ])("a normal %s", (_name, day, firstHour, transactions, total) => {
    const rows = readDay(WEDNESDAY, day);
    expect(rows.map((row) => row.time)).toEqual(
      transactions.map((_, index) => `${firstHour + index}:00`),
    );
    expect(rows.map((row) => row.expected)).toEqual(transactions);
    expect(rows.map((row) => row.baseline)).toEqual(transactions);
    expect(sum(rows.map((row) => row.expected))).toBe(total);
  });

  test("this week's sales are $38,380 at $95 a sale", () => {
    const { thisWeekStart } = demoWeeks(WEDNESDAY, 1);
    const rows = readForecast(buildNorthside(WEDNESDAY), "America/New_York");
    for (const row of rows) expect(row.cents).toBe(row.expected * 9500);
    const thisWeek = rows.filter((row) =>
      weekDays(thisWeekStart).includes(row.day),
    );
    expect(sum(thisWeek.map((row) => row.expected))).toBe(404);
    expect(sum(thisWeek.map((row) => row.cents))).toBe(38_380_00);
  });

  test.each(SEED_DAYS)(
    "has one row for every open hour and no others when seeding on %s",
    (seedDay) => {
      const { forecastFrom } = demoWeeks(seedDay, 1);
      const built = buildNorthside(seedDay);
      const expected = Array.from({ length: 77 }, (_, index) =>
        addDays(forecastFrom, index),
      ).flatMap((day) => {
        const [first, count] = weekdayOf(day) === 0 ? [11, 7] : [10, 10];
        return Array.from(
          { length: count },
          (_, index) => `${day} ${first + index}:00`,
        );
      });
      expect(
        readForecast(built, "America/New_York").map(
          (row) => `${row.day} ${row.time}`,
        ),
      ).toEqual(expected);
      expect(built.forecast).toHaveLength(737);
      expect(new Set(built.forecast.map((row) => row.hour_start)).size).toBe(
        737,
      );
      for (const row of built.forecast) {
        expect(row).toMatchObject({
          store_id: northside.storeId,
          source: "seed",
          model_version: null,
        });
      }
    },
  );

  test("follows the opening hours it is given", () => {
    const built = buildDemoSchedule("northside", WEDNESDAY, {
      ...northside,
      openingHours: northside.openingHours.map((hours) =>
        hours.weekday === 0
          ? { weekday: 0, opensAt: null, closesAt: null, isClosed: true }
          : { ...hours, closesAt: "19:00:00" },
      ),
    });
    expect(built.forecast).toHaveLength(11 * 6 * 9);
  });

  test("stops when the store is open at an hour it has no number for", () => {
    const openLate = northside.openingHours.map((hours) => ({
      ...hours,
      closesAt: "22:00:00",
    }));
    expect(() =>
      buildDemoSchedule("northside", WEDNESDAY, {
        ...northside,
        openingHours: openLate,
      }),
    ).toThrow(/no demo forecast/i);
  });
});

describe("the days the clocks change", () => {
  test.each([
    // 11 AM is 15:00 UTC in summer time and 16:00 UTC in winter time.
    [CLOCKS_FORWARD, "2027-03-14", "2027-03-14T15:00:00.000Z"],
    [CLOCKS_BACK, "2027-11-07", "2027-11-07T16:00:00.000Z"],
  ])("seeding on %s keeps Sunday on store time", (seedDay, sunday, opens) => {
    const built = buildNorthside(seedDay);
    const shifts = readShifts(built, "America/New_York").filter(
      (shift) => shift.day === sunday,
    );
    expect(shifts.map((s) => [s.name, s.times, s.minutes])).toEqual([
      ["Lena Novak", "11:00-18:00", 7 * 60],
      ["Aisha Khan", "11:00-18:00", 7 * 60],
    ]);
    expect(
      built.shifts.filter((shift) => shift.starts_at === opens),
    ).toHaveLength(2);

    const hours = readForecast(built, "America/New_York").filter(
      (row) => row.day === sunday,
    );
    expect(hours.map((row) => row.time)).toEqual([
      "11:00",
      "12:00",
      "13:00",
      "14:00",
      "15:00",
      "16:00",
      "17:00",
    ]);
  });
});

describe("Lakeshore Outfitters", () => {
  test("has its two employees", () => {
    const built = buildLakeshore(WEDNESDAY);
    expect(readEmployees(built)).toEqual([
      {
        name: "Theo Park",
        role: "Sales associate",
        cents: [1600],
        maxHours: 30,
        color: "success",
        active: true,
        availability: [
          "0 00:00-24:00",
          "2 00:00-24:00",
          "3 00:00-24:00",
          "4 00:00-24:00",
          "5 00:00-24:00",
          "6 00:00-24:00",
        ],
      },
      {
        name: "Jules Tran",
        role: "Store lead",
        cents: [2000],
        maxHours: 40,
        color: "mustard",
        active: true,
        availability: [
          "1 00:00-24:00",
          "2 00:00-24:00",
          "3 00:00-24:00",
          "4 00:00-24:00",
          "5 00:00-24:00",
        ],
      },
    ]);
    // The employee and the person who signs in are the same Theo.
    expect(demoEmployees.theo.loginAccount).toBe("lakeshoreStaff");
    expect(demoEmployees.theo.fullName).toBe(
      demoAccounts.lakeshoreStaff.fullName,
    );
  });

  test("has 7 shifts this week, in Chicago time", () => {
    const built = buildLakeshore(WEDNESDAY);
    const shifts = readShifts(built, "America/Chicago");
    expect(
      shifts.map((s) => `${s.day} ${s.name} ${s.times} ${s.breakMinutes}`),
    ).toEqual([
      "2026-12-21 Jules Tran 10:00-18:00 30",
      "2026-12-22 Jules Tran 10:00-18:00 30",
      "2026-12-23 Jules Tran 10:00-18:00 30",
      "2026-12-24 Jules Tran 10:00-18:00 30",
      "2026-12-25 Jules Tran 10:00-18:00 30",
      "2026-12-26 Theo Park 10:00-18:00 30",
      "2026-12-27 Theo Park 12:00-17:00 0",
    ]);
    // 5 PM in Chicago in December is 23:00 UTC.
    expect(built.scheduleWeeks).toEqual([
      {
        store_id: lakeshore.storeId,
        week_start_date: "2026-12-21",
        published_at: "2026-12-18T23:00:00.000Z",
        removed_since_published: 0,
      },
    ]);
    expect(built.timeOff).toEqual([
      {
        store_id: lakeshore.storeId,
        employee_id: demoEmployees.jules.id,
        starts_on: "2026-12-28",
        ends_on: "2026-12-28",
        reason: "Day off",
      },
    ]);
  });

  test("expects 5 sales in every open hour", () => {
    const rows = readForecast(buildLakeshore(WEDNESDAY), "America/Chicago");
    // Nine hours on six days and five on Sunday, for eleven weeks.
    expect(rows).toHaveLength(11 * (6 * 9 + 5));
    for (const row of rows) {
      expect(row).toMatchObject({ expected: 5, baseline: 5, cents: 40_000 });
    }
    expect(
      rows.filter((row) => row.day === "2026-12-27").map((row) => row.time),
    ).toEqual(["12:00", "13:00", "14:00", "15:00", "16:00"]);
  });
});

describe("running it again", () => {
  test("the same input gives the same rows", () => {
    expect(buildNorthside(WEDNESDAY)).toEqual(buildNorthside(WEDNESDAY));
    expect(buildLakeshore(WEDNESDAY)).toEqual(buildLakeshore(WEDNESDAY));
  });

  test("every day from Monday to Friday gives the same rows", () => {
    expect(buildNorthside(MONDAY)).toEqual(buildNorthside(WEDNESDAY));
    expect(buildNorthside(FRIDAY)).toEqual(buildNorthside(WEDNESDAY));
  });

  test("Saturday and Sunday give the same rows as each other", () => {
    expect(buildNorthside(SUNDAY)).toEqual(buildNorthside(SATURDAY));
  });

  test("Saturday moves everything one week later than Friday", () => {
    const WEEK_MS = 7 * 24 * 60 * 60_000;
    // No clock change between these weeks' shifts, so a week is 7 x 24 hours.
    const later = (instant: string) =>
      new Date(Date.parse(instant) + WEEK_MS).toISOString();
    const friday = buildNorthside(FRIDAY);
    const saturday = buildNorthside(SATURDAY);

    expect(saturday.shifts).toEqual(
      friday.shifts.map((row) => ({
        ...row,
        starts_at: later(row.starts_at),
        ends_at: later(row.ends_at),
        published_at: later(row.published_at),
      })),
    );
    expect(saturday.scheduleWeeks).toEqual(
      friday.scheduleWeeks.map((row) => ({
        ...row,
        week_start_date: addDays(row.week_start_date, 7),
        published_at: later(row.published_at),
      })),
    );
    expect(saturday.timeOff).toEqual(
      friday.timeOff.map((row) => ({
        ...row,
        starts_on: addDays(row.starts_on, 7),
        ends_on: addDays(row.ends_on, 7),
      })),
    );
    // The forecast reaches back over a clock change, so compare store time.
    expect(readForecast(saturday, "America/New_York")).toEqual(
      readForecast(friday, "America/New_York").map((row) => ({
        ...row,
        day: addDays(row.day, 7),
      })),
    );
    expect(saturday.employees).toEqual(friday.employees);
    expect(saturday.pay).toEqual(friday.pay);
    expect(saturday.availability).toEqual(friday.availability);
  });
});
