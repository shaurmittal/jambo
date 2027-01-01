// @vitest-environment jsdom
import { cleanup, render, screen, within } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";
import {
  buildStatement,
  cashAhead,
  weeklyGrossProfit,
  type Expense,
} from "@/lib/domain/profit";
import { addDays } from "@/lib/time/calendar-day";
import { ProfitPage } from "./profit-page";

afterEach(cleanup);

/** Sixty days of sales and wages up to Dec 31, with an outlook from Jan 1. */
function show(today: string) {
  const all = Array.from({ length: 60 }, (_, index) =>
    addDays("2026-11-02", index),
  );
  const days = all.map((day) => ({
    day,
    salesCents: 1000_00,
    cogsCents: 500_00,
    missedDemandCents: 0,
    missedDemandRequests: 0,
  }));
  const expenses: Expense[] = all.map((day) => ({
    category: "wages",
    day,
    amountCents: 100_00,
    note: null,
  }));
  render(
    <ProfitPage
      currency="USD"
      earnings={{
        ok: true,
        data: {
          statement: buildStatement({ today, days, expenses }),
          weeks: weeklyGrossProfit(days, today),
        },
      }}
      styles={{ ok: true, data: null }}
      cash={{
        ok: true,
        data: cashAhead({
          today,
          cash: {
            asOfDay: "2027-01-01",
            horizonDays: 14,
            cashAfterBillsCents: 18_400_00,
            points: [],
          },
          bills: [
            {
              id: "nike",
              payee: "Nike",
              kind: "supplier",
              amountCents: 3372_00,
              dueOn: "2027-01-04",
              paidOn: null,
            },
          ],
        }),
      }}
    />,
  );
}
const region = (name: string) => within(screen.getByRole("region", { name }));

test("with everything up to date it compares, and warns of nothing", () => {
  show("2027-01-01");
  expect(screen.queryByText(/not complete/)).toBeNull();
  expect(screen.queryByText("Not compared, see below")).toBeNull();
  expect(region("Cash and the bills ahead").queryByText(/past due/)).toBeNull();
});

test("four days without records: nothing looks better, and it says why", () => {
  show("2027-01-05");
  expect(screen.queryByText("better")).toBeNull();
  expect(screen.queryByText("worse")).toBeNull();
  expect(screen.getAllByText("Not compared, see below")).toHaveLength(4);
  expect(
    region("From sales to what is left").getByText(
      /nothing is recorded for sales and wages after Dec 31\./,
    ),
  ).toBeTruthy();
  expect(
    region("Gross profit by week").getByText(
      /^Sales are recorded for 3 of the last seven days/,
    ),
  ).toBeTruthy();
  const cash = region("Cash and the bills ahead");
  expect(cash.getByText(/1 bill past due/).parentElement?.textContent).toBe(
    "1 bill past due: Nike, $3,372.",
  );
  expect(cash.getByText(/worked out on Fri, Jan 1/)).toBeTruthy();
});
