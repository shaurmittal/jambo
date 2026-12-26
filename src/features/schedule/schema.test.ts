import { describe, expect, test } from "vitest";
import {
  createShiftSchema,
  deleteShiftSchema,
  NOTE_MAX_LENGTH,
  shiftFormSchema,
  updateShiftSchema,
} from "./schema";

const ID = "11111111-1111-4111-8111-1111111111e1";
const valid = {
  employeeId: ID,
  day: "2026-12-26",
  start: "10:00",
  end: "18:15",
  breakMinutes: 30,
  note: "",
};

const messages = (input: unknown) =>
  shiftFormSchema.safeParse(input).error?.issues.map(({ message }) => message);

describe("shiftFormSchema", () => {
  test("accepts a shift, and an open one", () => {
    expect(shiftFormSchema.parse(valid)).toEqual(valid);
    const open = { ...valid, employeeId: null };
    expect(shiftFormSchema.parse(open)).toEqual(open);
  });

  test("trims the note", () => {
    expect(shiftFormSchema.parse({ ...valid, note: " Keys \n" }).note).toBe(
      "Keys",
    );
  });

  test("drops anything it does not know, such as a store", () => {
    expect(shiftFormSchema.parse({ ...valid, storeId: ID })).toEqual(valid);
  });

  test.each([
    ["nobody chosen", { employeeId: undefined }],
    ["an employee that is not an id", { employeeId: "sam" }],
    ["a day that does not exist", { day: "2027-02-30" }],
    ["a day no page can show", { day: "9999-12-31" }],
    ["a time off the quarter hours", { start: "10:05" }],
    ["24:00", { end: "24:00" }],
    ["no time", { end: undefined }],
    ["a break off the quarter hours", { breakMinutes: 20 }],
    ["a negative break", { breakMinutes: -15 }],
    ["a break that is not a number", { breakMinutes: Number.NaN }],
    ["a break as text", { breakMinutes: "30" }],
    ["a long note", { note: "x".repeat(NOTE_MAX_LENGTH + 1) }],
    ["no note at all", { note: undefined }],
  ])("refuses %s, in plain words", (_name, change) => {
    const found = messages({ ...valid, ...change });
    expect(found).toHaveLength(1);
    expect(found?.[0]).toMatch(/^(Choose|Keep|Write) .*\.$/);
  });

  test.each([undefined, null, "text", 4])("refuses %s", (input) => {
    expect(messages(input)).toEqual(["Fill in the shift."]);
  });
});

describe("the actions' schemas", () => {
  test.each([createShiftSchema, updateShiftSchema])(
    "saving needs a shift id as well",
    (schema) => {
      expect(schema.safeParse(valid).success).toBe(false);
      expect(schema.parse({ ...valid, shiftId: ID }).shiftId).toBe(ID);
    },
  );

  test("deleting needs only the shift id", () => {
    expect(deleteShiftSchema.parse({ shiftId: ID })).toEqual({ shiftId: ID });
    expect(deleteShiftSchema.safeParse({ shiftId: "1" }).success).toBe(false);
    expect(deleteShiftSchema.safeParse(undefined).success).toBe(false);
  });
});
