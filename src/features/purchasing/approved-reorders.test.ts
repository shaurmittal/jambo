import { afterEach, expect, test, vi } from "vitest";
import { mapApprovedRows, type ApprovedRow } from "./approved-reorders";

const store = {
  name: "Corner Shoes",
  currency: "USD",
  timeZone: "America/New_York",
  isDemo: false,
};

const payload = (pairs: number) => ({
  style: "Nike Air Max 90",
  supplier: "Nike",
  unitCostCents: 90_00,
  sizes: [{ size: "9", quantity: pairs }],
  arrivesOn: "2027-01-16",
});

type Action = ApprovedRow["actions"][number];
const action = (
  at: string,
  status: Action["status"],
  decision: Partial<Action["decision"]> = {},
): Action => ({
  status,
  created_at: at,
  decision: {
    decision: "approved",
    final_payload: payload(12),
    decided_at: at,
    ...decision,
  },
});

afterEach(() => vi.restoreAllMocks());

test("shows the newest approval that was not undone, as the owner left it", () => {
  const [order] = mapApprovedRows(
    [
      {
        id: "rec-1",
        actions: [
          action("2027-01-02T15:00:00Z", "needs_connection", {
            decision: "edited",
            final_payload: payload(6),
          }),
          action("2027-01-02T14:00:00Z", "undone"),
        ],
      },
    ],
    store,
  );
  expect(order).toMatchObject({
    id: "rec-1",
    isEdited: true,
    payload: { sizes: [{ size: "9", quantity: 6 }] },
  });
  expect(order.text).toContain("Total: 6 pairs");
});

test("the day is the store's, not the one in UTC", () => {
  const [order] = mapApprovedRows(
    [
      {
        id: "rec-1",
        actions: [action("2027-01-03T02:00:00Z", "needs_connection")],
      },
    ],
    store,
  );
  expect(order.approvedOn).toBe("2027-01-02");
});

test("newest approval first", () => {
  const orders = mapApprovedRows(
    [
      {
        id: "old",
        actions: [action("2027-01-01T15:00:00Z", "needs_connection")],
      },
      {
        id: "new",
        actions: [action("2027-01-02T15:00:00Z", "needs_connection")],
      },
    ],
    store,
  );
  expect(orders.map(({ id }) => id)).toEqual(["new", "old"]);
});

test("leaves out what was undone, and what cannot be read", () => {
  const log = vi.spyOn(console, "error").mockImplementation(() => {});
  const orders = mapApprovedRows(
    [
      { id: "none", actions: [] },
      { id: "undone", actions: [action("2027-01-02T15:00:00Z", "undone")] },
      {
        id: "broken",
        actions: [
          action("2027-01-02T15:00:00Z", "needs_connection", {
            final_payload: { secret: 1 },
          }),
        ],
      },
    ],
    store,
  );
  expect(orders).toEqual([]);
  expect(log.mock.calls.flat().join()).toBe(
    "Approved reorder broken does not fit its shape.",
  );
});
