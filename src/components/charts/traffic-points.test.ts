import { describe, expect, test } from "vitest";
import { hourTicks, tickLabel, trafficPoints } from "./traffic-points";

describe("trafficPoints", () => {
  test("puts each hour in the middle of its hour, from opening to closing", () => {
    const { points, opens, closes } = trafficPoints([
      { time: "10:00", value: 6 },
      { time: "11:00", value: 8 },
    ]);
    expect(points.map(({ minute }) => minute)).toEqual([630, 690]);
    expect([opens, closes]).toEqual([600, 720]);
  });

  test("the first of two equally busy hours is the peak", () => {
    const { peak } = trafficPoints([
      { time: "12:00", value: 13 },
      { time: "13:00", value: 14 },
      { time: "14:00", value: 14 },
    ]);
    expect(peak).toEqual({ minute: 810, value: 14 });
  });

  test("has no peak without a forecast", () => {
    expect(trafficPoints([{ time: "12:00", value: null }]).peak).toBeNull();
    expect(trafficPoints([]).peak).toBeNull();
  });
});

describe("the labels under the line", () => {
  test("are evenly spaced and end at closing time when it fits", () => {
    expect(hourTicks(600, 1200).map(tickLabel)).toEqual([
      "10am",
      "12pm",
      "2pm",
      "4pm",
      "6pm",
      "8pm",
    ]);
  });

  test("name every hour of a short day", () => {
    expect(hourTicks(720, 960).map(tickLabel)).toEqual([
      "12pm",
      "1pm",
      "2pm",
      "3pm",
      "4pm",
    ]);
  });

  test("midnight at the end of the day is a label too", () => {
    expect(tickLabel(1440)).toBe("12am");
  });
});
