// @vitest-environment jsdom
import {
  cleanup,
  fireEvent,
  render,
  screen,
  within,
} from "@testing-library/react";
import { afterEach, describe, expect, test, vi } from "vitest";
import { printableWeek } from "@/lib/domain/print-week";
import { buildWeekView, type WeekViewInput } from "@/lib/domain/schedule-view";
import { demoWeekInput, draftShift } from "@/lib/domain/test-support/demo-week";
import { PrintButton } from "./print-button";
import { PrintWeek } from "./print-week";

const SATURDAY = "2026-12-26";

function show(input: WeekViewInput) {
  return render(
    <PrintWeek
      week={printableWeek(buildWeekView(input))}
      weekStart={input.weekStart}
      timeZone={input.settings.timeZone}
    />,
  );
}

const add = (
  input: WeekViewInput,
  ...shifts: WeekViewInput["shifts"][number][]
): WeekViewInput => ({ ...input, shifts: [...input.shifts, ...shifts] });

/** Some spaces on paper may not break a line. Here they are plain spaces. */
const textOf = (element: HTMLElement) =>
  element.textContent.replaceAll("\u00a0", " ");

/** What the seven cells of a row say, line by line. */
function cellsOf(rowName: RegExp) {
  const row = screen.getByRole("rowheader", { name: rowName }).closest("tr");
  if (!row) throw new Error(`No row ${rowName}`);
  return within(row)
    .getAllByRole("cell")
    .map((cell) => {
      const lines = within(cell).queryAllByRole("paragraph");
      return lines.length > 0 ? lines.map(textOf) : textOf(cell);
    });
}

afterEach(cleanup);

describe("the seeded week on paper", () => {
  test("says which week it is and that it is posted", () => {
    show(demoWeekInput(SATURDAY));
    expect(
      screen.getByRole("heading", { name: "Schedule, Dec 21 – 27, 2026" }),
    ).toBeTruthy();
    expect(screen.getByText("Posted to the team")).toBeTruthy();
    expect(
      screen.getAllByRole("columnheader").map(({ textContent }) => textContent),
    ).toEqual([
      "Mon 21",
      "Tue 22",
      "Wed 23",
      "Thu 24",
      "Fri 25",
      "Sat 26",
      "Sun 27",
    ]);
  });

  test("has a row for each person with their role, hours and times", () => {
    show(demoWeekInput(SATURDAY));
    const priya = screen.getByRole("rowheader", { name: /Priya Shah/ });
    expect(priya.textContent).toContain("Assistant manager");
    expect(priya.textContent).toContain("37.5 h");
    expect(cellsOf(/Priya Shah/)).toEqual([
      ["10 AM – 6 PM"],
      ["10 AM – 6 PM"],
      "",
      ["10 AM – 6 PM"],
      ["10 AM – 6 PM"],
      ["10 AM – 6 PM"],
      "",
    ]);
    // Six people and the day total. No open shifts, so no row for them.
    expect(screen.getAllByRole("rowheader")).toHaveLength(7);
    expect(screen.queryByText("Open shifts")).toBeNull();
  });

  test("ends with the hours of each day", () => {
    show(demoWeekInput(SATURDAY));
    expect(cellsOf(/^Day total/)).toEqual([
      "19 h",
      "19 h",
      "23 h",
      "23 h",
      "23 h",
      "26.5 h",
      "13 h",
    ]);
  });

  test("never shows money or a percentage, even though the view has both", () => {
    const input = demoWeekInput(SATURDAY);
    const view = buildWeekView(input);
    expect(view.canSeePay).toBe(true);
    expect(view.summary.costCents).toBeGreaterThan(0);
    expect(view.summary.laborPct).toBeGreaterThan(0);

    const { container } = show(input);
    expect(container.textContent).not.toMatch(/[$%]/);
    expect(container.textContent).not.toMatch(/cost|labor|rate|forecast/i);
  });
});

describe("what the seeded week does not have", () => {
  test("two shifts in one day, in order, and a draft in words", () => {
    const day = "2026-12-28";
    show(
      add(
        demoWeekInput(SATURDAY, "empty"),
        draftShift("late", "priya", day, "16:00", "20:00"),
        draftShift("early", "priya", day, "10:30", "13:00"),
      ),
    );
    expect(cellsOf(/Priya Shah/)[0]).toEqual([
      "10:30 AM – 1 PM Draft",
      "4 – 8 PM Draft",
    ]);
  });

  test("open shifts have a row and say that they are open", () => {
    const open = draftShift("open", null, SATURDAY, "12:00", "16:00");
    const posted = {
      ...draftShift("posted", null, SATURDAY, "16:00", "20:00"),
      status: "published" as const,
    };
    show(add(demoWeekInput(SATURDAY), open, posted));
    expect(cellsOf(/^Open shifts/)[5]).toEqual([
      "12 – 4 PM Open, draft",
      "4 – 8 PM Open",
    ]);
  });

  test("a posted week with a change says that it is not final", () => {
    const extra = draftShift("extra", "lena", SATURDAY, "12:00", "16:00");
    show(add(demoWeekInput(SATURDAY), extra));
    expect(
      screen.getByText("Not final. 1 change is not posted to the team yet."),
    ).toBeTruthy();
  });

  test("an empty week says so, is a draft, and shows the time off", () => {
    show(demoWeekInput(SATURDAY, "empty"));
    expect(screen.getByText("There are no shifts this week yet.")).toBeTruthy();
    expect(
      screen.getByText(
        "Draft, not final. This week is not posted to the team yet.",
      ),
    ).toBeTruthy();
    expect(cellsOf(/Lena Novak/)).toEqual([
      "",
      "",
      "",
      ["Time off"],
      ["Time off"],
      "",
      "",
    ]);
  });

  test("a day the store is closed says so at the top of its column", () => {
    const input = demoWeekInput(SATURDAY);
    show({
      ...input,
      openingHours: input.openingHours.map((hours) =>
        hours.weekday === 0
          ? { weekday: 0, opensAt: null, closesAt: null, isClosed: true }
          : hours,
      ),
    });
    expect(
      screen.getByRole("columnheader", { name: "Sun 27 Closed" }),
    ).toBeTruthy();
    expect(screen.getAllByText(/Closed/)).toHaveLength(1);
  });

  test("a note and a warning stay off the paper", () => {
    const { container } = show(
      add(demoWeekInput(SATURDAY), {
        ...draftShift("odd", "lena", SATURDAY, "12:00", "16:00"),
        note: "Ask about the keys",
      }),
    );
    expect(container.textContent).not.toContain("keys");
    expect(screen.queryAllByRole("button")).toEqual([]);
    expect(container.textContent).not.toMatch(/warning|available/i);
  });
});

test("the Print button opens the browser's print dialog", () => {
  const print = vi.spyOn(window, "print").mockImplementation(() => {});
  render(<PrintButton />);
  fireEvent.click(screen.getByRole("button", { name: "Print" }));
  expect(print).toHaveBeenCalledOnce();
  print.mockRestore();
});
