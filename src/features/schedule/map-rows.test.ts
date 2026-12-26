import { describe, expect, test } from "vitest";
import type { CurrentStore } from "@/lib/auth/current-store";
import { buildWeekView } from "@/lib/domain/schedule-view";
import { mapScheduleRows, type ScheduleRows } from "./map-rows";

const store: CurrentStore = {
  id: "store-1",
  name: "Northside Shoes",
  label: "Store 1",
  timeZone: "America/New_York",
  currency: "USD",
  weekStartsOn: 1,
  isDemo: true,
  calibrationStartedOn: null,
  laborTargetPct: 14,
  minStaffOnFloor: 1,
  transactionsPerStaffHour: 4,
  overtimeWeeklyHours: 40,
  minRestHours: 10,
};

// Written the way the database writes them: instants with an offset, times of
// day with seconds.
const rows: ScheduleRows = {
  storeHours: [
    { weekday: 0, opens_at: null, closes_at: null, is_closed: true },
    {
      weekday: 6,
      opens_at: "10:00:00",
      closes_at: "20:00:00",
      is_closed: false,
    },
  ],
  employees: [
    {
      id: "priya",
      full_name: "Priya Shah",
      role_title: "Assistant manager",
      max_weekly_hours: 40,
      color: "brand",
      is_active: true,
    },
  ],
  pay: [{ employee_id: "priya", hourly_rate_cents: 2100 }],
  availability: [
    {
      employee_id: "priya",
      weekday: 6,
      available_from: "00:00:00",
      available_to: "24:00:00",
    },
  ],
  timeOff: [
    { employee_id: "priya", starts_on: "2026-12-22", ends_on: "2026-12-23" },
  ],
  shifts: [
    {
      id: "shift-1",
      employee_id: "priya",
      starts_at: "2026-12-26T15:00:00+00:00",
      ends_at: "2026-12-26T23:00:00+00:00",
      break_minutes: 30,
      note: "Opens the store",
      status: "published",
      source: "manual",
      published_at: "2026-12-18T22:00:00+00:00",
    },
    {
      id: "shift-2",
      employee_id: null,
      starts_at: "2026-12-26T17:00:00+00:00",
      ends_at: "2026-12-26T21:00:00+00:00",
      break_minutes: 0,
      note: null,
      status: "draft",
      source: "jambo",
      published_at: null,
    },
  ],
  forecast: [
    {
      hour_start: "2026-12-26T15:00:00+00:00",
      expected_transactions: 6,
      expected_sales_cents: 57000,
      baseline_transactions: 4,
    },
  ],
  posting: {
    published_at: "2026-12-18T22:00:00+00:00",
    removed_since_published: 2,
  },
};

const context = {
  weekStart: "2026-12-21",
  today: "2026-12-26",
  role: "owner",
  store,
} as const;

describe("mapScheduleRows", () => {
  test("gives the rules the shapes they work on", () => {
    expect(mapScheduleRows(rows, context)).toEqual({
      weekStart: "2026-12-21",
      today: "2026-12-26",
      settings: {
        timeZone: "America/New_York",
        weekStartsOn: 1,
        minStaffOnFloor: 1,
        transactionsPerStaffHour: 4,
        overtimeWeeklyHours: 40,
        minRestHours: 10,
        laborTargetPct: 14,
      },
      openingHours: [
        { weekday: 0, opensAt: null, closesAt: null, isClosed: true },
        {
          weekday: 6,
          opensAt: "10:00:00",
          closesAt: "20:00:00",
          isClosed: false,
        },
      ],
      employees: [
        {
          id: "priya",
          fullName: "Priya Shah",
          roleTitle: "Assistant manager",
          maxWeeklyHours: 40,
          color: "brand",
          isActive: true,
        },
      ],
      rates: { priya: 2100 },
      shifts: [
        {
          id: "shift-1",
          employeeId: "priya",
          startsAt: new Date("2026-12-26T15:00:00Z"),
          endsAt: new Date("2026-12-26T23:00:00Z"),
          breakMinutes: 30,
          note: "Opens the store",
          status: "published",
          source: "manual",
          publishedAt: new Date("2026-12-18T22:00:00Z"),
        },
        {
          id: "shift-2",
          employeeId: null,
          startsAt: new Date("2026-12-26T17:00:00Z"),
          endsAt: new Date("2026-12-26T21:00:00Z"),
          breakMinutes: 0,
          note: null,
          status: "draft",
          source: "jambo",
          publishedAt: null,
        },
      ],
      availability: [
        { employeeId: "priya", weekday: 6, from: "00:00:00", to: "24:00:00" },
      ],
      timeOff: [
        {
          employeeId: "priya",
          startsOn: "2026-12-22",
          endsOn: "2026-12-23",
        },
      ],
      forecastHours: [
        {
          hourStart: new Date("2026-12-26T15:00:00Z"),
          expectedTransactions: 6,
          expectedSalesCents: 57000,
          baselineTransactions: 4,
        },
      ],
      posting: {
        publishedAt: new Date("2026-12-18T22:00:00Z"),
        removedSincePublished: 2,
      },
    });
  });

  test("the rules accept what the database writes", () => {
    const view = buildWeekView(mapScheduleRows(rows, context));
    // 7.5 paid hours at $21. The open shift costs the average rate, also $21.
    expect(view.summary.costCents).toBe(15750 + 8400);
    expect(view.rows[0].cells[5].shifts[0].errors).toEqual([]);
  });

  test("a week that was never posted has no posting", () => {
    const input = mapScheduleRows({ ...rows, posting: null }, context);
    expect(input.posting).toBeNull();
  });
});

describe("pay", () => {
  test("staff get null, whatever the pay rows say", () => {
    const staff = { ...context, role: "staff" } as const;
    expect(mapScheduleRows({ ...rows, pay: null }, staff).rates).toBeNull();
    expect(mapScheduleRows({ ...rows, pay: [] }, staff).rates).toBeNull();
    // This cannot happen, because the query does not ask. If it ever does, the
    // rates still must not go on to the browser.
    expect(mapScheduleRows(rows, staff).rates).toBeNull();
  });

  test("owners and managers without pay rows get an empty list, not null", () => {
    for (const role of ["owner", "manager"] as const) {
      const input = mapScheduleRows({ ...rows, pay: [] }, { ...context, role });
      expect(input.rates).toEqual({});
      // The cost is then known to be incomplete, and the page can say so.
      expect(buildWeekView(input).summary.unpricedShiftCount).toBe(2);
    }
  });
});
