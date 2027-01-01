import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { buildDemoToday } from "@/lib/demo/today";
import { metricsLine } from "@/lib/domain/recommendation-words";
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
  const cards = mapPendingRows([reorder, markdown], "2026-12-22");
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

test("a reorder that waited a week arrives a week later", () => {
  const [card] = mapPendingRows([reorder], "2026-12-29");
  expect(card.payload).toEqual({
    ...(reorder.payload as object),
    arrivesOn: "2027-01-12",
  });
  expect(metricsLine(card, "USD")).toBe("12 pairs · $1,080 · arrives Jan 12");
});

test.each<[string, Partial<PendingRow>]>([
  ["a payload of another kind", { payload: markdown.payload }],
  ["evidence that is empty", { evidence: {} }],
  ["a metric without its chip", { metrics: { secret: 7200 } }],
  ["no reason against", { reasons_against: [] }],
])("leaves out a row with %s, and logs it without its contents", (_, odd) => {
  const cards = mapPendingRows(
    [{ ...reorder, ...odd }, markdown],
    "2026-12-22",
  );
  expect(cards.map(({ id }) => id)).toEqual(["rec-1"]);
  expect(vi.mocked(console.error).mock.calls).toEqual([
    ["Recommendation rec-0 (reorder) does not fit its shape and is not shown."],
  ]);
});
