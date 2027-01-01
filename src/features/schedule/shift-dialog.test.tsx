// @vitest-environment jsdom
import {
  act,
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
  within,
} from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";
import { demoEmployees } from "@/lib/demo/schedule";
import type { WeekViewInput } from "@/lib/domain/schedule-view";
import { demoWeekInput, draftShift } from "@/lib/domain/test-support/demo-week";
import { createShift, deleteShift, updateShift } from "./actions/shifts";
import { ScheduleBoard } from "./schedule-board";
import type { ShiftActionResult } from "./schema";

vi.mock("./actions/coverage", () => ({ checkCoverage: vi.fn() }));
vi.mock("@/features/recommendations/actions", () => ({}));
vi.mock("./actions/shifts", () => ({
  createShift: vi.fn(),
  updateShift: vi.fn(),
  deleteShift: vi.fn(),
}));
vi.mock("./actions/week", () => ({}));
vi.mock("./actions/team", () => ({}));
const toastError = vi.hoisted(() => vi.fn());
vi.mock("sonner", () => ({ toast: { error: toastError } }));

const SATURDAY = "2026-12-26";
const { priya, lena } = demoEmployees;
const OK: ShiftActionResult = { ok: true, shiftId: "any" };

const board = (input: WeekViewInput, canManage = true) => (
  <ScheduleBoard
    currency="USD"
    canManage={canManage}
    input={canManage ? input : { ...input, rates: null }}
    teamTimeOff={canManage ? [] : null}
    suggestions={[]}
  />
);
const show = (input = demoWeekInput(SATURDAY), canManage = true) =>
  render(board(input, canManage));

// Both layouts are on the page in jsdom. The table is the wide one.
const grid = () => within(screen.getByRole("table", { name: /^Shifts for/ }));
const press = (name: string | RegExp) =>
  fireEvent.click(grid().getByRole("button", { name }));
const dialog = () => within(screen.getByRole("dialog"));
const field = (name: string) =>
  dialog().getByLabelText<HTMLSelectElement>(name);
const choose = (name: string, value: string) =>
  fireEvent.change(field(name), { target: { value } });
const save = () => dialog().getByRole("button", { name: /^Sav/ });
const isOff = (button: HTMLElement) =>
  button.getAttribute("aria-disabled") === "true";

/** An answer from the server that comes when the test says so. */
function heldAnswer() {
  let answer: (result: ShiftActionResult) => void = () => {};
  const promise = new Promise<ShiftActionResult>((resolve) => {
    answer = resolve;
  });
  return {
    promise,
    give: (result: ShiftActionResult) => act(async () => answer(result)),
  };
}

beforeEach(() => {
  vi.mocked(createShift).mockResolvedValue(OK);
  vi.mocked(updateShift).mockResolvedValue(OK);
  vi.mocked(deleteShift).mockResolvedValue(OK);
});
afterEach(() => {
  cleanup();
  vi.clearAllMocks();
});

describe("adding a shift", () => {
  test("opens with the cell's person and day, and the usual times", () => {
    show();
    press("Add shift for Priya Shah, Wednesday, December 23");
    expect(field("Employee").value).toBe(priya.id);
    expect(field("Day").value).toBe("2026-12-23");
    expect(field("Day").options).toHaveLength(7);
    expect(field("Start").value).toBe("10:00");
    expect(field("End").value).toBe("18:00");
    expect(field("Break").value).toBe("30");
    expect(dialog().getByLabelText("Paid hours").textContent).toBe("7.5 h");
  });

  test("the break follows the times until it is changed by hand", () => {
    show();
    press("Add open shift, Saturday, December 26");
    expect(field("Employee").value).toBe("open");
    choose("End", "15:45");
    expect(field("Break").value).toBe("0");
    choose("End", "16:00");
    expect(field("Break").value).toBe("30");

    choose("Break", "60");
    choose("End", "12:00");
    expect(field("Break").value).toBe("60");
  });

  test("says when the end is on the next day", () => {
    show();
    press("Add open shift, Saturday, December 26");
    expect(dialog().queryByText(/Next day/)).toBeNull();
    choose("Start", "20:00");
    choose("End", "02:00");
    expect(dialog().getByText("Next day, Sunday")).toBeTruthy();
  });

  test("an error shows in words and turns Save off", () => {
    show();
    press("Add shift for Priya Shah, Wednesday, December 23");
    expect(isOff(save())).toBe(false);
    choose("Day", "2026-12-21");
    expect(dialog().getByText("This can't be saved")).toBeTruthy();
    expect(dialog().getByText("Priya already has a shift then.")).toBeTruthy();
    expect(isOff(save())).toBe(true);
    fireEvent.click(save());
    fireEvent.submit(save());
    expect(createShift).not.toHaveBeenCalled();
  });

  test("a warning shows in words and the shift can still be saved", async () => {
    show();
    press("Add shift for Lena Novak, Saturday, December 26");
    expect(dialog().getByText(/^Worth a look/)).toBeTruthy();
    expect(
      dialog().getByText("Lena isn't available for all of this shift."),
    ).toBeTruthy();
    expect(isOff(save())).toBe(false);
    fireEvent.click(save());
    await waitFor(() => expect(createShift).toHaveBeenCalledTimes(1));
    expect(createShift).toHaveBeenCalledWith(
      expect.objectContaining({
        employeeId: lena.id,
        day: SATURDAY,
        start: "10:00",
        end: "18:00",
        breakMinutes: 30,
        note: "",
      }),
    );
  });

  test("from the phone view, somebody has to be chosen first", async () => {
    show();
    fireEvent.click(screen.getByRole("button", { name: "Add shift" }));
    expect(field("Employee").value).toBe("");
    fireEvent.click(save());
    expect(
      await dialog().findByText("Choose who works it, or Open shift."),
    ).toBeTruthy();
    expect(createShift).not.toHaveBeenCalled();
  });

  test("shows the shift before the server answers, and once after", async () => {
    const answer = heldAnswer();
    vi.mocked(createShift).mockReturnValue(answer.promise);
    show();
    press("Add open shift, Saturday, December 26");
    fireEvent.click(save());
    await waitFor(() => expect(save().textContent).toBe("Saving…"));
    expect(isOff(save())).toBe(true);
    // The dialog hides the page from screen readers, so look for the words.
    expect(screen.getByText("Posted · 1 unposted change")).toBeTruthy();
    expect(screen.getAllByText(/^Edit shift: Open shift/).length).toBe(2);

    await answer.give(OK);
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
    expect(toastError).not.toHaveBeenCalled();
  });

  test("a no from the server takes the shift away and says why", async () => {
    vi.mocked(createShift).mockResolvedValue({
      ok: false,
      error: "Sam already has a shift then.",
    });
    show();
    press("Add open shift, Saturday, December 26");
    choose("Note (optional)", "Keep this");
    fireEvent.click(save());
    expect(
      await dialog().findByText("Sam already has a shift then."),
    ).toBeTruthy();
    expect(toastError).toHaveBeenCalledWith("Sam already has a shift then.");
    await waitFor(() => expect(screen.getByText("Posted")).toBeTruthy());
    expect(field("Note (optional)").value).toBe("Keep this");
    expect(isOff(save())).toBe(false);
  });

  test("a request that never arrives is a no as well", async () => {
    vi.mocked(createShift).mockRejectedValue(new TypeError("Failed to fetch"));
    show();
    press("Add open shift, Saturday, December 26");
    fireEvent.click(save());
    expect(await dialog().findByText(/couldn't be reached/)).toBeTruthy();
  });
});

describe("editing a shift", () => {
  const PRIYA_MONDAY = /^Edit shift: Priya Shah, Monday, December 21/;

  test("opens filled in, and moves with the plain fields", async () => {
    show();
    press(PRIYA_MONDAY);
    expect(field("Employee").value).toBe(priya.id);
    expect(field("Day").value).toBe("2026-12-21");
    choose("Employee", "open");
    choose("Day", "2026-12-23");
    fireEvent.click(save());
    await waitFor(() =>
      expect(updateShift).toHaveBeenCalledWith(
        expect.objectContaining({ employeeId: null, day: "2026-12-23" }),
      ),
    );
  });

  test("asks before a posted shift is deleted", async () => {
    show();
    press(PRIYA_MONDAY);
    fireEvent.click(dialog().getByRole("button", { name: "Delete" }));
    const question = within(await screen.findByRole("alertdialog"));
    expect(deleteShift).not.toHaveBeenCalled();
    fireEvent.click(question.getByRole("button", { name: "Delete shift" }));
    await waitFor(() => expect(deleteShift).toHaveBeenCalledTimes(1));
  });

  test("deletes a draft at once", async () => {
    const input = demoWeekInput(SATURDAY);
    const draft = draftShift("d", null, SATURDAY, "12:00", "16:00");
    show({ ...input, shifts: [...input.shifts, draft] });
    press(/^Edit shift: Open shift/);
    fireEvent.click(dialog().getByRole("button", { name: "Delete" }));
    await waitFor(() =>
      expect(deleteShift).toHaveBeenCalledWith({ shiftId: "d" }),
    );
    expect(screen.queryByRole("alertdialog")).toBeNull();
  });

  test("the shift of somebody who left has to go to somebody else", () => {
    const input = demoWeekInput(SATURDAY);
    show({
      ...input,
      employees: input.employees.map((person) =>
        person.id === priya.id ? { ...person, isActive: false } : person,
      ),
    });
    // Nothing new is planned for her.
    expect(
      grid().queryByRole("button", { name: /^Add shift for Priya/ }),
    ).toBeNull();
    press(PRIYA_MONDAY);
    expect(dialog().getByText("Priya is deactivated.")).toBeTruthy();
    expect(isOff(save())).toBe(true);
    choose("Employee", "open");
    expect(isOff(save())).toBe(false);
  });
});

describe("where a shift can be added", () => {
  test("not on a day off", () => {
    show(demoWeekInput(SATURDAY, "empty"));
    const days = grid()
      .getAllByRole("button", { name: /^Add shift for Lena/ })
      .map((button) => button.getAttribute("aria-label"));
    expect(days).toHaveLength(5);
    expect(days.join()).not.toMatch(/Thursday|Friday/);
  });

  test("nowhere for staff, who cannot open a shift either", () => {
    show(demoWeekInput(SATURDAY), false);
    expect(
      screen.queryByRole("button", { name: /^(Add|Edit)/, hidden: true }),
    ).toBeNull();
    fireEvent.click(grid().getAllByText("10 AM – 6 PM")[0]);
    expect(screen.queryByRole("dialog")).toBeNull();
  });
});
