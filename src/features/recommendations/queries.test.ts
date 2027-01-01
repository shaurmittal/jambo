import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { readWeekInput } from "@/features/schedule/read-week";
import { fakeSupabase } from "@/features/schedule/test-support/fake-supabase";
import { requireViewer } from "@/lib/auth/current-store";
import { buildDemoToday } from "@/lib/demo/today";
import { suggestShifts } from "@/lib/domain/suggest-shifts";
import { demoWeekInput } from "@/lib/domain/test-support/demo-week";
import { getPendingRecommendations } from "./queries";

// "server-only" exists inside Next.js and nowhere else.
vi.mock("server-only", () => ({}));
vi.mock("@/lib/auth/current-store", () => ({ requireViewer: vi.fn() }));
vi.mock("@/features/schedule/read-week", () => ({ readWeekInput: vi.fn() }));

const MONDAY = "2026-12-21";
const NOW = new Date("2026-12-21T13:00:00Z");
const week = demoWeekInput(MONDAY);

const [reorder] = buildDemoToday("northside", MONDAY, NOW, {
  storeId: "store-1",
  timeZone: "America/New_York",
}).recommendations;
const [sam] = suggestShifts({
  week,
  now: NOW,
  currency: "USD",
  isDemo: true,
  isCalibrating: true,
  existing: [],
}).suggestions;
const rows = [
  { ...reorder, id: "rec-1" },
  {
    id: "rec-2",
    kind: "add_shift",
    category: "staffing",
    title: sam.title,
    summary: sam.summary,
    metrics: sam.metrics,
    reasons_for: sam.reasonsFor,
    reasons_against: sam.reasonsAgainst,
    evidence: sam.evidence,
    for_date: sam.forDate,
    payload: sam.payload,
    confidence: sam.confidence,
    impact_cents: sam.impactCents,
  },
];

function signIn(role: string | null, supabase: { client: object }) {
  const store = { id: "store-1", ...week.settings };
  vi.mocked(requireViewer).mockResolvedValue({
    supabase: supabase.client,
    membership: role && { role, store },
  } as never);
}

beforeEach(() => {
  vi.useFakeTimers({ now: NOW });
  vi.clearAllMocks();
  vi.mocked(readWeekInput).mockResolvedValue(week);
});
afterEach(() => vi.useRealTimers());

test.each(["staff", null])(
  "%s: nothing, and nothing is asked",
  async (role) => {
    const supabase = fakeSupabase();
    signIn(role, supabase);
    expect(await getPendingRecommendations()).toEqual({
      recommendations: [],
      weeks: {},
    });
    expect(supabase.calls).toEqual([]);
    expect(readWeekInput).not.toHaveBeenCalled();
  },
);

test("an owner gets the cards, and the week of the suggested shift", async () => {
  const supabase = fakeSupabase({ data: rows });
  signIn("owner", supabase);
  const { recommendations, weeks } = await getPendingRecommendations();
  expect(recommendations.map(({ title }) => title)).toEqual([
    "Reorder Nike Air Max 90",
    "Add Sam on Saturday, 12 to 4 PM",
  ]);
  expect(weeks).toEqual({ [MONDAY]: week });

  const asked = (method: string) =>
    supabase.calls.filter((call) => call.method === method);
  expect(asked("eq").map(({ args }) => args)).toEqual([
    ["store_id", "store-1"],
    ["status", "pending"],
  ]);
  expect(asked("or")[0].args).toEqual([
    "expires_at.is.null,expires_at.gt.2026-12-21T13:00:00.000Z",
  ]);
  expect(asked("order")[0].args).toEqual([
    "impact_cents",
    { ascending: false },
  ]);
});

test("the day a reorder arrives is counted from the store's own today", async () => {
  // Jan 5 in Delhi and in UTC, still Jan 4 in the store.
  vi.setSystemTime(new Date("2027-01-05T03:00:00Z"));
  signIn("owner", fakeSupabase({ data: [rows[0]] }));
  const { recommendations } = await getPendingRecommendations();
  // It was made on Dec 21, with a delivery 14 days later.
  expect(recommendations[0].payload).toMatchObject({
    arrivesOn: "2027-01-18",
  });
});
