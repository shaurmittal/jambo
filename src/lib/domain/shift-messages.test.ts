import { describe, expect, test } from "vitest";
import { checkShift, shiftErrorCodes, shiftWarningCodes } from "./shift-checks";
import {
  firstName,
  shiftErrorMessage,
  shiftWarningMessage,
  type ShiftMessageContext,
} from "./shift-messages";

const sam: ShiftMessageContext = {
  name: "Sam",
  maxWeeklyHours: 24,
  overtimeWeeklyHours: 40,
  minRestHours: 10,
};

// These loops are what fails when a code is added without a message.
const everyMessage = [
  ...shiftErrorCodes.map(
    (code) =>
      [
        code,
        (context: ShiftMessageContext) => shiftErrorMessage(code, context),
      ] as const,
  ),
  ...shiftWarningCodes.map(
    (code) =>
      [
        code,
        (context: ShiftMessageContext) => shiftWarningMessage(code, context),
      ] as const,
  ),
];

describe.each(everyMessage)("%s", (code, message) => {
  test.each([
    ["with everything known", sam],
    ["with nothing known", { name: null }],
  ])("is one plain sentence %s", (_name, context) => {
    const text = message(context);
    expect(text).toMatch(/^[A-Z][^.]*\.$/);
    expect(text).not.toMatch(/undefined|null|NaN|_/);
    expect(text).not.toBe(code);
  });
});

test("the errors", () => {
  expect(
    shiftErrorCodes.map((code) => [code, shiftErrorMessage(code, sam)]),
  ).toEqual([
    [
      "invalid_range",
      "A shift must end after it starts, last 16 hours at most and be longer than its break.",
    ],
    ["overlap", "Sam already has a shift then."],
    ["time_off", "Sam has time off that day."],
    ["inactive", "Sam is deactivated."],
  ]);
});

test("the warnings", () => {
  expect(
    shiftWarningCodes.map((code) => [code, shiftWarningMessage(code, sam)]),
  ).toEqual([
    ["outside_availability", "Sam isn't available for all of this shift."],
    ["over_max_hours", "This puts Sam over their 24-hour week."],
    ["overtime", "This puts Sam over 40 hours that week."],
    [
      "short_rest",
      "Sam gets less than 10 hours of rest next to another shift.",
    ],
    [
      "outside_store_hours",
      "This shift is more than an hour outside opening hours, or the store is closed that day.",
    ],
  ]);
});

test("the numbers come from the context", () => {
  const other = {
    name: "Lena",
    maxWeeklyHours: 37.5,
    overtimeWeeklyHours: 44,
    minRestHours: 1,
  };
  expect(shiftWarningMessage("over_max_hours", other)).toBe(
    "This puts Lena over their 37.5-hour week.",
  );
  expect(shiftWarningMessage("overtime", other)).toBe(
    "This puts Lena over 44 hours that week.",
  );
  expect(shiftWarningMessage("short_rest", other)).toBe(
    "Lena gets less than 1 hour of rest next to another shift.",
  );
});

test("a number that is not known is left out, never made up", () => {
  for (const code of ["over_max_hours", "overtime", "short_rest"] as const) {
    expect(shiftWarningMessage(code, { name: "Sam" })).not.toMatch(/\d/);
  }
});

test("the 16 hours in the message is the limit the check uses", () => {
  const errorsFor = (minutes: number) =>
    checkShift(
      {
        id: "s1",
        employeeId: null,
        startsAt: new Date("2026-12-26T10:00:00Z"),
        endsAt: new Date(Date.UTC(2026, 11, 26, 10, minutes)),
        breakMinutes: 0,
      },
      {
        settings: {
          timeZone: "UTC",
          weekStartsOn: 1,
          overtimeWeeklyHours: 40,
          minRestHours: 10,
        },
        openingHours: [],
        employee: null,
        employeeShifts: [],
        availability: [],
        timeOff: [],
      },
    ).errors;
  expect(errorsFor(16 * 60)).toEqual([]);
  expect(errorsFor(16 * 60 + 1)).toEqual(["invalid_range"]);
});

test.each([
  ["Sam Carter", "Sam"],
  ["Sam", "Sam"],
  ["  Ana Maria  de la Cruz ", "Ana"],
  ["Élodie Østergård", "Élodie"],
  ["", ""],
  ["   ", ""],
])("the first name of %j is %j", (fullName, expected) => {
  expect(firstName(fullName)).toBe(expected);
});
