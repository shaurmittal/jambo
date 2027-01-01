// @vitest-environment jsdom
import {
  cleanup,
  fireEvent,
  render,
  screen,
  within,
} from "@testing-library/react";
import { afterEach, describe, expect, test, vi } from "vitest";
import { demoEmployees } from "@/lib/demo/schedule";
import type { WeekViewInput } from "@/lib/domain/schedule-view";
import { demoWeekInput, draftShift } from "@/lib/domain/test-support/demo-week";
import { ScheduleBoard } from "./schedule-board";

// The actions run on the server. shift-dialog.test.tsx covers what they answer.
vi.mock("./actions/coverage", () => ({ checkCoverage: vi.fn() }));
vi.mock("@/features/recommendations/actions", () => ({}));
vi.mock("./actions/shifts", () => ({
  createShift: vi.fn(),
  updateShift: vi.fn(),
  deleteShift: vi.fn(),
}));
vi.mock("./actions/week", () => ({}));
vi.mock("./actions/team", () => ({}));

// The demo Saturday, so that "today" is a day with a shortage.
const SATURDAY = "2026-12-26";

/** What `getScheduleWeek` gives an owner, or a member of staff. */
function show(input: WeekViewInput, as: "owner" | "staff" = "owner") {
  const canManage = as === "owner";
  return render(
    <ScheduleBoard
      currency="USD"
      canManage={canManage}
      input={canManage ? input : { ...input, rates: null }}
      teamTimeOff={canManage ? [] : null}
      suggestions={canManage ? [] : null}
    />,
  );
}

// jsdom knows nothing about screen widths, so both layouts are on the page.
// The table is the wide one.
const grid = () => within(screen.getByRole("table", { name: /^Shifts for/ }));
const summary = () =>
  within(screen.getByRole("region", { name: "Week summary" }));
const cardNames = () =>
  summary()
    .getAllByRole("heading", { level: 2 })
    .map((heading) => heading.textContent);

/** The seven cells of the row that starts with this text. */
function cellsOf(rowName: RegExp) {
  const row = grid().getByRole("rowheader", { name: rowName }).closest("tr");
  if (!row) throw new Error(`No row ${rowName}`);
  return within(row).getAllByRole("cell");
}

const withShift = (
  input: WeekViewInput,
  shift: WeekViewInput["shifts"][number],
): WeekViewInput => ({ ...input, shifts: [...input.shifts, shift] });

afterEach(cleanup);

describe("the seeded week, as the owner", () => {
  test("shows the hand-calculated totals", () => {
    show(demoWeekInput(SATURDAY));
    expect(cardNames()).toEqual([
      "Hours",
      "Labor cost",
      "Labor",
      "Open shifts",
      "Warnings",
    ]);
    for (const text of ["146.5", "$2,623.50", "6.8%", "Target 14%"]) {
      expect(summary().getByText(text)).toBeTruthy();
    }
    expect(screen.getByText("Posted")).toBeTruthy();
  });

  test("puts a shift in its person's row, under its day", () => {
    show(demoWeekInput(SATURDAY));
    const [monday, , wednesday] = cellsOf(/Priya Shah/);
    expect(monday.textContent).toContain("10 AM – 6 PM");
    expect(monday.textContent).toContain("7.5 h");
    expect(monday.textContent).toContain(
      "Priya Shah, Monday, December 21, 10 AM to 6 PM, 7.5 paid hours, posted",
    );
    expect(wednesday.textContent).toBe("");
  });

  test("says which day is short, with the full times for screen readers", () => {
    show(demoWeekInput(SATURDAY));
    const cells = cellsOf(/^Forecast/);
    const short = within(cells[5]).getByRole("button");
    expect(short.textContent).toBe("Short 12–4");
    expect(short.getAttribute("aria-label")).toBe("Short 12–4, 12 to 4 PM");
    const others = cells.filter((_, index) => index !== 5);
    expect(
      others.map((cell) => within(cell).getByRole("button").textContent),
    ).toEqual(Array(6).fill("Covered"));
  });
});

describe("the seeded week, as staff", () => {
  test("shows only the hours and the open shifts, and no cost anywhere", () => {
    const { container } = show(demoWeekInput(SATURDAY), "staff");
    expect(cardNames()).toEqual(["Hours", "Open shifts"]);
    // The only money left is the forecast, which is always in thousands here.
    const amounts = container.textContent.match(/\$[\d.,]+k?/g) ?? [];
    expect(amounts.length).toBeGreaterThan(0);
    expect(amounts.every((amount) => amount.endsWith("k"))).toBe(true);
    expect(container.textContent).not.toContain("%");
    expect(cellsOf(/^Day total/)[0].textContent).toBe("19 h");
  });

  test("does not flag problems that staff cannot fix", () => {
    const input = withShift(
      demoWeekInput(SATURDAY),
      draftShift("odd", "lena", SATURDAY, "12:00", "16:00"),
    );
    show(input, "staff");
    expect(screen.queryByRole("button", { name: /warning/i })).toBeNull();
  });
});

describe("printing", () => {
  const printed = () =>
    within(screen.getByRole("table", { name: /^Printed schedule/ }));

  test.each(["owner", "staff"] as const)(
    "the %s can print the week, without any cost on the paper",
    (as) => {
      show(demoWeekInput(SATURDAY), as);
      expect(screen.getByRole("button", { name: "Print" })).toBeTruthy();
      expect(
        printed().getByRole("rowheader", { name: /Priya Shah/ }),
      ).toBeTruthy();
      expect(
        screen.getByRole("table", { name: /^Printed schedule/ }).textContent,
      ).not.toMatch(/[$%]/);
    },
  );
});

describe("states the demo week does not have", () => {
  test("a week without shifts says so and keeps its rows", () => {
    show(demoWeekInput(SATURDAY, "empty"));
    expect(
      screen.getByText(
        "There are no shifts this week yet. Add the first one below, or copy last week.",
      ),
    ).toBeTruthy();
    expect(screen.getAllByText("Draft")).toHaveLength(1);
    const lena = cellsOf(/Lena Novak/).map((cell) => cell.textContent);
    expect(lena).toEqual(["", "", "", "Time off", "Time off", "", ""]);
  });

  test("warnings are on the shift, in words", () => {
    show(
      withShift(
        demoWeekInput(SATURDAY),
        draftShift("odd", "lena", SATURDAY, "12:00", "16:00"),
      ),
    );
    const saturday = within(cellsOf(/Lena Novak/)[5]);
    expect(
      saturday.getByRole("button", {
        name: "2 warnings: Lena isn't available for all of this shift. This puts Lena over their 20-hour week.",
      }),
    ).toBeTruthy();
    expect(screen.getByText("Posted · 1 unposted change")).toBeTruthy();
  });

  test("the shift of somebody who has left has to be reassigned or deleted", () => {
    const input = demoWeekInput(SATURDAY);
    show({
      ...input,
      employees: input.employees.map((person) =>
        person.id === demoEmployees.priya.id
          ? { ...person, isActive: false }
          : person,
      ),
    });
    const priya = cellsOf(/Priya Shah.*Deactivated/);
    expect(
      within(priya[0]).getByRole("button", {
        name: "Reassign or delete: Priya is deactivated.",
      }),
    ).toBeTruthy();
  });

  test("an open shift is in its own row and says it is open", () => {
    show(
      withShift(
        demoWeekInput(SATURDAY),
        draftShift("open", null, SATURDAY, "12:00", "16:00"),
      ),
    );
    const saturday = cellsOf(/^Open shifts/)[5];
    expect(saturday.textContent).toContain("Open shift, nobody assigned");
    expect(within(saturday).getByText("Open")).toBeTruthy();
  });

  test("a cost with a missing pay rate says what it leaves out", () => {
    const input = demoWeekInput(SATURDAY);
    const rates = Object.fromEntries(
      Object.entries(input.rates ?? {}).filter(
        ([id]) => id !== demoEmployees.sam.id,
      ),
    );
    show({ ...input, rates });
    expect(
      summary().getByText("Leaves out 4 shifts with no pay rate"),
    ).toBeTruthy();
    // Not green: the real percentage is not known.
    expect(summary().getByText("Target 14%").className).not.toContain(
      "success",
    );
  });

  test("without a forecast there is no percentage", () => {
    show({ ...demoWeekInput(SATURDAY), forecastHours: [] });
    expect(summary().getByText("No forecast yet")).toBeTruthy();
    expect(cellsOf(/^Forecast/)[0].textContent).toContain("No forecast");
  });
});

describe("the day view for phones", () => {
  const picker = () => within(screen.getByRole("group", { name: "Day" }));

  test("opens on today and changes day", () => {
    show(demoWeekInput(SATURDAY));
    const saturday = picker().getByRole("button", {
      name: "Today, Saturday, December 26, 26.5 hours",
    });
    expect(saturday.getAttribute("aria-pressed")).toBe("true");

    fireEvent.click(picker().getByRole("button", { name: /Monday/ }));
    expect(saturday.getAttribute("aria-pressed")).toBe("false");
    expect(
      screen.getByRole("heading", { name: "Monday, December 21" }),
    ).toBeTruthy();
  });

  test("opens on the first day in a week without today", () => {
    show(demoWeekInput(SATURDAY, "empty"));
    expect(
      picker()
        .getByRole("button", { name: /Monday/ })
        .getAttribute("aria-pressed"),
    ).toBe("true");
  });
});
