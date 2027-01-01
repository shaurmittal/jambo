import { describe, expect, test } from "vitest";
import { zonedTimeToUtc } from "@/lib/time/zoned";
import { floorNow, NOBODY_ON } from "./floor-now";
import type { ScheduleShift } from "./schedule-types";

const ZONE = "America/New_York";
const at = (time: string, day = "2026-12-23") =>
  zonedTimeToUtc(day, time, ZONE);

const people = [
  { id: "p", fullName: "Priya Shah" },
  { id: "d", fullName: "Diego Ramirez" },
  { id: "s", fullName: "Sam Carter" },
];
const shift = (
  employeeId: string | null,
  start: string,
  end: string,
): ScheduleShift => ({
  id: `${employeeId} ${start}`,
  employeeId,
  startsAt: at(start),
  endsAt: end === "02:00" ? at(end, "2026-12-24") : at(end),
  breakMinutes: 0,
});
const say = (shifts: ScheduleShift[], time: string, team = people) => {
  const { who, text } = floorNow(shifts, team, at(time), ZONE);
  return who ? `${who} ${text}` : text;
};

const together = [shift("p", "10:00", "18:00"), shift("d", "10:00", "18:00")];

describe("floorNow", () => {
  test("everybody leaves together", () => {
    expect(say(together, "11:00")).toBe("Priya and Diego are on until 6 PM.");
    expect(say([together[0]], "11:00")).toBe("Priya is on until 6 PM.");
  });

  test("somebody joins", () => {
    expect(say([...together, shift("s", "16:00", "20:00")], "11:00")).toBe(
      "Priya and Diego are on now. Sam joins at 4 PM.",
    );
  });

  test("some leave while others stay", () => {
    const shifts = [...together, shift("s", "12:00", "20:00")];
    expect(say(shifts, "13:00")).toBe(
      "Priya, Diego and Sam are on now. Priya and Diego leave at 6 PM.",
    );
    expect(say(shifts, "19:00")).toBe("Sam is on until 8 PM.");
  });

  test("one leaves as another joins", () => {
    const shifts = [
      shift("p", "10:00", "18:00"),
      shift("d", "10:00", "16:00"),
      shift("s", "16:00", "20:00"),
    ];
    expect(say(shifts, "11:00")).toBe(
      "Priya and Diego are on now. Diego leaves and Sam joins at 4 PM.",
    );
  });

  test("a shift has begun at its start and is over at its end", () => {
    expect(say(together, "09:59")).toBe(NOBODY_ON);
    expect(say(together, "10:00")).toBe("Priya and Diego are on until 6 PM.");
    expect(say(together, "18:00")).toBe(NOBODY_ON);
    expect(say([], "11:00")).toBe(NOBODY_ON);
  });

  test("two shifts back to back are one stretch", () => {
    const shifts = [shift("p", "10:00", "14:00"), shift("p", "14:00", "18:00")];
    expect(say(shifts, "11:00")).toBe("Priya is on until 6 PM.");
  });

  test("an open shift has nobody in it", () => {
    expect(say([shift(null, "10:00", "18:00")], "11:00")).toBe(NOBODY_ON);
    expect(say([...together, shift(null, "12:00", "20:00")], "11:00")).toBe(
      "Priya and Diego are on until 6 PM.",
    );
  });

  test("a shift can end after midnight", () => {
    expect(say([shift("p", "20:00", "02:00")], "23:00")).toBe(
      "Priya is on until 2 AM.",
    );
  });

  test("two people with the same first name get their full names", () => {
    const team = [...people, { id: "p2", fullName: "Priya Nair" }];
    expect(say([together[0]], "11:00", team)).toBe(
      "Priya Shah is on until 6 PM.",
    );
  });
});
