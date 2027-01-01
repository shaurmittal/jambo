// @vitest-environment jsdom
import { cleanup, render, screen, within } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import type { TodayData } from "./queries";
import { TodayForStaff, TodayPage } from "./today-page";

vi.mock("next/navigation", () => ({
  useRouter: () => ({ replace: vi.fn() }),
}));
vi.mock("@/features/recommendations/actions", () => ({
  approveRecommendation: vi.fn(),
  skipRecommendation: vi.fn(),
  undoRecommendation: vi.fn(),
}));

afterEach(cleanup);

const nothingRead: TodayData = {
  greeting: "Good morning, Maya.",
  weather: null,
  period: "today",
  currency: "USD",
  timeZone: "America/New_York",
  kpis: { ok: false },
  suggestions: { ok: false },
  floor: { ok: false },
  activity: { ok: false },
  comingUp: { rows: [], isIncomplete: true },
};

test("when nothing could be read, every part says so and the page still stands", () => {
  const { container } = render(<TodayPage {...nothingRead} />);
  expect(screen.getByRole("heading", { level: 1 }).textContent).toBe(
    "Good morning, Maya.",
  );
  expect(screen.getAllByText("Couldn't load. Reload the page.")).toHaveLength(
    4,
  );
  expect(screen.getByText("Jambo couldn't load its suggestions")).toBeTruthy();
  // Not knowing is not the same as nothing waiting, and no number is made up.
  expect(container.textContent).not.toMatch(/caught up|decision.* approval|\$/);
  for (const words of ["who is on", "what happened today", "all of this"]) {
    expect(
      screen.getByText(`Jambo couldn't load ${words}. Reload the page.`),
    ).toBeTruthy();
  }
});

test("a store without any data yet has dashes, not zeros", () => {
  render(
    <TodayPage
      {...nothingRead}
      kpis={{
        ok: true,
        data: {
          period: "today",
          range: { from: "2026-12-20", to: "2026-12-20" },
          comparedWith: { from: "2026-12-13", to: "2026-12-13" },
          daysRecorded: 0,
          sales: null,
          grossMargin: null,
          missedDemand: null,
          cash: null,
          salesSeries: null,
          missedDemandSeries: null,
          highestMissedDay: null,
        },
      }}
      suggestions={{ ok: true, data: { recommendations: [], weeks: {} } }}
    />,
  );
  const numbers = within(screen.getByRole("region", { name: "Key numbers" }));
  expect(numbers.getAllByText("No data yet")).toHaveLength(4);
  expect(numbers.queryByText(/\d/)).toBeNull();
  expect(screen.getAllByText(/You're all caught up\./).length).toBeGreaterThan(
    0,
  );
});

test("staff are told who the page is for and where their shifts are", () => {
  render(<TodayForStaff greeting="Good morning, Theo." />);
  expect(
    screen.getByText(
      "Today is for the store's owner and managers. Your shifts are on the Schedule page.",
    ),
  ).toBeTruthy();
  expect(
    screen
      .getByRole("link", { name: "Open the schedule" })
      .getAttribute("href"),
  ).toBe("/schedule");
});
