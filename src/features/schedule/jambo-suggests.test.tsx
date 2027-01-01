// @vitest-environment jsdom
import {
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
  within,
} from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import {
  approveRecommendation,
  undoRecommendation,
} from "@/features/recommendations/actions";
import type { PendingShiftSuggestion } from "@/features/recommendations/map-rows";
import { suggestShifts } from "@/lib/domain/suggest-shifts";
import { demoWeekInput } from "@/lib/domain/test-support/demo-week";
import { checkCoverage } from "./actions/coverage";
import { ScheduleBoard } from "./schedule-board";

vi.mock("./actions/coverage", () => ({ checkCoverage: vi.fn() }));
vi.mock("./actions/shifts", () => ({}));
vi.mock("./actions/week", () => ({}));
vi.mock("./actions/team", () => ({}));
vi.mock("@/features/recommendations/actions", () => ({
  approveRecommendation: vi.fn(),
  skipRecommendation: vi.fn(),
  undoRecommendation: vi.fn(),
}));
const toast = vi.hoisted(() => ({ error: vi.fn(), success: vi.fn() }));
vi.mock("sonner", () => ({ toast }));

const MONDAY = "2026-12-21";
const week = demoWeekInput(MONDAY);
const [made] = suggestShifts({
  week,
  now: new Date("2026-12-21T13:00:00Z"),
  currency: "USD",
  isDemo: true,
  isCalibrating: true,
  existing: [],
}).suggestions;
const sam: PendingShiftSuggestion = {
  ...made,
  id: "rec-1",
  kind: "add_shift",
  category: "staffing",
  isFromToday: true,
};

const board = (suggestions: PendingShiftSuggestion[] | null) => (
  <ScheduleBoard
    currency="USD"
    canManage={suggestions !== null}
    input={suggestions ? week : { ...week, rates: null }}
    teamTimeOff={suggestions && []}
    suggestions={suggestions}
  />
);
const strip = () => screen.queryByRole("region", { name: "Jambo suggests" });

beforeEach(() => vi.clearAllMocks());
afterEach(cleanup);

test("says what, how much, why and why not, with the three buttons", () => {
  render(board([sam]));
  const text = strip()?.textContent;
  expect(text).toContain(
    "Add Sam on Saturday, 12 to 4 PM · 4 hours · $72 · Sam at 20 of 24 hours",
  );
  expect(text).toContain("Saturday's forecast is 38% above a normal Saturday.");
  expect(text).toContain("Watch out: Adds $72 in labor.");
  for (const verb of ["Approve", "Edit", "Skip"]) {
    expect(
      screen.getByRole("button", { name: `${verb}: ${sam.title}` }),
    ).toBeTruthy();
  }
});

test("is not there without suggestions, and staff get no button either", () => {
  const { unmount } = render(board([]));
  expect(strip()).toBeNull();
  expect(screen.getByRole("button", { name: "Check coverage" })).toBeTruthy();
  unmount();

  render(board(null));
  expect(strip()).toBeNull();
  expect(screen.queryByRole("button", { name: "Check coverage" })).toBeNull();
});

test("after Approve the row stays with Undo, without a link to this page", async () => {
  const message =
    "Approved. Sam is on the schedule for Sat 12 to 4 PM as a draft.";
  vi.mocked(approveRecommendation).mockResolvedValue({
    ok: true,
    outcome: "done",
    message,
    weekStart: week.weekStart,
  });
  vi.mocked(undoRecommendation).mockResolvedValue({ ok: true });
  const { rerender } = render(board([sam]));
  fireEvent.click(screen.getByRole("button", { name: /^Approve: / }));
  expect(await screen.findByText(message)).toBeTruthy();
  expect(approveRecommendation).toHaveBeenCalledWith({
    recommendationId: "rec-1",
  });
  // The refreshed page no longer sends it.
  rerender(board([]));
  expect(within(strip()!).queryByRole("link")).toBeNull();

  fireEvent.click(screen.getByRole("button", { name: /^Undo: / }));
  await waitFor(() => expect(undoRecommendation).toHaveBeenCalled());
});

test("Check coverage asks for the week shown, and says what it found", async () => {
  vi.mocked(checkCoverage).mockResolvedValue({
    ok: true,
    added: 0,
    waiting: 0,
    hasGaps: false,
    hasForecast: true,
    shortUntil: null,
  });
  render(board([]));
  fireEvent.click(screen.getByRole("button", { name: "Check coverage" }));
  await waitFor(() =>
    expect(toast.success).toHaveBeenCalledWith(
      "No shift to add. Nothing still to come this week is short for 2 hours or more.",
    ),
  );
  expect(checkCoverage).toHaveBeenCalledWith({ weekStart: MONDAY });

  vi.mocked(checkCoverage).mockResolvedValue({ ok: false, error: "No." });
  fireEvent.click(screen.getByRole("button", { name: "Check coverage" }));
  await waitFor(() => expect(toast.error).toHaveBeenCalledWith("No."));
});
