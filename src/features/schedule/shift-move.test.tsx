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
import { updateShift } from "./actions/shifts";
import { MOVE_INSTRUCTIONS } from "./move-text";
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
const toast = vi.hoisted(() => ({ error: vi.fn(), dismiss: vi.fn() }));
vi.mock("sonner", () => ({ toast }));

// dnd-kit needs both, and jsdom has neither. Nothing has a size in jsdom, so
// moving with the mouse can only be tested in a real browser. The keyboard goes
// from cell to cell and works here too.
vi.stubGlobal(
  "ResizeObserver",
  class {
    observe() {}
    unobserve() {}
    disconnect() {}
  },
);
Element.prototype.scrollIntoView = vi.fn();

const SATURDAY = "2026-12-26";
const MONDAY = "2026-12-28";
const { diego, priya } = demoEmployees;

/** The empty week with Diego on Monday. Lena is off that Thursday. */
const week = (): WeekViewInput => ({
  ...demoWeekInput(SATURDAY, "empty"),
  shifts: [draftShift("s", "diego", MONDAY, "10:00", "18:00", 30)],
});
const show = (input = week(), canManage = true) =>
  render(
    <ScheduleBoard
      currency="USD"
      canManage={canManage}
      input={canManage ? input : { ...input, rates: null }}
      teamTimeOff={canManage ? [] : null}
      suggestions={[]}
    />,
  );

const grid = () => within(screen.getByRole("table", { name: /^Shifts for/ }));
const block = (name: RegExp) => grid().getByRole("button", { name });
const DIEGO_MONDAY = /^Edit shift: Diego Ramirez, Monday, December 28/;

/** Presses a key on whatever has the keyboard, and lets dnd-kit catch up. */
const key = (code: string, options: KeyboardEventInit = {}) =>
  act(async () => {
    const target = document.activeElement ?? document.body;
    fireEvent.keyDown(target, { code, key: code, ...options });
    await new Promise((resolve) => setTimeout(resolve));
  });
const said = () => document.querySelector('[id^="DndLiveRegion"]')?.textContent;
const status = () =>
  document.querySelector('[data-slot="move-status"]')?.textContent;

async function pickUp(name = DIEGO_MONDAY) {
  block(name).focus();
  await key("Space");
}

beforeEach(() => {
  vi.mocked(updateShift).mockResolvedValue({ ok: true, shiftId: "s" });
});
afterEach(() => {
  cleanup();
  vi.clearAllMocks();
});

describe("who can move a shift", () => {
  test("an owner, and every shift in the grid says how", () => {
    show();
    const id = block(DIEGO_MONDAY).getAttribute("aria-describedby");
    expect(id).toBeTruthy();
    expect(document.getElementById(id ?? "")?.textContent).toBe(
      MOVE_INSTRUCTIONS,
    );
  });

  test("not in the phone view, which has the dialog", () => {
    show();
    const phone = screen
      .getAllByRole("button", { name: DIEGO_MONDAY })
      .filter((button) => !button.closest("table"));
    expect(phone).toHaveLength(1);
    expect(phone[0].getAttribute("aria-describedby")).toBeNull();
  });

  test("not staff", () => {
    show(week(), false);
    expect(document.querySelector("[data-shift-id]")).toBeNull();
    expect(document.body.textContent).not.toContain(MOVE_INSTRUCTIONS);
    expect(document.querySelector('[id^="DndLiveRegion"]')).toBeNull();
  });
});

describe("with the keyboard", () => {
  test("Enter still opens the dialog", () => {
    show();
    fireEvent.click(block(DIEGO_MONDAY));
    expect(screen.getByRole("dialog", { name: "Edit shift" })).toBeTruthy();
  });

  test("Space, arrows, Space saves the shift in its new cell", async () => {
    show();
    await pickUp();
    expect(said()).toMatch(/^Picked up the shift of Diego Ramirez, Monday/);
    expect(status()).toContain("Moving Diego Ramirez, 10 AM – 6 PM");

    await key("ArrowRight");
    expect(said()).toBe("Over Diego Ramirez, Tuesday, December 29.");
    await key("ArrowUp");
    expect(said()).toBe("Over Priya Shah, Tuesday, December 29.");
    expect(status()).toContain("Priya Shah, Tuesday, December 29");
    expect(updateShift).not.toHaveBeenCalled();

    await key("Space");
    expect(updateShift).toHaveBeenCalledExactlyOnceWith({
      shiftId: "s",
      employeeId: priya.id,
      day: "2026-12-29",
      start: "10:00",
      end: "18:00",
      breakMinutes: 30,
      note: "",
    });
    expect(said()).toBe("Dropped on Priya Shah, Tuesday, December 29. Saving.");
    expect(status()).toBeUndefined();
    expect(toast.error).not.toHaveBeenCalled();
  });

  test("keys that come faster than the page is drawn all count", async () => {
    show();
    await pickUp();
    await act(async () => {
      for (const code of ["ArrowRight", "ArrowRight", "ArrowUp", "ArrowUp"]) {
        fireEvent.keyDown(document.body, { code });
      }
      fireEvent.keyDown(document.body, { code: "Enter" });
    });
    expect(updateShift).toHaveBeenCalledWith(
      expect.objectContaining({ employeeId: null, day: "2026-12-30" }),
    );
  });

  test("a refused drop says why and saves nothing", async () => {
    show();
    await pickUp();
    for (let i = 0; i < 3; i += 1) await key("ArrowRight");
    // Down to Lena, whichever row she is in.
    for (let i = 0; i < 5 && !said()?.includes("Lena"); i += 1) {
      await key("ArrowDown");
    }
    await key("Enter");
    expect(toast.error).toHaveBeenCalledExactlyOnceWith(
      "Lena has time off that day.",
      expect.anything(),
    );
    expect(said()).toBe("Not moved. Lena has time off that day.");
    expect(updateShift).not.toHaveBeenCalled();
    expect(document.activeElement).toBe(block(DIEGO_MONDAY));
  });

  test.each(["Escape", "Tab"])("%s cancels", async (code) => {
    show();
    await pickUp();
    await key("ArrowRight");
    await key(code);
    expect(said()).toMatch(/^Move canceled/);
    expect(status()).toBeUndefined();
    await key("Space", { repeat: true });
    expect(updateShift).not.toHaveBeenCalled();
    expect(document.activeElement).toBe(block(DIEGO_MONDAY));
  });

  test("holding Space does not drop the shift again", async () => {
    show();
    await pickUp();
    await key("Space", { repeat: true });
    await key("Space", { repeat: true });
    expect(status()).toContain("Moving Diego Ramirez");
  });

  test("dropping where it came from saves nothing", async () => {
    show();
    await pickUp();
    await key("Space");
    expect(said()).toBe("Not moved. The shift is where it was.");
    expect(updateShift).not.toHaveBeenCalled();
  });

  test("the keyboard stays on the shift, also when the server says no", async () => {
    let answer: (result: ShiftActionResult) => void = () => {};
    vi.mocked(updateShift).mockReturnValue(
      new Promise((resolve) => {
        answer = resolve;
      }),
    );
    show();
    await pickUp();
    await key("ArrowRight");
    await key("Space");
    const moved = block(/^Edit shift: Diego Ramirez, Tuesday, December 29/);
    expect(document.activeElement).toBe(moved);

    await act(async () => answer({ ok: false, error: "Not today." }));
    await waitFor(() => expect(toast.error).toHaveBeenCalledWith("Not today."));
    expect(document.activeElement).toBe(block(DIEGO_MONDAY));
  });

  test("a posted shift counts as an unposted change at once", async () => {
    vi.mocked(updateShift).mockReturnValue(new Promise(() => {}));
    show(demoWeekInput(SATURDAY));
    await pickUp(/^Edit shift: Diego Ramirez, Tuesday, December 22/);
    await key("ArrowLeft");
    await key("Space");
    expect(screen.getByText("Posted · 1 unposted change")).toBeTruthy();
    expect(
      block(/^Edit shift: Diego Ramirez, Monday, December 21.*draft$/),
    ).toBeTruthy();
    expect(updateShift).toHaveBeenCalledWith(
      expect.objectContaining({ employeeId: diego.id, day: "2026-12-21" }),
    );
  });
});
