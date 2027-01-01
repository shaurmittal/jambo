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
import {
  approveRecommendation,
  skipRecommendation,
  undoRecommendation,
} from "@/features/recommendations/actions";
import { mapPendingRows } from "@/features/recommendations/map-rows";
import type {
  ApproveInput,
  ApproveResult,
  PendingRecommendation,
} from "@/features/recommendations/types";
import { demoEmployees } from "@/lib/demo/schedule";
import { buildDemoToday } from "@/lib/demo/today";
import { suggestShifts } from "@/lib/domain/suggest-shifts";
import { demoWeekInput } from "@/lib/domain/test-support/demo-week";
import { RecommendationsSection } from "./recommendations-section";

vi.mock("@/features/recommendations/actions", () => ({
  approveRecommendation: vi.fn(),
  skipRecommendation: vi.fn(),
  undoRecommendation: vi.fn(),
}));
const toastError = vi.hoisted(() => vi.fn());
vi.mock("sonner", () => ({ toast: { error: toastError } }));

// ---------------------------------------------------------------------------
// The demo's three suggestions, built the way the seed builds them
// ---------------------------------------------------------------------------

const MONDAY = "2026-12-21";
const TIME_ZONE = "America/New_York";
const now = new Date("2026-12-21T15:00:00Z");
const week = demoWeekInput(MONDAY);

const [reorder, markdown] = mapPendingRows(
  buildDemoToday("northside", MONDAY, now, {
    storeId: "any",
    timeZone: TIME_ZONE,
  }).recommendations.map((row, index) => ({ ...row, id: `seeded-${index}` })),
  MONDAY,
);
const [made] = suggestShifts({
  week,
  now,
  currency: "USD",
  isDemo: true,
  isCalibrating: true,
  existing: [],
}).suggestions;
const shift: PendingRecommendation = {
  ...made,
  id: "made",
  kind: "add_shift",
  category: "staffing",
  isFromToday: true,
};
const all = [reorder, markdown, shift];

const REORDER = "Reorder Nike Air Max 90";
const MARKDOWN = "Mark down Fall Boots 25%";
const SHIFT = "Add Sam on Saturday, 12 to 4 PM";
const NOTHING_SENT =
  "Approved. Nothing was sent, because no supplier is connected. Copy the order on Purchasing and send it yourself.";
const PRICE_NOT_CHANGED =
  "Approved. No price was changed, because no POS is connected. Change it at your register.";

const section = (recommendations: PendingRecommendation[]) => (
  <RecommendationsSection
    suggestions={{ recommendations, weeks: { [week.weekStart]: week } }}
    currency="USD"
    timeZone={TIME_ZONE}
  />
);
const button = (name: string) => screen.getByRole("button", { name });
const press = (name: string) => fireEvent.click(button(name));
const dialog = () => within(screen.getByRole("dialog"));
const change = (label: string, value: string) =>
  fireEvent.change(dialog().getByLabelText(label), { target: { value } });
const isOff = (element: HTMLElement) =>
  element.getAttribute("aria-disabled") === "true";

const needsConnection: ApproveResult = {
  ok: true,
  outcome: "needs_connection",
  message: NOTHING_SENT,
  weekStart: null,
};
/** The order and the price each have words of their own. */
const answerOf = async ({ recommendationId }: ApproveInput) =>
  recommendationId === markdown.id
    ? { ...needsConnection, message: PRICE_NOT_CHANGED }
    : needsConnection;

beforeEach(() => {
  vi.mocked(approveRecommendation).mockImplementation(answerOf);
  vi.mocked(skipRecommendation).mockResolvedValue({ ok: true });
  vi.mocked(undoRecommendation).mockResolvedValue({ ok: true });
});
afterEach(() => {
  cleanup();
  vi.clearAllMocks();
});

// ---------------------------------------------------------------------------
// What the cards say
// ---------------------------------------------------------------------------

describe("the cards", () => {
  const card = (title: string) => {
    const heading = screen.getByRole("heading", { name: title });
    return within(heading.closest<HTMLElement>("[data-slot=card]")!);
  };

  test("one that has waited is not called last night's", () => {
    render(section([{ ...reorder, isFromToday: false }, markdown]));
    expect(
      screen.getByRole("heading", { name: "2 recommendations" }),
    ).toBeTruthy();
  });

  test("each has its evidence, its numbers, a reason for and one against", () => {
    render(section(all));
    expect(
      screen.getByRole("heading", {
        name: "3 recommendations from last night",
      }),
    ).toBeTruthy();

    const first = card(REORDER);
    expect(first.getAllByText("out of stock")).toHaveLength(4);
    expect(first.getByText("7 requests in 10 days")).toBeTruthy();
    expect(first.getByText("12 pairs · $1,080 · arrives Jan 4")).toBeTruthy();

    const second = card(MARKDOWN);
    expect(second.getByText("-25%")).toBeTruthy();
    expect(second.getByText("$120")).toBeTruthy();
    expect(second.getByText("$90")).toBeTruthy();
    expect(second.getByText("31 in stock · up to $2,790 back")).toBeTruthy();

    const third = card(SHIFT);
    expect(third.getByText("Sat 12 – 4 PM")).toBeTruthy();
    expect(third.getByText("+38% traffic surge")).toBeTruthy();
    expect(
      third.getByRole("img", {
        name: "Saturday traffic peaks at 1pm, 38% above a normal Saturday.",
      }),
    ).toBeTruthy();
    expect(
      third.getByText("4 hours · $72 · Sam at 20 of 24 hours"),
    ).toBeTruthy();

    for (const [title, { reasonsFor, reasonsAgainst }] of [
      [REORDER, reorder],
      [MARKDOWN, markdown],
      [SHIFT, shift],
    ] as const) {
      expect(card(title).getByText(reasonsFor[0])).toBeTruthy();
      expect(
        card(title).getByText("Watch out:").parentElement?.textContent,
      ).toBe(`Watch out: ${reasonsAgainst[0]}`);
    }
  });

  test("the other reasons open and close", () => {
    render(section([reorder]));
    const more = button(`See all reasons: ${REORDER}`);
    expect(more.getAttribute("aria-expanded")).toBe("false");
    fireEvent.click(more);
    expect(more.getAttribute("aria-expanded")).toBe("true");
    expect(screen.getByText(reorder.reasonsAgainst[1])).toBeTruthy();
    expect(button(`Show fewer reasons: ${REORDER}`)).toBe(more);
  });

  test("with nothing waiting it says so", () => {
    render(section([]));
    expect(
      screen.getByText(
        "You're all caught up. Jambo will have new suggestions tomorrow morning.",
      ),
    ).toBeTruthy();
  });
});

// ---------------------------------------------------------------------------
// Deciding
// ---------------------------------------------------------------------------

describe("approve", () => {
  test("an order says that nothing was sent, and stays as a row with Undo", async () => {
    const { rerender } = render(section(all));
    press(`Approve: ${REORDER}`);
    expect(await screen.findByText(NOTHING_SENT)).toBeTruthy();
    expect(approveRecommendation).toHaveBeenCalledWith({
      recommendationId: "seeded-0",
    });
    expect(
      screen.queryByRole("button", { name: `Edit: ${REORDER}` }),
    ).toBeNull();

    // The refreshed page no longer sends it.
    rerender(section([markdown, shift]));
    expect(screen.getByText(NOTHING_SENT)).toBeTruthy();
    expect(
      screen.getByRole("heading", {
        name: "2 recommendations from last night",
      }),
    ).toBeTruthy();
    // It stays where its card was.
    const [first] = screen.getAllByRole("button", { name: /^(Undo|Approve):/ });
    expect(first).toBe(button(`Undo: ${REORDER}`));
  });

  test("a markdown goes the same way", async () => {
    render(section([markdown]));
    press(`Approve: ${MARKDOWN}`);
    expect(await screen.findByText(PRICE_NOT_CHANGED)).toBeTruthy();
    expect(approveRecommendation).toHaveBeenCalledWith({
      recommendationId: "seeded-1",
    });
  });

  test("a shift says where it went, with a link to that week", async () => {
    const message =
      "Approved. Sam is on the schedule for Sat 12 to 4 PM as a draft.";
    vi.mocked(approveRecommendation).mockResolvedValue({
      ok: true,
      outcome: "done",
      message,
      weekStart: MONDAY,
    });
    render(section([shift]));
    press(`Approve: ${SHIFT}`);
    expect(await screen.findByText(message)).toBeTruthy();
    expect(
      screen.getByRole("link", { name: "View schedule" }).getAttribute("href"),
    ).toBe(`/schedule?week=${MONDAY}`);
  });

  test("two presses send it once, and the other cards wait", async () => {
    let answer: (result: ApproveResult) => void = () => {};
    vi.mocked(approveRecommendation).mockReturnValue(
      new Promise((resolve) => {
        answer = resolve;
      }),
    );
    render(section(all));
    const approve = button(`Approve: ${REORDER}`);
    fireEvent.click(approve);
    fireEvent.click(approve);
    expect(approve.textContent).toBe("Approving…");
    expect(isOff(approve)).toBe(true);
    press(`Approve: ${MARKDOWN}`);
    expect(approveRecommendation).toHaveBeenCalledTimes(1);

    await act(async () => answer(needsConnection));
    expect(screen.getByText(NOTHING_SENT)).toBeTruthy();
    expect(isOff(button(`Approve: ${MARKDOWN}`))).toBe(false);
  });

  test("a refusal says why and keeps the card", async () => {
    const error =
      "Sam already has a shift then. Edit the suggestion or skip it.";
    vi.mocked(approveRecommendation).mockResolvedValue({ ok: false, error });
    render(section(all));
    press(`Approve: ${SHIFT}`);
    await waitFor(() => expect(toastError).toHaveBeenCalledWith(error));
    expect(isOff(button(`Approve: ${SHIFT}`))).toBe(false);
    expect(screen.queryByRole("button", { name: /^Undo:/ })).toBeNull();
  });

  test("no answer at all is a refusal too", async () => {
    vi.mocked(approveRecommendation).mockRejectedValue(new Error("offline"));
    render(section([reorder]));
    press(`Approve: ${REORDER}`);
    await waitFor(() =>
      expect(toastError).toHaveBeenCalledWith(
        "Jambo couldn't be reached. Check your connection, then try again.",
      ),
    );
    expect(button(`Approve: ${REORDER}`)).toBeTruthy();
  });
});

describe("edit", () => {
  test("the markdown to 15%", async () => {
    render(section(all));
    press(`Edit: ${MARKDOWN}`);
    expect(dialog().getByText("$90")).toBeTruthy();
    change("Percent off", "15");
    expect(dialog().getByText("$102")).toBeTruthy();
    expect(
      dialog().getByText(
        "You give up $18 each, $558 in total. If all 31 sell, $3,162 comes back.",
      ),
    ).toBeTruthy();
    fireEvent.click(
      dialog().getByRole("button", { name: "Approve with changes" }),
    );
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
    expect(approveRecommendation).toHaveBeenCalledWith({
      recommendationId: "seeded-1",
      payload: { ...markdown.payload, percentOff: 15 },
    });
    expect(
      screen.getByText(`${PRICE_NOT_CHANGED} You changed it to 15% off.`),
    ).toBeTruthy();
  });

  test("without a change it is a plain approval", async () => {
    render(section([markdown]));
    press(`Edit: ${MARKDOWN}`);
    fireEvent.click(dialog().getByRole("button", { name: "Approve" }));
    await screen.findByText(PRICE_NOT_CHANGED);
    expect(approveRecommendation).toHaveBeenCalledWith({
      recommendationId: "seeded-1",
    });
  });

  test("the order follows what is typed, and refuses what is not a number", () => {
    render(section([reorder]));
    press(`Edit: ${REORDER}`);
    expect(dialog().getByText("12 pairs · $1,080")).toBeTruthy();
    change("Size 9", "6");
    expect(dialog().getByText("14 pairs · $1,260")).toBeTruthy();

    change("Size 9", "");
    expect(dialog().getByText("Type a whole number, 0 or more.")).toBeTruthy();
    expect(isOff(dialog().getByRole("button", { name: /^Approve/ }))).toBe(
      true,
    );

    for (const size of ["8.5", "9", "9.5", "10"]) change(`Size ${size}`, "0");
    expect(
      dialog().getByText("Order at least one pair, or skip this suggestion."),
    ).toBeTruthy();
    fireEvent.submit(dialog().getByRole("button", { name: /^Approve/ }));
    expect(approveRecommendation).not.toHaveBeenCalled();
  });

  test("the shift is checked like one on the Schedule page", async () => {
    render(section([shift]));
    press(`Edit: ${SHIFT}`);
    expect(dialog().getByText("4 hours · $72")).toBeTruthy();
    expect(dialog().getByText("Sam at 20 of 24 hours that week")).toBeTruthy();

    change("Employee", demoEmployees.priya.id);
    expect(dialog().getByText("This can't be approved")).toBeTruthy();
    expect(dialog().getByText("Priya already has a shift then.")).toBeTruthy();
    expect(isOff(dialog().getByRole("button", { name: /^Approve/ }))).toBe(
      true,
    );

    change("Employee", demoEmployees.lena.id);
    expect(
      dialog().getByText("Worth a look. You can still approve."),
    ).toBeTruthy();
    change("End", "17:00");
    fireEvent.click(
      dialog().getByRole("button", { name: "Approve with changes" }),
    );
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
    expect(approveRecommendation).toHaveBeenCalledWith({
      recommendationId: "made",
      payload: {
        employeeId: demoEmployees.lena.id,
        startsAt: "2026-12-26T17:00:00.000Z",
        endsAt: "2026-12-26T22:00:00.000Z",
        breakMinutes: 0,
      },
    });
  });

  test("a refusal shows in the dialog, which stays open", async () => {
    const error = "This suggestion was already decided on.";
    vi.mocked(approveRecommendation).mockResolvedValue({ ok: false, error });
    render(section([markdown]));
    press(`Edit: ${MARKDOWN}`);
    change("Percent off", "15");
    fireEvent.click(
      dialog().getByRole("button", { name: "Approve with changes" }),
    );
    expect(await dialog().findByText(error)).toBeTruthy();
    expect(toastError).not.toHaveBeenCalled();
    // It is about what was sent, so it goes when something is changed.
    change("Percent off", "20");
    expect(dialog().queryByText(error)).toBeNull();
  });
});

describe("skip", () => {
  const open = (title: string) => {
    press(`Skip: ${title}`);
    return dialog();
  };

  test("with a reason", async () => {
    render(section(all));
    const popover = open(MARKDOWN);
    const reason = popover.getByRole("button", {
      name: "I disagree with the numbers",
    });
    fireEvent.click(reason);
    expect(reason.getAttribute("aria-pressed")).toBe("true");
    fireEvent.click(popover.getByRole("button", { name: "Skip" }));
    expect(await screen.findByText("Skipped.")).toBeTruthy();
    expect(skipRecommendation).toHaveBeenCalledWith({
      recommendationId: "seeded-1",
      reason: "disagree_with_numbers",
    });
  });

  test("without one", async () => {
    render(section(all));
    const popover = open(MARKDOWN);
    fireEvent.click(popover.getByRole("button", { name: "Skip" }));
    await screen.findByText("Skipped.");
    expect(skipRecommendation).toHaveBeenCalledWith({
      recommendationId: "seeded-1",
    });
  });

  test("in the owner's own words", async () => {
    render(section(all));
    const popover = open(MARKDOWN);
    expect(popover.queryByLabelText("In your words")).toBeNull();
    fireEvent.click(popover.getByRole("button", { name: "Other" }));
    fireEvent.change(popover.getByLabelText("In your words"), {
      target: { value: " Sale next week " },
    });
    fireEvent.click(popover.getByRole("button", { name: "Skip" }));
    await screen.findByText("Skipped.");
    expect(skipRecommendation).toHaveBeenCalledWith({
      recommendationId: "seeded-1",
      reason: "other",
      note: "Sale next week",
    });
  });
});

describe("undo", () => {
  test("brings the card back", async () => {
    const { rerender } = render(section(all));
    press(`Approve: ${REORDER}`);
    await screen.findByText(NOTHING_SENT);
    rerender(section([markdown, shift]));

    press(`Undo: ${REORDER}`);
    expect(undoRecommendation).toHaveBeenCalledWith({
      recommendationId: "seeded-0",
    });
    rerender(section(all));
    await waitFor(() => expect(button(`Approve: ${REORDER}`)).toBeTruthy());
    expect(screen.queryByText(NOTHING_SENT)).toBeNull();
  });

  test("that is refused keeps the row", async () => {
    const error = "The shift was changed since, so this can't be undone.";
    vi.mocked(undoRecommendation).mockResolvedValue({ ok: false, error });
    render(section([reorder]));
    press(`Approve: ${REORDER}`);
    await screen.findByText(NOTHING_SENT);
    press(`Undo: ${REORDER}`);
    await waitFor(() => expect(toastError).toHaveBeenCalledWith(error));
    expect(screen.getByText(NOTHING_SENT)).toBeTruthy();
  });

  test("the keyboard goes to the place of the card, and back", async () => {
    const { rerender } = render(section([reorder]));
    button(`Approve: ${REORDER}`).focus();
    press(`Approve: ${REORDER}`);
    await screen.findByText(NOTHING_SENT);
    await waitFor(() =>
      expect(document.activeElement?.textContent).toContain(NOTHING_SENT),
    );
    rerender(section([]));
    expect(document.activeElement?.tagName).toBe("LI");
  });
});
