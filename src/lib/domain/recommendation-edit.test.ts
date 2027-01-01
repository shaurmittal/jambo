import { describe, expect, test } from "vitest";
import { demoEmployees } from "@/lib/demo/schedule";
import {
  isSameMarkdown,
  isSameReorder,
  isSameShift,
  parseQuantity,
  shiftTotals,
  weekOfShift,
} from "./recommendation-edit";
import type {
  AddShiftPayload,
  ReorderPayload,
} from "./recommendation-payloads";
import { demoWeekInput, draftShift } from "./test-support/demo-week";

const SATURDAY = "2026-12-26";
const week = demoWeekInput(SATURDAY);

test.each([
  ["0", 0],
  ["4", 4],
  [" 12 ", 12],
  ["999", 999],
  ["1000", null],
  ["", null],
  ["-1", null],
  ["1.5", null],
  ["1e2", null],
  ["two", null],
])("the typed number %j", (typed, expected) => {
  expect(parseQuantity(typed)).toBe(expected);
});

describe("whether anything was changed", () => {
  const shift: AddShiftPayload = {
    employeeId: demoEmployees.sam.id,
    startsAt: "2026-12-26T17:00:00.000Z",
    endsAt: "2026-12-26T21:00:00.000Z",
    breakMinutes: 0,
  };
  const order: ReorderPayload = {
    style: "Shoe",
    supplier: "Maker",
    unitCostCents: 9000,
    sizes: [
      { size: "9", quantity: 4 },
      { size: "10", quantity: 2 },
    ],
    arrivesOn: "2027-01-06",
  };

  test("in a shift", () => {
    expect(
      isSameShift(shift, { ...shift, startsAt: "2026-12-26T17:00:00Z" }),
    ).toBe(true);
    expect(isSameShift(shift, { ...shift, employeeId: null })).toBe(false);
    expect(isSameShift(shift, { ...shift, breakMinutes: 15 })).toBe(false);
  });

  test("in a reorder", () => {
    const sizes = [order.sizes[0], { size: "10", quantity: 3 }];
    expect(isSameReorder(order, structuredClone(order))).toBe(true);
    expect(isSameReorder(order, { ...order, sizes })).toBe(false);
  });

  test("in a markdown", () => {
    const markdown = {
      style: "Boot",
      percentOff: 25,
      originalPriceCents: 12_000,
      units: 31,
    };
    expect(isSameMarkdown(markdown, { ...markdown })).toBe(true);
    expect(isSameMarkdown(markdown, { ...markdown, percentOff: 15 })).toBe(
      false,
    );
  });
});

describe("the week of a suggested shift", () => {
  const weeks = { [week.weekStart]: week };

  test("is found by the store's calendar", () => {
    expect(weekOfShift({ startsAt: "2026-12-26T17:00:00Z" }, weeks)).toBe(week);
    // 11 PM on Sunday in New York is already Monday in UTC.
    expect(weekOfShift({ startsAt: "2026-12-28T04:00:00Z" }, weeks)).toBe(week);
  });

  test("is not there for a shift of another week", () => {
    expect(weekOfShift({ startsAt: "2026-12-29T17:00:00Z" }, weeks)).toBeNull();
  });
});

describe("what the shift adds", () => {
  test("Sam from 12 to 4 PM: 4 hours, $72, 20 hours that week", () => {
    const sam = draftShift("new", "sam", SATURDAY, "12:00", "16:00");
    expect(shiftTotals(sam, week)).toEqual({
      paidMinutes: 240,
      costCents: 7200,
      weekPaidMinutesAfter: 1200,
    });
  });

  test("an open shift costs the average and is nobody's week", () => {
    const open = draftShift("new", null, SATURDAY, "12:00", "16:00");
    // (21 + 17 + 17 + 18 + 16 + 16) / 6 = $17.50 an hour.
    expect(shiftTotals(open, week)).toEqual({
      paidMinutes: 240,
      costCents: 7000,
      weekPaidMinutesAfter: null,
    });
  });

  test("without a known rate there is no cost", () => {
    const sam = draftShift("new", "sam", SATURDAY, "12:00", "16:00");
    expect(shiftTotals(sam, { ...week, rates: {} }).costCents).toBeNull();
    expect(shiftTotals(sam, { ...week, rates: null }).costCents).toBeNull();
  });
});
