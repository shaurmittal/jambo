import { describe, expect, test } from "vitest";
import { openAvailability } from "@/lib/domain/availability-form";
import {
  addTimeOffSchema,
  employeeFormSchema,
  NAME_MAX_LENGTH,
  REASON_MAX_LENGTH,
  removeTimeOffSchema,
  ROLE_MAX_LENGTH,
  saveEmployeeSchema,
  setEmployeeActiveSchema,
  timeOffFormSchema,
  type EmployeeFormInput,
} from "./team-schema";

const ID = "11111111-1111-4111-8111-1111111111e1";
const TODAY = "2026-12-26";
const PLAIN =
  /^(Type|Keep|Choose|Use|An hourly|These days|Time off|Write) .*\.$/;

const sam: EmployeeFormInput = {
  fullName: "Sam Carter",
  roleTitle: "Sales associate",
  hourlyRate: "18.00",
  maxWeeklyHours: "24",
  color: "success",
  availability: openAvailability([]),
};

/** Sam's week with Monday changed. */
const monday = (day: unknown) => ({
  availability: sam.availability.map((saved, weekday) =>
    weekday === 1 ? day : saved,
  ),
});
const hours = (...windows: unknown[]) => ({ kind: "hours", windows });

const messages = (input: unknown) =>
  employeeFormSchema
    .safeParse(input)
    .error?.issues.map(({ message }) => message);

describe("employeeFormSchema", () => {
  test("turns typed text into cents and hours, and trims", () => {
    expect(
      employeeFormSchema.parse({
        ...sam,
        fullName: " Sam Carter ",
        hourlyRate: "$21.5",
        maxWeeklyHours: " 37.5 ",
      }),
    ).toEqual({
      ...sam,
      hourlyRate: 2150,
      maxWeeklyHours: 37.5,
    });
  });

  test.each([
    ["no name", { fullName: "  " }],
    ["a missing name", { fullName: undefined }],
    ["a long name", { fullName: "x".repeat(NAME_MAX_LENGTH + 1) }],
    ["no role", { roleTitle: "" }],
    ["a long role", { roleTitle: "x".repeat(ROLE_MAX_LENGTH + 1) }],
    ["no rate", { hourlyRate: "" }],
    ["a rate as a number", { hourlyRate: 21.5 }],
    ["a negative rate", { hourlyRate: "-1" }],
    ["a rate that is no amount", { hourlyRate: "lots" }],
    ["an absurd rate", { hourlyRate: "2150" }],
    ["no hours", { maxWeeklyHours: "" }],
    ["zero hours", { maxWeeklyHours: "0" }],
    ["negative hours", { maxWeeklyHours: "-8" }],
    ["more hours than a week has", { maxWeeklyHours: "168.25" }],
    ["hours the database would round", { maxWeeklyHours: "37.125" }],
    ["hours that are no number", { maxWeeklyHours: "NaN" }],
    ["a color that is not a token", { color: "#ff0000" }],
    ["too few days", { availability: sam.availability.slice(1) }],
    [
      "an unknown choice for a day",
      monday({ ...sam.availability[1], kind: "maybe" }),
    ],
    ["hours without any", monday(hours())],
    ["an end before the start", monday(hours({ from: "17:00", to: "09:00" }))],
    ["equal times", monday(hours({ from: "09:00", to: "09:00" }))],
    ["an odd time", monday(hours({ from: "09:10", to: "17:00" }))],
    ["an end that is no time", monday(hours({ from: "09:00", to: "25:00" }))],
    [
      "endless hours",
      monday(hours(...Array(11).fill({ from: "09:00", to: "17:00" }))),
    ],
  ])("refuses %s, in plain words", (_name, change) => {
    const found = messages({ ...sam, ...change });
    expect(found).toHaveLength(1);
    expect(found?.[0]).toMatch(PLAIN);
  });

  test("hours behind another choice are not checked, because they are not saved", () => {
    const day = { kind: "off", windows: [{ from: "17:00", to: "09:00" }] };
    expect(messages({ ...sam, ...monday(day) })).toBeUndefined();
  });

  test("a wrong time is reported on its own field", () => {
    const day = hours(
      { from: "09:00", to: "12:00" },
      { from: "17:00", to: "13:00" },
    );
    const result = employeeFormSchema.safeParse({ ...sam, ...monday(day) });
    expect(result.error?.issues[0].path).toEqual([
      "availability",
      1,
      "windows",
      1,
      "to",
    ]);
  });

  test.each([undefined, null, "text", 4])("refuses %s", (input) => {
    expect(messages(input)).toEqual(["Fill in the person's details."]);
  });
});

describe("the actions' schemas", () => {
  test("saving needs to know who, or that it is somebody new", () => {
    expect(saveEmployeeSchema.safeParse(sam).success).toBe(false);
    expect(
      saveEmployeeSchema.safeParse({ ...sam, employeeId: null }).success,
    ).toBe(true);
    expect(
      saveEmployeeSchema.safeParse({ ...sam, employeeId: ID }).success,
    ).toBe(true);
    expect(
      saveEmployeeSchema.safeParse({ ...sam, employeeId: "sam" }).success,
    ).toBe(false);
  });

  test("the others need an id and nothing else", () => {
    const off = { employeeId: ID, isActive: false };
    expect(setEmployeeActiveSchema.parse(off)).toEqual(off);
    expect(setEmployeeActiveSchema.safeParse(undefined).success).toBe(false);
    expect(removeTimeOffSchema.parse({ timeOffId: ID })).toEqual({
      timeOffId: ID,
    });
    expect(removeTimeOffSchema.safeParse({ timeOffId: "1" }).success).toBe(
      false,
    );
  });
});

describe("time off", () => {
  const days = { startsOn: "2026-12-31", endsOn: "2027-01-01", reason: "" };

  test("takes one day or several, with or without a reason", () => {
    const form = timeOffFormSchema(TODAY);
    expect(form.parse(days)).toEqual(days);
    const one = { ...days, endsOn: days.startsOn, reason: " Trip " };
    expect(form.parse(one)).toEqual({ ...one, reason: "Trip" });
  });

  test.each([
    ["no first day", { startsOn: "" }],
    ["no last day", { endsOn: "" }],
    ["a day that does not exist", { startsOn: "2026-02-30" }],
    ["an end before the start", { endsOn: "2026-12-30" }],
    ["days that are over", { startsOn: "2026-12-01", endsOn: "2026-12-02" }],
    ["a wrong year", { endsOn: "2036-12-31" }],
    ["a long reason", { reason: "x".repeat(REASON_MAX_LENGTH + 1) }],
  ])("refuses %s, in plain words, in the form and the action", (_, change) => {
    for (const schema of [timeOffFormSchema, addTimeOffSchema]) {
      const input = { timeOffId: ID, employeeId: ID, ...days, ...change };
      const issues = schema(TODAY).safeParse(input).error?.issues;
      expect(issues).toHaveLength(1);
      expect(issues?.[0].message).toMatch(PLAIN);
    }
  });
});
