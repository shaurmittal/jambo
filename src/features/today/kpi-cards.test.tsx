// @vitest-environment jsdom
import { cleanup, render, screen, within } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";
import { buildDemoToday } from "@/lib/demo/today";
import { buildKpis, type KpiPeriod } from "@/lib/domain/kpis";
import { KpiCards } from "./kpi-cards";

afterEach(cleanup);

const SEEDED = "2027-01-01";
const demo = buildDemoToday(
  "northside",
  SEEDED,
  new Date("2027-01-01T15:00:00Z"),
  { storeId: "store-1", timeZone: "America/New_York" },
);

/** The four cards on a later day, when nothing was recorded since the seed. */
function showOn(today: string, period: KpiPeriod) {
  const kpis = buildKpis({
    period,
    today,
    days: demo.dailyMetrics.map((row) => ({
      day: row.business_date,
      salesCents: row.sales_cents,
      cogsCents: row.cogs_cents,
      missedDemandCents: row.missed_demand_cents,
      missedDemandRequests: row.missed_demand_requests,
    })),
    cash: {
      asOfDay: SEEDED,
      horizonDays: 14,
      cashAfterBillsCents: 1_840_000,
      points: [],
    },
    grossMarginTargetPct: 48,
  });
  render(<KpiCards kpis={{ ok: true, data: kpis }} currency="USD" />);
}

const card = (label: string) =>
  within(
    screen
      .getByRole("heading", { name: label })
      .closest<HTMLElement>("[data-slot=card]")!,
  );

test("on the day itself nothing is missing and nothing is said", () => {
  showOn(SEEDED, "week");
  expect(screen.queryByText(/recorded/)).toBeNull();
  expect(screen.queryByText(/As of/)).toBeNull();
});

test("days without sales on record are counted, on the cards made of them", () => {
  showOn("2027-01-05", "week");
  for (const label of ["Sales, last 7 days", "Gross margin"]) {
    expect(card(label).getByText("3 of 7 days recorded")).toBeTruthy();
  }
  expect(screen.getAllByText(/days recorded/)).toHaveLength(2);
  expect(card("Cash after bills due").getByText("As of Jan 1")).toBeTruthy();
});

test("when yesterday is missing, its card keeps its name and shows a dash", () => {
  showOn("2027-01-02", "today");
  const sales = card("Sales yesterday");
  expect(sales.getByText("–")).toBeTruthy();
  expect(sales.getByText("No data yet")).toBeTruthy();
  expect(sales.queryByText(/\$|vs last/)).toBeNull();
  expect(card("Gross margin").getByText("–")).toBeTruthy();
  expect(card("Missed demand").getByText("–")).toBeTruthy();
  expect(screen.queryByText(/days recorded/)).toBeNull();
});

test("requests without a known price are never shown as $0", () => {
  const kpis = buildKpis({
    period: "week",
    today: SEEDED,
    days: [],
    demand: [
      { day: "2026-12-30", missedCents: null, requests: 2, withoutPrice: 2 },
    ],
    cash: null,
    grossMarginTargetPct: 48,
  });
  render(<KpiCards kpis={{ ok: true, data: kpis }} currency="USD" />);
  const missed = card("Missed demand");
  expect(missed.getByText("No price known")).toBeTruthy();
  expect(missed.getByText("2 requests without a price")).toBeTruthy();
  expect(missed.queryByText(/\$/)).toBeNull();
});
