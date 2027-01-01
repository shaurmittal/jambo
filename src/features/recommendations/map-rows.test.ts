import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { buildDemoToday } from "@/lib/demo/today";
import { mapPendingRows, type PendingRow } from "./map-rows";

const [reorder, markdown] = buildDemoToday(
  "northside",
  "2026-12-22",
  new Date("2026-12-22T15:00:00Z"),
  { storeId: "store-1", timeZone: "America/New_York" },
).recommendations.map((row, index): PendingRow => ({
  ...row,
  id: `rec-${index}`,
}));

beforeEach(() => {
  vi.spyOn(console, "error").mockImplementation(() => {});
});
afterEach(() => vi.restoreAllMocks());

test("keeps the order and gives the card what it needs", () => {
  const cards = mapPendingRows([reorder, markdown]);
  expect(cards.map(({ id }) => id)).toEqual(["rec-0", "rec-1"]);
  expect(cards[0]).toMatchObject({
    kind: "reorder",
    title: "Reorder Nike Air Max 90",
    confidence: "early",
    impactCents: 108_000,
    payload: { supplier: "Nike", arrivesOn: "2027-01-05" },
  });
  expect(cards[0].reasonsAgainst).toHaveLength(2);
  expect(console.error).not.toHaveBeenCalled();
});

test.each<[string, Partial<PendingRow>]>([
  ["a payload of another kind", { payload: markdown.payload }],
  ["evidence that is empty", { evidence: {} }],
  ["a metric without its chip", { metrics: { secret: 7200 } }],
  ["no reason against", { reasons_against: [] }],
])("leaves out a row with %s, and logs it without its contents", (_, odd) => {
  const cards = mapPendingRows([{ ...reorder, ...odd }, markdown]);
  expect(cards.map(({ id }) => id)).toEqual(["rec-1"]);
  expect(vi.mocked(console.error).mock.calls).toEqual([
    ["Recommendation rec-0 (reorder) does not fit its shape and is not shown."],
  ]);
});
