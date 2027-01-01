import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { getViewer } from "@/lib/auth/current-store";
import { demoEmployees } from "@/lib/demo/schedule";
import type { StaffingSuggestion } from "@/lib/domain/recommendation-payloads";
import { demoWeekInput } from "@/lib/domain/test-support/demo-week";
import { readWeekInput } from "../read-week";
import { fakeSupabase } from "../test-support/fake-supabase";
import { checkCoverage } from "./coverage";

// What is read and what is handed over. The rule itself has its own tests in
// src/lib/domain/suggest-shifts.test.ts.
vi.mock("@/lib/auth/current-store", () => ({ getViewer: vi.fn() }));
vi.mock("../read-week", () => ({ readWeekInput: vi.fn() }));
vi.mock("next/cache", () => ({ refresh: vi.fn() }));

const MONDAY = "2026-12-21";
const week = demoWeekInput(MONDAY);
const store = {
  id: "store-1",
  currency: "USD",
  isDemo: true,
  calibrationStartedOn: "2026-12-17",
  ...week.settings,
};
const samsShift = {
  employeeId: demoEmployees.sam.id,
  startsAt: "2026-12-26T17:00:00.000Z",
  endsAt: "2026-12-26T21:00:00.000Z",
  breakMinutes: 0,
};

function signIn(role: "owner" | "staff", supabase: { client: object }) {
  vi.mocked(getViewer).mockResolvedValue({
    supabase: supabase.client,
    user: { id: "user-1", email: "someone@example.com" },
    membership: { role, store },
  } as never);
}

const savedWith = (supabase: ReturnType<typeof fakeSupabase>) =>
  supabase.calls.find(({ method }) => method === "rpc")?.args as [
    string,
    { new_suggestions: StaffingSuggestion[]; filled_suggestions: string[] },
  ];

beforeEach(() => {
  vi.useFakeTimers({ now: new Date("2026-12-21T13:00:00Z") });
  vi.mocked(readWeekInput).mockResolvedValue(week);
});
afterEach(() => vi.useRealTimers());

test("staff cannot run it, and nothing is read", async () => {
  const supabase = fakeSupabase();
  signIn("staff", supabase);
  expect(await checkCoverage({ weekStart: MONDAY })).toMatchObject({
    ok: false,
  });
  expect(supabase.calls).toEqual([]);
});

test("a day that does not start a week is refused", async () => {
  signIn("owner", fakeSupabase());
  expect(await checkCoverage({ weekStart: "2026-12-22" })).toMatchObject({
    ok: false,
    error: expect.stringContaining("which week"),
  });
});

test("hands over the Sam suggestion for the viewer's own store", async () => {
  const supabase = fakeSupabase({ data: [] }, { data: [{ id: "new" }] });
  signIn("owner", supabase);
  expect(await checkCoverage({ weekStart: MONDAY })).toEqual({
    ok: true,
    added: 1,
    waiting: 1,
    hasGaps: true,
    hasForecast: true,
    shortUntil: null,
  });
  const [name, given] = savedWith(supabase);
  expect(name).toBe("save_staffing_suggestions");
  expect(given).toMatchObject({
    target_store: "store-1",
    filled_suggestions: [],
  });
  expect(given.new_suggestions).toMatchObject([
    { title: "Add Sam on Saturday, 12 to 4 PM", confidence: "early" },
  ]);
});

test("one that is waiting already is not made again", async () => {
  const row = { id: "old", status: "pending", payload: samsShift };
  const supabase = fakeSupabase({ data: [row] }, { data: [] });
  signIn("owner", supabase);
  expect(await checkCoverage({ weekStart: MONDAY })).toMatchObject({
    added: 0,
    waiting: 1,
  });
  expect(savedWith(supabase)[1]).toMatchObject({
    new_suggestions: [],
    filled_suggestions: [],
  });
});

test("one whose gap is gone is let go", async () => {
  const payload = {
    ...samsShift,
    startsAt: "2026-12-23T17:00:00.000Z",
    endsAt: "2026-12-23T21:00:00.000Z",
  };
  const supabase = fakeSupabase(
    { data: [{ id: "old", status: "pending", payload }] },
    { data: [{ id: "new" }] },
  );
  signIn("owner", supabase);
  expect(await checkCoverage({ weekStart: MONDAY })).toMatchObject({
    added: 1,
    waiting: 1,
  });
  expect(savedWith(supabase)[1].filled_suggestions).toEqual(["old"]);
});
