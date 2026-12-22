import { describe, expect, test } from "vitest";
import {
  businessDayOf,
  dayBounds,
  hoursOfDay,
  minutesOfTime,
  snapToQuarterHour,
  timeOfMinutes,
  utcToZoned,
  weekBounds,
  zonedTimeToUtc,
} from "./zoned";

// In 2027 the US and Canada move their clocks forward on Sunday, March 14 and
// back on Sunday, November 7, both at 2 AM local time. The expected UTC times
// in this file are worked out by hand, not by the code being tested:
//   New York is UTC-5 in winter and UTC-4 in summer.
//   Chicago is UTC-6 in winter and UTC-5 in summer.
const NEW_YORK = "America/New_York";
const CHICAGO = "America/Chicago";
const NEWFOUNDLAND = "America/St_Johns";
const INDIA = "Asia/Kolkata";

const MINUTE = 60 * 1000;
const QUARTER = 15 * MINUTE;
const HOUR = 60 * MINUTE;

const utc = (text: string) => new Date(text);
const hoursLong = ({ start, end }: { start: Date; end: Date }) =>
  (end.getTime() - start.getTime()) / HOUR;

describe("minutesOfTime", () => {
  test("reads both the short form and the database's form", () => {
    expect(minutesOfTime("00:00")).toBe(0);
    expect(minutesOfTime("10:30")).toBe(630);
    expect(minutesOfTime("10:30:00")).toBe(630);
    expect(minutesOfTime("23:59")).toBe(1439);
  });

  test("24:00 is the end of the day", () => {
    expect(minutesOfTime("24:00")).toBe(1440);
    expect(minutesOfTime("24:00:00")).toBe(1440);
  });

  test.each([
    "25:00",
    "24:01",
    "10:60",
    "10:00:30",
    "9:00",
    "10",
    "10:00 AM",
    "-1:00",
    " 10:00",
    "10:00\n",
    "ten",
    "",
  ])("refuses %j", (time) => {
    expect(() => minutesOfTime(time)).toThrow(/Not a time of day/);
  });
});

describe("timeOfMinutes", () => {
  test("writes HH:MM", () => {
    expect(timeOfMinutes(0)).toBe("00:00");
    expect(timeOfMinutes(545)).toBe("09:05");
    expect(timeOfMinutes(630)).toBe("10:30");
    expect(timeOfMinutes(1440)).toBe("24:00");
  });

  test("undoes minutesOfTime for every minute of the day", () => {
    for (let minutes = 0; minutes <= 1440; minutes += 1) {
      expect(minutesOfTime(timeOfMinutes(minutes))).toBe(minutes);
    }
  });

  test.each([-1, 1441, 10.5, Number.NaN])("refuses %d", (minutes) => {
    expect(() => timeOfMinutes(minutes)).toThrow(/Not minutes of a day/);
  });
});

describe("a 10 AM to 6 PM shift around the clock changes", () => {
  test.each([
    // The day before each change pins the offset on the other side of it.
    [NEW_YORK, "2027-03-13", "2027-03-13T15:00:00Z", "2027-03-13T23:00:00Z"],
    [NEW_YORK, "2027-03-14", "2027-03-14T14:00:00Z", "2027-03-14T22:00:00Z"],
    [NEW_YORK, "2027-11-06", "2027-11-06T14:00:00Z", "2027-11-06T22:00:00Z"],
    [NEW_YORK, "2027-11-07", "2027-11-07T15:00:00Z", "2027-11-07T23:00:00Z"],
    [CHICAGO, "2027-03-13", "2027-03-13T16:00:00Z", "2027-03-14T00:00:00Z"],
    [CHICAGO, "2027-03-14", "2027-03-14T15:00:00Z", "2027-03-14T23:00:00Z"],
    [CHICAGO, "2027-11-06", "2027-11-06T15:00:00Z", "2027-11-06T23:00:00Z"],
    [CHICAGO, "2027-11-07", "2027-11-07T16:00:00Z", "2027-11-08T00:00:00Z"],
  ])("%s on %s", (timeZone, day, expectedStart, expectedEnd) => {
    const start = zonedTimeToUtc(day, "10:00", timeZone);
    const end = zonedTimeToUtc(day, "18:00", timeZone);
    expect(start).toEqual(utc(expectedStart));
    expect(end).toEqual(utc(expectedEnd));
    expect(hoursLong({ start, end })).toBe(8);
    expect(utcToZoned(start, timeZone)).toEqual({
      day,
      time: "10:00",
      minutes: 600,
    });
    expect(utcToZoned(end, timeZone)).toEqual({
      day,
      time: "18:00",
      minutes: 1080,
    });
  });
});

describe("zonedTimeToUtc", () => {
  test("a time in the missing hour moves forward by the size of the jump", () => {
    const at = (time: string, zone: string) =>
      zonedTimeToUtc("2027-03-14", time, zone);
    // 2:30 AM never happens, so it becomes 3:30 AM.
    expect(at("02:30", NEW_YORK)).toEqual(utc("2027-03-14T07:30:00Z"));
    expect(utcToZoned(at("02:30", NEW_YORK), NEW_YORK).time).toBe("03:30");
    expect(at("02:30", CHICAGO)).toEqual(utc("2027-03-14T08:30:00Z"));
    // The edges: 1:59 is the last minute before the jump. 2:00 is missing, so
    // it is the same instant as 3:00.
    expect(at("01:59", NEW_YORK)).toEqual(utc("2027-03-14T06:59:00Z"));
    expect(at("02:00", NEW_YORK)).toEqual(utc("2027-03-14T07:00:00Z"));
    expect(at("03:00", NEW_YORK)).toEqual(utc("2027-03-14T07:00:00Z"));
  });

  test("a time that happens twice takes the first one", () => {
    const at = (time: string, zone: string) =>
      zonedTimeToUtc("2027-11-07", time, zone);
    expect(at("01:30", NEW_YORK)).toEqual(utc("2027-11-07T05:30:00Z"));
    expect(at("01:30", CHICAGO)).toEqual(utc("2027-11-07T06:30:00Z"));
    // The edges: 1:00 is the first repeated minute, and 2:00 happens once.
    expect(at("00:59", NEW_YORK)).toEqual(utc("2027-11-07T04:59:00Z"));
    expect(at("01:00", NEW_YORK)).toEqual(utc("2027-11-07T05:00:00Z"));
    expect(at("02:00", NEW_YORK)).toEqual(utc("2027-11-07T07:00:00Z"));
  });

  test("24:00 is midnight at the start of the next day", () => {
    expect(zonedTimeToUtc("2026-12-31", "24:00", NEW_YORK)).toEqual(
      utc("2027-01-01T05:00:00Z"),
    );
    expect(zonedTimeToUtc("2026-12-31", "24:00:00", NEW_YORK)).toEqual(
      zonedTimeToUtc("2027-01-01", "00:00", NEW_YORK),
    );
    // Midnight at the end of a clock-change day is on the new offset.
    expect(zonedTimeToUtc("2027-03-14", "24:00", NEW_YORK)).toEqual(
      utc("2027-03-15T04:00:00Z"),
    );
    expect(zonedTimeToUtc("2027-11-07", "24:00", NEW_YORK)).toEqual(
      utc("2027-11-08T05:00:00Z"),
    );
  });

  test("Newfoundland, which is half an hour off the UTC hour", () => {
    // UTC-3:30 in winter, UTC-2:30 in summer.
    expect(zonedTimeToUtc("2027-01-15", "10:00", NEWFOUNDLAND)).toEqual(
      utc("2027-01-15T13:30:00Z"),
    );
    expect(zonedTimeToUtc("2027-07-15", "10:00", NEWFOUNDLAND)).toEqual(
      utc("2027-07-15T12:30:00Z"),
    );
    expect(utcToZoned(utc("2027-01-15T13:30:00Z"), NEWFOUNDLAND)).toEqual({
      day: "2027-01-15",
      time: "10:00",
      minutes: 600,
    });
  });

  test("India, which never changes its clocks, and UTC itself", () => {
    for (const day of ["2027-01-15", "2027-03-14", "2027-07-15"]) {
      expect(zonedTimeToUtc(day, "10:00", INDIA)).toEqual(
        utc(`${day}T04:30:00Z`),
      );
      expect(zonedTimeToUtc(day, "10:00", "UTC")).toEqual(
        utc(`${day}T10:00:00Z`),
      );
    }
  });

  test("a zone far ahead of UTC, where the UTC day is the day before", () => {
    // Auckland is UTC+13 in January.
    expect(zonedTimeToUtc("2027-01-15", "10:00", "Pacific/Auckland")).toEqual(
      utc("2027-01-14T21:00:00Z"),
    );
  });

  test("refuses bad input", () => {
    const convert = (day: string, time: string, zone: string) => () =>
      zonedTimeToUtc(day, time, zone);
    expect(convert("2027-02-30", "10:00", NEW_YORK)).toThrow(/calendar day/);
    expect(convert("yesterday", "10:00", NEW_YORK)).toThrow(/calendar day/);
    expect(convert("2027-02-28", "25:00", NEW_YORK)).toThrow(/time of day/);
    expect(convert("2027-02-28", "10:60", NEW_YORK)).toThrow(/time of day/);
    expect(convert("2027-02-28", "ten", NEW_YORK)).toThrow(/time of day/);
    expect(convert("2027-02-28", "10:00", "Mars/Base")).toThrow(/time zone/);
  });
});

describe("utcToZoned", () => {
  test("midnight is 00:00 of the new day, never 24:00", () => {
    expect(utcToZoned(utc("2026-12-27T05:00:00Z"), NEW_YORK)).toEqual({
      day: "2026-12-27",
      time: "00:00",
      minutes: 0,
    });
  });

  test("drops seconds instead of rounding them", () => {
    expect(utcToZoned(utc("2026-12-26T15:07:59.999Z"), NEW_YORK)).toEqual({
      day: "2026-12-26",
      time: "10:07",
      minutes: 607,
    });
  });

  test("both passes of the repeated hour read the same on the clock", () => {
    const first = utcToZoned(utc("2027-11-07T05:30:00Z"), NEW_YORK);
    const second = utcToZoned(utc("2027-11-07T06:30:00Z"), NEW_YORK);
    expect(first.time).toBe("01:30");
    expect(second).toEqual(first);
  });

  test("refuses bad input", () => {
    expect(() => utcToZoned(utc("nonsense"), NEW_YORK)).toThrow();
    expect(() => utcToZoned(utc("2027-01-01T00:00:00Z"), "Mars/Base")).toThrow(
      /time zone/,
    );
  });
});

describe("round trips around the clock changes", () => {
  test.each([NEW_YORK, CHICAGO])("local to UTC and back in %s", (timeZone) => {
    const days = [
      "2027-03-13",
      "2027-03-14",
      "2027-03-15",
      "2027-11-06",
      "2027-11-07",
      "2027-11-08",
    ];
    let checked = 0;
    for (const day of days) {
      for (let minutes = 0; minutes < 1440; minutes += 15) {
        // 2:00 to 2:59 AM does not exist on March 14, so it cannot come back.
        if (day === "2027-03-14" && minutes >= 120 && minutes < 180) continue;
        const time = timeOfMinutes(minutes);
        const back = utcToZoned(zonedTimeToUtc(day, time, timeZone), timeZone);
        expect(back).toEqual({ day, time, minutes });
        checked += 1;
      }
    }
    // Six days of 96 quarter hours, less the four that do not exist.
    expect(checked).toBe(6 * 96 - 4);
  });

  test.each([
    [NEW_YORK, "2027-11-07T06:00:00Z"],
    [CHICAGO, "2027-11-07T07:00:00Z"],
  ])("UTC to local and back in %s", (timeZone, secondPassStart) => {
    // On November 7 the clock shows 1:00 to 1:59 AM twice. "1:30 AM" alone does
    // not say which one is meant, and our rule picks the first. So an instant
    // in the second pass comes back exactly one hour earlier.
    const secondPass = utc(secondPassStart).getTime();
    let inSecondPass = 0;
    for (const [from, to] of [
      ["2027-03-13T00:00:00Z", "2027-03-17T00:00:00Z"],
      ["2027-11-06T00:00:00Z", "2027-11-10T00:00:00Z"],
    ]) {
      for (
        let ms = utc(from).getTime();
        ms < utc(to).getTime();
        ms += QUARTER
      ) {
        const { day, time } = utcToZoned(new Date(ms), timeZone);
        const back = zonedTimeToUtc(day, time, timeZone).getTime();
        const isSecondPass = ms >= secondPass && ms < secondPass + HOUR;
        if (isSecondPass) inSecondPass += 1;
        expect(back).toBe(isSecondPass ? ms - HOUR : ms);
      }
    }
    expect(inSecondPass).toBe(4);
  });
});

describe("businessDayOf", () => {
  test("a shift past midnight belongs to the day it starts on", () => {
    const start = zonedTimeToUtc("2026-12-26", "22:00", NEW_YORK);
    const end = zonedTimeToUtc("2026-12-27", "02:00", NEW_YORK);
    // In UTC the shift already starts on the 27th.
    expect(start).toEqual(utc("2026-12-27T03:00:00Z"));
    expect(businessDayOf(start, NEW_YORK)).toBe("2026-12-26");
    expect(businessDayOf(end, NEW_YORK)).toBe("2026-12-27");
  });
});

describe("dayBounds", () => {
  test("a normal day is 24 hours", () => {
    const bounds = dayBounds("2026-12-26", NEW_YORK);
    expect(bounds).toEqual({
      start: utc("2026-12-26T05:00:00Z"),
      end: utc("2026-12-27T05:00:00Z"),
    });
    expect(hoursLong(bounds)).toBe(24);
    for (const day of ["2027-03-13", "2027-03-15", "2027-11-06", "2027-11-08"])
      expect(hoursLong(dayBounds(day, NEW_YORK))).toBe(24);
  });

  test("23 hours when the clocks go forward, 25 when they go back", () => {
    const spring = dayBounds("2027-03-14", NEW_YORK);
    expect(spring).toEqual({
      start: utc("2027-03-14T05:00:00Z"),
      end: utc("2027-03-15T04:00:00Z"),
    });
    expect(hoursLong(spring)).toBe(23);

    const fall = dayBounds("2027-11-07", NEW_YORK);
    expect(fall).toEqual({
      start: utc("2027-11-07T04:00:00Z"),
      end: utc("2027-11-08T05:00:00Z"),
    });
    expect(hoursLong(fall)).toBe(25);
  });

  test("starts at 1 AM where the missing hour is the one after midnight", () => {
    // Cuba moves its clocks from midnight straight to 1 AM (UTC-5 to UTC-4).
    const { start } = dayBounds("2026-03-08", "America/Havana");
    expect(start).toEqual(utc("2026-03-08T05:00:00Z"));
    expect(utcToZoned(start, "America/Havana")).toEqual({
      day: "2026-03-08",
      time: "01:00",
      minutes: 60,
    });
  });

  test("refuses a day that does not exist", () => {
    expect(() => dayBounds("2027-02-30", NEW_YORK)).toThrow(/calendar day/);
  });
});

describe("weekBounds", () => {
  test("a normal week, across a new year", () => {
    const bounds = weekBounds("2026-12-28", NEW_YORK);
    expect(bounds).toEqual({
      start: utc("2026-12-28T05:00:00Z"),
      end: utc("2027-01-04T05:00:00Z"),
    });
    expect(hoursLong(bounds)).toBe(7 * 24);
  });

  test("an hour shorter or longer when the clocks change", () => {
    // Both weeks start on a Monday, so the change is on their last day.
    expect(weekBounds("2027-03-08", NEW_YORK)).toEqual({
      start: utc("2027-03-08T05:00:00Z"),
      end: utc("2027-03-15T04:00:00Z"),
    });
    expect(weekBounds("2027-11-01", NEW_YORK)).toEqual({
      start: utc("2027-11-01T04:00:00Z"),
      end: utc("2027-11-08T05:00:00Z"),
    });
  });
});

describe("hoursOfDay", () => {
  const times = (day: string, from: string, to: string, zone = NEW_YORK) =>
    hoursOfDay(day, from, to, zone).map((hour) => hour.time);

  // The demo store's hours: 10 AM to 8 PM, and 11 AM to 6 PM on Sundays.
  test.each([
    ["2026-12-26", "2026-12-26T15:00:00Z", "2026-12-26T16:00:00Z"],
    ["2027-03-14", "2027-03-14T14:00:00Z", "2027-03-14T15:00:00Z"],
    ["2027-11-07", "2027-11-07T15:00:00Z", "2027-11-07T16:00:00Z"],
  ])("the demo store's opening hours on %s", (day, tenAm, elevenAm) => {
    const long = hoursOfDay(day, "10:00", "20:00", NEW_YORK);
    expect(long.map((hour) => hour.time)).toEqual([
      "10:00",
      "11:00",
      "12:00",
      "13:00",
      "14:00",
      "15:00",
      "16:00",
      "17:00",
      "18:00",
      "19:00",
    ]);
    long.forEach((hour, index) => {
      const start = utc(tenAm).getTime() + index * HOUR;
      expect(hour.start).toEqual(new Date(start));
      expect(hour.end).toEqual(new Date(start + HOUR));
    });

    const short = hoursOfDay(day, "11:00:00", "18:00:00", NEW_YORK);
    expect(short).toHaveLength(7);
    expect(short[0]).toEqual({
      start: utc(elevenAm),
      end: new Date(utc(elevenAm).getTime() + HOUR),
      time: "11:00",
    });
    expect(short[6].time).toBe("17:00");
  });

  test("includes hours that are only partly inside", () => {
    const hours = times("2026-12-26", "09:30", "17:30");
    expect(hours).toHaveLength(9);
    expect(hours[0]).toBe("09:00");
    expect(hours[8]).toBe("17:00");
    expect(times("2026-12-26", "10:15", "10:30")).toEqual(["10:00"]);
  });

  test("an empty or backwards stretch has no hours", () => {
    expect(times("2026-12-26", "10:00", "10:00")).toEqual([]);
    expect(times("2026-12-26", "10:30", "10:30")).toEqual([]);
    expect(times("2026-12-26", "18:00", "10:00")).toEqual([]);
  });

  test.each([
    ["2026-12-26", 24],
    ["2027-03-14", 23],
    ["2027-11-07", 25],
  ])("a whole day, %s, has %i hours with no gap or overlap", (day, count) => {
    const hours = hoursOfDay(day, "00:00", "24:00", NEW_YORK);
    const bounds = dayBounds(day, NEW_YORK);
    expect(hours).toHaveLength(count);
    expect(hours[0].start).toEqual(bounds.start);
    expect(hours[count - 1].end).toEqual(bounds.end);
    hours.forEach((hour, index) => {
      expect(hoursLong(hour)).toBe(1);
      if (index > 0) expect(hour.start).toEqual(hours[index - 1].end);
    });
  });

  test("leaves out the missing hour and lists the repeated hour twice", () => {
    expect(times("2027-03-14", "00:00", "05:00")).toEqual([
      "00:00",
      "01:00",
      "03:00",
      "04:00",
    ]);
    expect(times("2027-03-14", "02:00", "03:00")).toEqual([]);
    expect(times("2027-11-07", "00:00", "04:00")).toEqual([
      "00:00",
      "01:00",
      "01:00",
      "02:00",
      "03:00",
    ]);
  });

  test("starts at half past the UTC hour in Newfoundland", () => {
    const hours = hoursOfDay("2027-01-15", "10:00", "12:00", NEWFOUNDLAND);
    expect(hours).toEqual([
      {
        start: utc("2027-01-15T13:30:00Z"),
        end: utc("2027-01-15T14:30:00Z"),
        time: "10:00",
      },
      {
        start: utc("2027-01-15T14:30:00Z"),
        end: utc("2027-01-15T15:30:00Z"),
        time: "11:00",
      },
    ]);
  });

  test("refuses bad input, even when the stretch would be empty", () => {
    expect(() => times("2027-02-30", "10:00", "10:00")).toThrow(/calendar day/);
    expect(() => times("2026-12-26", "10:00", "25:00")).toThrow(/time of day/);
    expect(() => times("2026-12-26", "10:00", "11:00", "Mars/Base")).toThrow(
      /time zone/,
    );
  });
});

describe("snapToQuarterHour", () => {
  test.each([
    ["2026-12-26T10:07:00Z", "2026-12-26T10:00:00Z"],
    ["2026-12-26T10:07:29.999Z", "2026-12-26T10:00:00Z"],
    ["2026-12-26T10:07:30Z", "2026-12-26T10:15:00Z"],
    ["2026-12-26T10:08:00Z", "2026-12-26T10:15:00Z"],
    ["2026-12-26T10:15:00Z", "2026-12-26T10:15:00Z"],
    ["2026-12-26T23:55:00Z", "2026-12-27T00:00:00Z"],
  ])("%s becomes %s", (from, to) => {
    expect(snapToQuarterHour(utc(from))).toEqual(utc(to));
  });

  test("lands on a local quarter hour in a half-hour zone too", () => {
    const snapped = snapToQuarterHour(utc("2027-01-15T13:38:00Z"));
    expect(utcToZoned(snapped, NEWFOUNDLAND).time).toBe("10:15");
  });

  test("gives a new Date and leaves the one it was given alone", () => {
    const original = utc("2026-12-26T10:08:00Z");
    snapToQuarterHour(original);
    expect(original).toEqual(utc("2026-12-26T10:08:00Z"));
  });

  test("refuses an invalid date", () => {
    expect(() => snapToQuarterHour(utc("nonsense"))).toThrow(/Not a real date/);
  });
});
