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
import { demoWeekInput } from "@/lib/domain/test-support/demo-week";
import type { SavedTimeOff } from "@/lib/domain/time-off";
import {
  addTimeOff,
  removeTimeOff,
  saveEmployee,
  setEmployeeActive,
} from "./actions/team";
import { ScheduleBoard } from "./schedule-board";
import type { TeamActionResult } from "./team-schema";

vi.mock("./actions/coverage", () => ({ checkCoverage: vi.fn() }));
vi.mock("@/features/recommendations/actions", () => ({}));
vi.mock("./actions/shifts", () => ({}));
vi.mock("./actions/week", () => ({}));
vi.mock("./actions/team", () => ({
  saveEmployee: vi.fn(),
  setEmployeeActive: vi.fn(),
  addTimeOff: vi.fn(),
  removeTimeOff: vi.fn(),
}));
const toast = vi.hoisted(() => ({ error: vi.fn(), success: vi.fn() }));
vi.mock("sonner", () => ({ toast }));

const SATURDAY = "2026-12-26";
const { priya, sam, lena } = demoEmployees;
const OK: TeamActionResult = { ok: true, id: "any" };
const NO: TeamActionResult = { ok: false, error: "The server said no." };

const lenasTrip: SavedTimeOff = {
  id: "trip",
  employeeId: lena.id,
  startsOn: "2026-12-31",
  endsOn: "2027-01-01",
  reason: "Visiting her sister",
};

const board = (input: WeekViewInput, timeOff: SavedTimeOff[] | null) => (
  <ScheduleBoard
    currency="USD"
    canManage={timeOff !== null}
    input={timeOff === null ? { ...input, rates: null } : input}
    teamTimeOff={timeOff}
    suggestions={timeOff && []}
  />
);

/** The seeded week with one person switched off. */
const without = (id: string): WeekViewInput => {
  const input = demoWeekInput(SATURDAY);
  return {
    ...input,
    employees: input.employees.map((person) =>
      person.id === id ? { ...person, isActive: false } : person,
    ),
  };
};

async function open(input = demoWeekInput(SATURDAY), timeOff = [lenasTrip]) {
  const page = render(board(input, timeOff));
  fireEvent.click(screen.getByRole("button", { name: "Team" }));
  // The sheet takes the keyboard a moment after it opens.
  await waitFor(() =>
    expect(screen.getByRole("dialog").contains(document.activeElement)).toBe(
      true,
    ),
  );
  return page;
}

const sheet = () => within(screen.getByRole("dialog"));
const press = (name: string | RegExp) =>
  fireEvent.click(sheet().getByRole("button", { name }));
const field = (name: string) => sheet().getByLabelText<HTMLInputElement>(name);
const type = (name: string, value: string) =>
  fireEvent.change(field(name), { target: { value } });
const names = (list: HTMLElement) =>
  within(list)
    .getAllByRole("listitem")
    .map((item) => item.querySelector("p")?.textContent);

beforeEach(() => {
  // jsdom draws nothing, so it has no scrolling either.
  Element.prototype.scrollIntoView = vi.fn();
  vi.mocked(saveEmployee).mockResolvedValue(OK);
  vi.mocked(setEmployeeActive).mockResolvedValue(OK);
  vi.mocked(addTimeOff).mockResolvedValue(OK);
  vi.mocked(removeTimeOff).mockResolvedValue(OK);
});
afterEach(() => {
  cleanup();
  vi.clearAllMocks();
});

describe("the list", () => {
  test("staff get no Team button", () => {
    render(board(demoWeekInput(SATURDAY), null));
    expect(screen.queryByRole("button", { name: "Team" })).toBeNull();
  });

  test("an owner sees everybody in the grid's order, with pay and hours", async () => {
    await open();
    expect(names(sheet().getByRole("list", { name: "Active" }))).toEqual([
      "Priya Shah",
      "Diego Ramirez",
      "Aisha Khan",
      "Lena Novak",
      "Sam Carter",
      "Marcus Bell",
    ]);
    const [first] = sheet().getAllByRole("listitem");
    for (const text of [
      "Assistant manager",
      "$21.00 / h",
      "Up to 40 h a week",
    ]) {
      expect(within(first).getByText(text)).toBeTruthy();
    }
    expect(sheet().queryByText("Deactivated")).toBeNull();
    expect(
      sheet().getByRole("button", { name: "Time off (1) for Lena Novak" }),
    ).toBeTruthy();
  });

  test("people who left are in a group of their own, marked in words", async () => {
    await open(without(priya.id));
    const active = names(sheet().getByRole("list", { name: "Active" }));
    expect(active).not.toContain("Priya Shah");
    const group = sheet().getByRole("region", { name: "Deactivated" });
    const item = within(group).getByRole("listitem");
    expect(item.textContent).toContain("Priya Shah");
    expect(within(item).getByText("Deactivated")).toBeTruthy();
    expect(
      within(item).getByRole("button", { name: "Reactivate Priya Shah" }),
    ).toBeTruthy();
    expect(
      within(item).queryByRole("button", { name: /^Time off/ }),
    ).toBeNull();
  });

  test("somebody without a rate is not shown as unpaid", async () => {
    await open({ ...demoWeekInput(SATURDAY), rates: {} });
    expect(sheet().getAllByText("No rate yet")).toHaveLength(6);
    expect(sheet().queryByText(/\$0/)).toBeNull();
  });

  test("a store with nobody says what to do", async () => {
    await open({ ...demoWeekInput(SATURDAY), employees: [], shifts: [] });
    expect(sheet().getByText("Add your first person")).toBeTruthy();
    press("Add person");
    expect(sheet().getByRole("heading", { name: "Add a person" })).toBeTruthy();
  });
});

describe("the form", () => {
  test("adds a person with what was typed, and comes back to the list", async () => {
    await open();
    press("Add person");
    // The keyboard is on the heading, so a screen reader says where it is.
    expect(document.activeElement?.textContent).toBe("Add a person");
    type("Full name", "Rowan Ellis");
    type("Role", "Sales associate");
    type("Hourly rate", "17,5");
    expect(sheet().getByText("$17.50 an hour")).toBeTruthy();
    type("Maximum hours a week", "24");
    fireEvent.click(sheet().getByRole("radio", { name: "Mustard" }));
    type("Sunday", "off");
    type("Monday", "hours");
    // It starts from the store's opening hours.
    expect(field("Monday, from").value).toBe("10:00");
    expect(field("Monday, to").value).toBe("20:00");
    type("Monday, to", "24:00");
    press("Add person");

    await waitFor(() =>
      expect(sheet().getByRole("heading", { name: "Team" })).toBeTruthy(),
    );
    expect(saveEmployee).toHaveBeenCalledTimes(1);
    const [sent] = vi.mocked(saveEmployee).mock.calls[0];
    expect(sent).toMatchObject({
      employeeId: null,
      fullName: "Rowan Ellis",
      roleTitle: "Sales associate",
      hourlyRate: "17,5",
      maxWeeklyHours: "24",
      color: "mustard",
    });
    expect(sent.availability[1]).toEqual({
      kind: "hours",
      windows: [{ from: "10:00", to: "24:00" }],
    });
    expect(sent.availability.map(({ kind }) => kind)).toEqual([
      "off",
      "hours",
      "all_day",
      "all_day",
      "all_day",
      "all_day",
      "all_day",
    ]);
    expect(toast.success).toHaveBeenCalledWith("Rowan is added.");
  });

  test("says what is missing in plain words and sends nothing", async () => {
    await open();
    press("Add person");
    press("Add person");
    await waitFor(() =>
      expect(sheet().getByText("Type their name.")).toBeTruthy(),
    );
    expect(
      sheet().getByText("Type an hourly rate, such as 21.50."),
    ).toBeTruthy();
    expect(field("Full name").getAttribute("aria-invalid")).toBe("true");
    expect(document.activeElement).toBe(field("Full name"));
    expect(saveEmployee).not.toHaveBeenCalled();
  });

  test("an edit starts from what is saved, in the store's week order", async () => {
    await open();
    press("Edit Sam Carter");
    expect(field("Full name").value).toBe("Sam Carter");
    expect(field("Hourly rate").value).toBe("18.00");
    expect(field("Maximum hours a week").value).toBe("24");
    expect(
      sheet()
        .getByRole("radio", { name: "Green" })
        .getAttribute("aria-checked"),
    ).toBe("true");
    const week = sheet().getByRole("group", { name: "Weekly availability" });
    const days = within(week)
      .getAllByRole<HTMLSelectElement>("combobox")
      .filter((select) => !select.hasAttribute("aria-label"));
    expect(days.map((day) => day.labels[0].textContent)).toEqual([
      "Monday",
      "Tuesday",
      "Wednesday",
      "Thursday",
      "Friday",
      "Saturday",
      "Sunday",
    ]);
    expect(days.at(-1)?.value).toBe("off");
    expect(field("Saturday, from").value).toBe("10:00");
    expect(field("Friday, to").value).toBe("24:00");
  });

  test("every stretch of a day is shown, and only Remove takes one away", async () => {
    const input = demoWeekInput(SATURDAY);
    await open({
      ...input,
      availability: [
        { employeeId: sam.id, weekday: 1, from: "18:00:00", to: "22:00:00" },
        { employeeId: sam.id, weekday: 1, from: "09:00:00", to: "12:00:00" },
      ],
    });
    press("Edit Sam Carter");
    expect(field("Monday, from").value).toBe("09:00");
    expect(field("Monday, from (2)").value).toBe("18:00");
    press("Remove these hours from Monday");
    expect(field("Monday, from").value).toBe("18:00");
    press("Save changes");
    await waitFor(() => expect(saveEmployee).toHaveBeenCalledTimes(1));
    expect(
      vi.mocked(saveEmployee).mock.calls[0][0].availability[1].windows,
    ).toEqual([{ from: "18:00", to: "22:00" }]);
  });

  test("a no from the server shows why and keeps what was typed", async () => {
    vi.mocked(saveEmployee).mockResolvedValue(NO);
    await open();
    press("Edit Sam Carter");
    type("Hourly rate", "19.25");
    press("Save changes");
    expect((await sheet().findByRole("alert")).textContent).toBe(
      "The server said no.",
    );
    expect(field("Hourly rate").value).toBe("19.25");
    expect(toast.success).not.toHaveBeenCalled();
    expect(toast.error).not.toHaveBeenCalled();
    // Typing on takes the old answer away.
    type("Hourly rate", "19.50");
    expect(sheet().queryByRole("alert")).toBeNull();
  });

  test("two quick presses add one person", async () => {
    let answer: (result: TeamActionResult) => void = () => {};
    vi.mocked(saveEmployee).mockReturnValue(
      new Promise((resolve) => {
        answer = resolve;
      }),
    );
    await open();
    press("Edit Sam Carter");
    press("Save changes");
    press("Save changes");
    expect(await sheet().findByText("Saving…")).toBeTruthy();
    fireEvent.submit(sheet().getByText("Saving…"));
    // Let the last press get as far as it can before the answer comes.
    await act(async () => {});
    await act(async () => answer(OK));
    expect(saveEmployee).toHaveBeenCalledTimes(1);
  });

  test("a late yes does not take the owner out of the next form", async () => {
    let answer: (result: TeamActionResult) => void = () => {};
    vi.mocked(saveEmployee).mockReturnValue(
      new Promise((resolve) => {
        answer = resolve;
      }),
    );
    await open();
    press("Edit Sam Carter");
    press("Save changes");
    await waitFor(() => expect(saveEmployee).toHaveBeenCalledTimes(1));
    press("Back to team");
    press("Edit Lena Novak");
    type("Hourly rate", "19");
    await act(async () => answer(OK));
    expect(toast.success).toHaveBeenCalledWith("Sam's details are saved.");
    expect(field("Hourly rate").value).toBe("19");
  });

  test("a no that comes after the sheet was closed is still shown", async () => {
    let answer: (result: TeamActionResult) => void = () => {};
    vi.mocked(saveEmployee).mockReturnValue(
      new Promise((resolve) => {
        answer = resolve;
      }),
    );
    await open();
    press("Edit Sam Carter");
    press("Save changes");
    await waitFor(() => expect(saveEmployee).toHaveBeenCalledTimes(1));
    press("Close");
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
    await act(async () => answer(NO));
    expect(toast.error).toHaveBeenCalledExactlyOnceWith("The server said no.");
  });

  test("Back puts the keyboard on the button it came from", async () => {
    await open();
    press("Edit Lena Novak");
    press("Back to team");
    expect(document.activeElement).toBe(
      sheet().getByRole("button", { name: "Edit Lena Novak" }),
    );
  });
});

describe("deactivating", () => {
  const question = () => within(screen.getByRole("alertdialog"));

  test("asks first, and says what happens to the shifts", async () => {
    await open();
    press("Deactivate Priya Shah");
    expect(
      question().getByText(/Shifts Priya already has stay on the schedule/),
    ).toBeTruthy();
    expect(setEmployeeActive).not.toHaveBeenCalled();
    fireEvent.click(question().getByRole("button", { name: "Deactivate" }));
    await waitFor(() =>
      expect(toast.success).toHaveBeenCalledWith("Priya is deactivated."),
    );
    expect(setEmployeeActive).toHaveBeenCalledExactlyOnceWith({
      employeeId: priya.id,
      isActive: false,
    });
  });

  test("a no from the server stays in the question", async () => {
    vi.mocked(setEmployeeActive).mockResolvedValue(NO);
    await open();
    press("Deactivate Priya Shah");
    fireEvent.click(question().getByRole("button", { name: "Deactivate" }));
    expect((await question().findByRole("alert")).textContent).toBe(
      "The server said no.",
    );
  });

  test("reactivating does not ask", async () => {
    await open(without(priya.id));
    press("Reactivate Priya Shah");
    await waitFor(() =>
      expect(toast.success).toHaveBeenCalledWith("Priya is active again."),
    );
    expect(setEmployeeActive).toHaveBeenCalledExactlyOnceWith({
      employeeId: priya.id,
      isActive: true,
    });
  });
});

describe("time off", async () => {
  test("lists only this person's, with the reason, and removes one", async () => {
    await open();
    press("Time off (1) for Lena Novak");
    expect(
      sheet().getByRole("heading", { name: "Time off for Lena Novak" }),
    ).toBeTruthy();
    expect(sheet().getByText("Visiting her sister")).toBeTruthy();
    press("Remove Dec 31, 2026 – Jan 1, 2027");
    await waitFor(() =>
      expect(toast.success).toHaveBeenCalledWith("Time off removed."),
    );
    expect(removeTimeOff).toHaveBeenCalledWith({ timeOffId: "trip" });

    press("Back to team");
    press("Time off for Sam Carter");
    expect(sheet().queryByText("Visiting her sister")).toBeNull();
    expect(sheet().getByText(/Sam has no time off coming up/)).toBeTruthy();
  });

  test("days somebody else removed first leave the list, and the keyboard is kept", async () => {
    const input = demoWeekInput(SATURDAY);
    vi.mocked(removeTimeOff).mockResolvedValue(NO);
    const page = await open(input);
    press("Time off (1) for Lena Novak");
    press("Remove Dec 31, 2026 – Jan 1, 2027");
    await sheet().findByRole("alert");
    // The refreshed page no longer has them, but still says what happened.
    page.rerender(board(input, []));
    expect(sheet().getByRole("alert").textContent).toBe("The server said no.");
    expect(document.activeElement?.textContent).toBe("Time off for Lena Novak");
  });

  test("the last day follows the first until it is chosen", async () => {
    await open();
    press("Time off for Sam Carter");
    type("First day off", "2026-12-29");
    fireEvent.blur(field("First day off"));
    expect(field("Last day off").value).toBe("2026-12-29");
    press("Add time off");
    await waitFor(() => expect(addTimeOff).toHaveBeenCalledTimes(1));
    expect(addTimeOff).toHaveBeenCalledWith({
      timeOffId: expect.any(String),
      employeeId: sam.id,
      startsOn: "2026-12-29",
      endsOn: "2026-12-29",
      reason: "",
    });
    await waitFor(() => expect(field("First day off").value).toBe(""));
  });

  test("days that are over are refused in plain words", async () => {
    await open();
    press("Time off for Sam Carter");
    type("First day off", "2026-12-20");
    type("Last day off", "2026-12-21");
    press("Add time off");
    expect(
      await sheet().findByText(/These days are already over/),
    ).toBeTruthy();
    expect(addTimeOff).not.toHaveBeenCalled();
  });
});
