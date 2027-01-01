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
import { COPY_NEEDS_EMPTY_WEEK } from "@/lib/domain/copy-week";
import type { WeekViewInput } from "@/lib/domain/schedule-view";
import { demoWeekInput, draftShift } from "@/lib/domain/test-support/demo-week";
import { copyLastWeek, postWeek } from "./actions/week";
import { ScheduleBoard } from "./schedule-board";
import type { CopyWeekResult, PostWeekResult } from "./week-schema";

vi.mock("./actions/coverage", () => ({ checkCoverage: vi.fn() }));
vi.mock("@/features/recommendations/actions", () => ({}));
vi.mock("./actions/shifts", () => ({}));
vi.mock("./actions/team", () => ({}));
vi.mock("./actions/week", () => ({ copyLastWeek: vi.fn(), postWeek: vi.fn() }));
const toast = vi.hoisted(() => ({ error: vi.fn(), success: vi.fn() }));
vi.mock("sonner", () => ({ toast }));

const SATURDAY = "2026-12-26";
const posted = demoWeekInput(SATURDAY);
const empty = demoWeekInput(SATURDAY, "empty");
const add = (
  week: WeekViewInput,
  ...shifts: WeekViewInput["shifts"][number][]
) => ({ ...week, shifts: [...week.shifts, ...shifts] });
/** Never posted, one shift, no problems. */
const draftWeek = add(
  empty,
  draftShift("new", "sam", "2026-12-29", "16:00", "20:00"),
);

const board = (input: WeekViewInput, canManage = true) => (
  <ScheduleBoard
    currency="USD"
    canManage={canManage}
    input={canManage ? input : { ...input, rates: null }}
    teamTimeOff={canManage ? [] : null}
    suggestions={[]}
  />
);
const button = (name: RegExp | string) => screen.getByRole("button", { name });
const isOff = (element: HTMLElement) =>
  element.getAttribute("aria-disabled") === "true";
/** What a screen reader says after the button's name. */
const description = (element: HTMLElement) =>
  document.getElementById(element.getAttribute("aria-describedby") ?? "")
    ?.textContent;
/** The first one on the page. The drag and drop has a line of its own. */
const report = () => screen.getAllByRole("status")[0];

/** An answer that comes when the test says so. */
function later<Result>() {
  let answer: (result: Result) => void = () => {};
  const promise = new Promise<Result>((resolve) => (answer = resolve));
  return { promise, answer };
}

beforeEach(() => vi.clearAllMocks());
afterEach(cleanup);

describe("staff", () => {
  test("get no Copy, no Post and no warnings list", () => {
    const odd = draftShift("odd", "lena", SATURDAY, "12:00", "16:00");
    render(board(add(posted, odd), false));
    for (const name of [/copy/i, /post/i, /warning/i]) {
      expect(screen.queryByRole("button", { name })).toBeNull();
    }
  });
});

describe("Copy last week", () => {
  test("is off when the week has shifts, and says why", async () => {
    render(board(posted));
    const copy = button("Copy last week");
    expect(isOff(copy)).toBe(true);
    // Not the "disabled" attribute, which takes it away from the keyboard.
    expect(copy.hasAttribute("disabled")).toBe(false);
    expect(copy.tabIndex).toBe(0);
    expect(description(copy)).toBe(COPY_NEEDS_EMPTY_WEEK);
    // A tap opens the reason and copies nothing.
    fireEvent.click(copy);
    const panel = await screen.findByRole("dialog", {
      name: "Can't copy into this week",
    });
    expect(panel.textContent).toContain(COPY_NEEDS_EMPTY_WEEK);
    expect(copyLastWeek).not.toHaveBeenCalled();
  });

  test("copies once, and reports only after the server's yes", async () => {
    const { promise, answer } = later<CopyWeekResult>();
    vi.mocked(copyLastWeek).mockReturnValue(promise);
    render(board(empty));
    const copy = button("Copy last week");
    expect(isOff(copy)).toBe(false);
    expect(copy.hasAttribute("aria-haspopup")).toBe(false);
    fireEvent.click(copy);
    fireEvent.click(copy);
    expect(copyLastWeek).toHaveBeenCalledExactlyOnceWith({
      weekStart: "2026-12-28",
    });
    expect(copy.textContent).toBe("Copying…");
    expect(isOff(copy)).toBe(true);
    expect(report().textContent).toBe("");

    const lena = { employeeId: demoEmployees.lena.id, reason: "time_off" };
    await act(async () =>
      answer({
        ok: true,
        copied: 22,
        skipped: [
          { ...lena, day: "2026-12-31" },
          { ...lena, day: "2027-01-01" },
        ] as Extract<CopyWeekResult, { ok: true }>["skipped"],
      }),
    );
    expect(report().textContent).toContain(
      "Copied 22 shifts. Skipped 2: Lena is off Thursday and Friday.",
    );
    expect(toast.success).not.toHaveBeenCalled();

    fireEvent.click(button("Dismiss this message"));
    expect(report().textContent).toBe("");
    expect(document.activeElement).toBe(report());
  });

  test("shows the server's no", async () => {
    vi.mocked(copyLastWeek).mockResolvedValue({
      ok: false,
      error: "The server said no.",
    });
    render(board(empty));
    fireEvent.click(button("Copy last week"));
    await waitFor(() =>
      expect(report().textContent).toContain("The server said no."),
    );
    expect(button("Copy last week").textContent).toBe("Copy last week");
  });
});

describe("Post to team, when it is off", () => {
  const onDayOff = draftShift("off", "lena", "2026-12-31", "10:00", "14:00");
  test.each([
    ["never posted and empty", empty, /no shifts yet/, "Nothing to post yet"],
    ["nothing changed since", posted, /Nothing has changed/, "Already posted"],
    [
      "a shift needs fixing",
      add(draftWeek, onDayOff),
      /1 shift needs fixing before/,
      "Can't post yet",
    ],
  ])("%s", async (_name, input, reason, title) => {
    render(board(input));
    const post = button("Post to team");
    expect(isOff(post)).toBe(true);
    expect(description(post)).toMatch(reason);
    fireEvent.click(post);
    const panel = await screen.findByRole("dialog", { name: title });
    expect(panel.textContent).toMatch(reason);
    expect(screen.queryByRole("alertdialog")).toBeNull();
  });
});

describe("the posting dialog", () => {
  function open(input: WeekViewInput) {
    const page = render(board(input));
    fireEvent.click(button("Post to team"));
    return { ...page, dialog: within(screen.getByRole("alertdialog")) };
  }
  const facts = () =>
    Object.fromEntries(
      [...screen.getByRole("alertdialog").querySelectorAll("dt")].map((dt) => [
        dt.textContent,
        dt.nextElementSibling?.firstElementChild?.textContent,
      ]),
    );

  test("says what posting does, word for word, and never 'send'", () => {
    const { dialog } = open(draftWeek);
    expect(
      dialog.getByText(
        "Posting marks this week as final. Sending it to your team by text arrives with the shop floor app.",
      ),
    ).toBeTruthy();
    const names = dialog.getAllByRole("button").map((el) => el.textContent);
    expect(names).toEqual(["Cancel", "Post week", "Close"]);
  });

  test("shows the numbers of the summary strip", () => {
    const odd = draftShift("odd", "lena", SATURDAY, "12:00", "16:00");
    open(add(posted, odd));
    expect(facts()).toEqual({
      "Unposted changes": "1",
      Hours: "150.5",
      "Labor cost": "$2,687.50",
      Labor: "7%",
      "Open shifts": "0",
      Warnings: "6",
    });
    const strip = document.querySelector('[aria-label="Week summary"]');
    for (const text of ["Hours150.5", "$2,687.50", "Labor7%", "Warnings6"]) {
      expect(strip?.textContent).toContain(text);
    }
  });

  test("a first post has no count of changes", () => {
    open(draftWeek);
    expect(facts()).not.toHaveProperty("Unposted changes");
  });

  test("posts once, waits for the server, then closes", async () => {
    const { promise, answer } = later<PostWeekResult>();
    vi.mocked(postWeek).mockReturnValue(promise);
    const { dialog } = open(draftWeek);
    const post = dialog.getByRole("button", { name: "Post week" });
    fireEvent.click(post);
    fireEvent.click(post);
    expect(postWeek).toHaveBeenCalledExactlyOnceWith({
      weekStart: "2026-12-28",
    });
    expect(post.textContent).toBe("Posting…");
    // It cannot be closed now: a no would have no place to show.
    fireEvent.click(dialog.getByRole("button", { name: "Cancel" }));
    expect(screen.getByRole("alertdialog")).toBeTruthy();
    expect(screen.getAllByText("Draft")).toHaveLength(1);

    await act(async () => answer({ ok: true }));
    await waitFor(() => expect(screen.queryByRole("alertdialog")).toBeNull());
  });

  test("stays open with the server's sentence after a no", async () => {
    vi.mocked(postWeek).mockResolvedValue({
      ok: false,
      error: "The server said no.",
    });
    const { dialog } = open(draftWeek);
    fireEvent.click(dialog.getByRole("button", { name: "Post week" }));
    expect((await dialog.findByRole("alert")).textContent).toBe(
      "The server said no.",
    );
    // Closing and opening again starts clean.
    fireEvent.click(dialog.getByRole("button", { name: "Cancel" }));
    await waitFor(() => expect(screen.queryByRole("alertdialog")).toBeNull());
    fireEvent.click(button("Post to team"));
    expect(screen.queryByRole("alert")).toBeNull();
  });
});

describe("the warnings list", () => {
  const input = add(
    empty,
    draftShift("odd", "sam", "2026-12-30", "12:00", "16:00"),
    draftShift("open", null, "2026-12-29", "02:00", "05:00"),
    draftShift("off", "lena", "2026-12-31", "12:00", "16:00"),
  );
  const CARD = "Warnings: 3. See the list";

  test("there is no button without warnings", () => {
    render(board(posted));
    expect(screen.queryByRole("button", { name: /^Warnings/ })).toBeNull();
    expect(screen.getByText("All clear")).toBeTruthy();
  });

  test("puts what needs fixing first, in words", () => {
    render(board(input));
    fireEvent.click(button(CARD));
    const sheet = within(screen.getByRole("dialog"));
    expect(
      sheet.getAllByRole("region").map((el) => el.getAttribute("aria-label")),
    ).toEqual(["Needs fixing", "Worth a look"]);
    const entries = sheet
      .getAllByRole("listitem")
      .map((item) => item.textContent);
    expect(entries).toEqual([
      "Lena NovakThu, Dec 31 · 12 – 4 PMLena has time off that day.",
      "Open shiftTue, Dec 29 · 2 – 5 AMThis shift is more than an hour outside opening hours, or the store is closed that day.",
      "Sam CarterWed, Dec 30 · 12 – 4 PMSam isn't available for all of this shift.",
    ]);
  });

  test("an entry closes the list and goes to its shift, on its day", async () => {
    // jsdom has no layout, so both places a shift can be count as on screen.
    // The grid comes second, so this finds the phone view, on the right day.
    const rects = vi
      .spyOn(Element.prototype, "getClientRects")
      .mockReturnValue([{}] as unknown as DOMRectList);
    const scrollIntoView = vi.fn();
    Element.prototype.scrollIntoView = scrollIntoView;

    render(board(input));
    fireEvent.click(button(CARD));
    fireEvent.click(
      within(screen.getByRole("dialog")).getByRole("button", { name: /Lena/ }),
    );
    const place = '[data-shift-id="off"]';
    await waitFor(() =>
      expect(document.activeElement?.matches(place)).toBe(true),
    );
    expect(screen.queryByRole("dialog")).toBeNull();
    expect(
      screen.getByRole("heading", { name: "Thursday, December 31" }),
    ).toBeTruthy();
    expect(scrollIntoView).toHaveBeenCalledTimes(1);
    // The ring for somebody who came with the mouse goes with the keyboard.
    const shift = document.activeElement as HTMLElement;
    expect(shift.dataset.pointedOut).toBe("");
    act(() => shift.blur());
    expect(shift.dataset.pointedOut).toBeUndefined();
    rects.mockRestore();
  });
});
