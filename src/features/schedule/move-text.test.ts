import { describe, expect, test } from "vitest";
import { demoWeekInput, draftShift } from "@/lib/domain/test-support/demo-week";
import {
  canceledText,
  cellName,
  droppedText,
  movingText,
  overText,
  pickedUpText,
} from "./move-text";

const input = demoWeekInput("2026-12-26");
const TUESDAY = "2026-12-22";
const { timeZone } = input.settings;
const personNamed = (name: string) => {
  const person = input.employees.find(({ fullName }) => fullName === name);
  if (!person) throw new Error(`No ${name}`);
  return person;
};
const diego = personNamed("Diego Ramirez");
const lena = personNamed("Lena Novak");

// 9 PM in New York is already Wednesday in UTC.
const shift = draftShift("the-id", "diego", TUESDAY, "21:00", "23:00");
const open = { ...shift, employeeId: null };

describe("what a screen reader says during a move", () => {
  test("names the person and the store's day", () => {
    expect(cellName(TUESDAY, diego)).toBe(
      "Diego Ramirez, Tuesday, December 22",
    );
    expect(cellName(TUESDAY, null)).toBe("Open shifts, Tuesday, December 22");
  });

  test("picking up says what it is, and the keys only for the keyboard", () => {
    expect(pickedUpText(shift, diego, "keyboard", timeZone)).toBe(
      "Picked up the shift of Diego Ramirez, Tuesday, December 22, 9 to 11 PM. Use the arrow keys to move it, Space or Enter to drop it, or Escape to cancel.",
    );
    expect(pickedUpText(open, null, "pointer", timeZone)).toBe(
      "Picked up the open shift, Tuesday, December 22, 9 to 11 PM.",
    );
  });

  test("passing over a cell", () => {
    expect(overText({ day: TUESDAY, person: diego })).toBe(
      "Over Diego Ramirez, Tuesday, December 22.",
    );
    expect(overText(null)).toBe(
      "Not over a day. The shift stays where it is if you drop it here.",
    );
  });

  test("a drop never says it is saved, because it is not yet", () => {
    const place = { day: TUESDAY, person: diego };
    expect(
      droppedText({ kind: "moved", shift, warnings: [] }, place, input),
    ).toBe("Dropped on Diego Ramirez, Tuesday, December 22. Saving.");
  });

  test("a drop with a warning says the warning", () => {
    const text = droppedText(
      {
        kind: "moved",
        shift: { ...shift, employeeId: lena.id },
        warnings: ["over_max_hours"],
      },
      { day: TUESDAY, person: lena },
      input,
    );
    expect(text).toBe(
      "Dropped on Lena Novak, Tuesday, December 22. Saving. Worth a look: This puts Lena over their 20-hour week.",
    );
  });

  test("a refused drop says why, in the dialog's words", () => {
    expect(
      droppedText(
        { kind: "refused", errors: ["overlap", "inactive"] },
        { day: TUESDAY, person: diego },
        input,
      ),
    ).toBe("Not moved. Diego already has a shift then. Diego is deactivated.");
  });

  test("a drop where it came from, or outside the grid", () => {
    const place = { day: TUESDAY, person: diego };
    expect(droppedText({ kind: "unchanged" }, place, input)).toBe(
      "Not moved. The shift is where it was.",
    );
    expect(droppedText({ kind: "unchanged" }, null, input)).toBe(
      "Not moved. The shift is where it was.",
    );
  });

  test("canceling says where the shift stays", () => {
    expect(canceledText(shift, diego, timeZone)).toBe(
      "Move canceled. The shift stays on Diego Ramirez, Tuesday, December 22.",
    );
  });
});

test("the line on the page says what is moving, without an id", () => {
  expect(movingText(shift, diego, timeZone)).toBe(
    "Moving Diego Ramirez, 9 – 11 PM",
  );
  expect(movingText(open, null, timeZone)).toBe("Moving open shift, 9 – 11 PM");
});
