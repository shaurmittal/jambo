import { beforeEach, describe, expect, test, vi } from "vitest";
import { loadCheckRows } from "@/features/schedule/actions/check-rows";
import { readWeekInput } from "@/features/schedule/read-week";
import { fakeSupabase } from "@/features/schedule/test-support/fake-supabase";
import { getViewer } from "@/lib/auth/current-store";
import { demoEmployees } from "@/lib/demo/schedule";
import { buildDemoToday } from "@/lib/demo/today";
import type {
  AddShiftPayload,
  MarkdownPayload,
  ReorderPayload,
} from "@/lib/domain/recommendation-payloads";
import { demoWeekInput, draftShift } from "@/lib/domain/test-support/demo-week";
import {
  approveRecommendation,
  skipRecommendation,
  undoRecommendation,
} from "./actions";

// The order of the steps and what is handed to the database functions. What
// those functions write is tested against the real database in tests/db/.
vi.mock("@/lib/auth/current-store", () => ({ getViewer: vi.fn() }));
vi.mock("@/features/schedule/actions/check-rows", () => ({
  loadCheckRows: vi.fn(),
}));
vi.mock("@/features/schedule/read-week", () => ({ readWeekInput: vi.fn() }));
const refresh = vi.hoisted(() => vi.fn());
vi.mock("next/cache", () => ({ refresh }));

const SATURDAY = "2026-12-26";
const ID = "33333333-3333-4333-8333-333333333333";
const { sam } = demoEmployees;
const week = demoWeekInput(SATURDAY);
const store = { id: "store-1", ...week.settings };

const shiftPayload: AddShiftPayload = {
  employeeId: sam.id,
  startsAt: "2026-12-26T17:00:00.000Z",
  endsAt: "2026-12-26T21:00:00.000Z",
  breakMinutes: 0,
};
const [reorderPayload, markdownPayload] = buildDemoToday(
  "northside",
  "2026-12-22",
  new Date("2026-12-22T15:00:00Z"),
  { storeId: "store-1", timeZone: "America/New_York" },
).recommendations.map(({ payload }) => payload) as [
  ReorderPayload,
  MarkdownPayload,
];

const saved = (kind: string, payload: object, status = "pending") => ({
  data: { id: ID, kind, status, payload },
});
const savedShift = saved("add_shift", shiftPayload);

function signIn(role: "owner" | "staff", supabase: { client: object }) {
  vi.mocked(getViewer).mockResolvedValue({
    supabase: supabase.client,
    user: { id: "user-1", email: "someone@example.com" },
    membership: { role, store },
  } as never);
}

/** Signs in an owner whose requests get these answers, in order. */
function asOwner(...answers: Parameters<typeof fakeSupabase>) {
  const supabase = fakeSupabase(...answers);
  signIn("owner", supabase);
  return {
    ...supabase,
    /** The calls of a database function: its name and what it was given. */
    rpcs: () =>
      supabase.calls
        .filter(({ method }) => method === "rpc")
        .map(({ args }) => args),
  };
}

const refusedWith = (code: string) => ({ error: { code, message: "no" } });

beforeEach(() => {
  vi.clearAllMocks();
  vi.spyOn(console, "error").mockImplementation(() => {});
  vi.mocked(readWeekInput).mockResolvedValue(week);
  vi.mocked(loadCheckRows).mockImplementation(
    async (_supabase, _store, employeeId) => ({
      ...week,
      shifts: [],
      employees: week.employees.filter(({ id }) => id === employeeId),
    }),
  );
});

describe("who may", () => {
  test.each([
    ["approve", () => approveRecommendation({ recommendationId: ID })],
    ["skip", () => skipRecommendation({ recommendationId: ID })],
    ["undo", () => undoRecommendation({ recommendationId: ID })],
  ])("%s refuses everyone but owners and managers", async (_, act) => {
    vi.mocked(getViewer).mockResolvedValue(null);
    expect(await act()).toMatchObject({
      ok: false,
      error: expect.stringContaining("signed out"),
    });

    const supabase = fakeSupabase();
    signIn("staff", supabase);
    expect(await act()).toEqual({
      ok: false,
      error: "Only an owner or a manager can change Jambo's suggestions.",
    });
    expect(supabase.calls).toEqual([]);
  });
});

describe("approving a shift", () => {
  const approve = (payload?: AddShiftPayload) =>
    approveRecommendation({
      recommendationId: ID,
      ...(payload && { payload }),
    });

  test("writes it in one call, and says what is on the schedule", async () => {
    const db = asOwner(savedShift, {});
    expect(await approve()).toEqual({
      ok: true,
      outcome: "done",
      message:
        "Approved. Sam is on the schedule for Sat 12 to 4 PM as a draft.",
      weekStart: "2026-12-21",
    });
    expect(db.rpcs()).toEqual([
      [
        "approve_recommendation",
        { target_recommendation: ID, outcome: "done" },
      ],
    ]);
    expect(db.calls).toContainEqual({
      method: "eq",
      args: ["store_id", "store-1"],
    });
    expect(refresh).toHaveBeenCalledTimes(1);
  });

  test("says so when it is an open shift", async () => {
    asOwner(savedShift, {});
    expect(await approve({ ...shiftPayload, employeeId: null })).toMatchObject({
      message:
        "Approved. An open shift is on the schedule for Sat 12 to 4 PM as a draft.",
    });
  });

  test("writes nothing when the person already has a shift then", async () => {
    const db = asOwner(savedShift);
    vi.mocked(loadCheckRows).mockResolvedValue({
      ...week,
      shifts: [draftShift("other", "sam", SATURDAY, "14:00", "18:00")],
      employees: week.employees.filter(({ id }) => id === sam.id),
    });
    expect(await approve()).toEqual({
      ok: false,
      error: "Sam already has a shift then. Edit the suggestion or skip it.",
    });
    expect(db.rpcs()).toEqual([]);
  });

  test("adds nobody when the gap was filled since", async () => {
    const db = asOwner(savedShift);
    vi.mocked(readWeekInput).mockResolvedValue({
      ...week,
      shifts: [
        ...week.shifts,
        draftShift("by hand", "lena", SATURDAY, "12:00", "16:00"),
      ],
    });
    expect(await approve()).toEqual({
      ok: false,
      error:
        "Those hours have enough people now, so nothing was added. Skip this one, or add a shift on the Schedule page.",
    });
    expect(db.rpcs()).toEqual([]);
  });

  test("with changes: sends the changed shift", async () => {
    const db = asOwner(savedShift, {});
    const payload = { ...shiftPayload, endsAt: "2026-12-26T22:00:00.000Z" };
    const sneaky = { ...payload, status: "published", store_id: "store-2" };
    expect(await approve(sneaky)).toMatchObject({
      message:
        "Approved. Sam is on the schedule for Sat 12 to 5 PM as a draft.",
    });
    expect(db.rpcs()[0][1]).toEqual({
      target_recommendation: ID,
      outcome: "done",
      edited_payload: payload,
    });
  });

  test.each<[string, Partial<AddShiftPayload>]>([
    [
      "Choose a time on a quarter hour.",
      { startsAt: "2026-12-26T17:07:00.000Z" },
    ],
    ["Choose a break of up to 4 hours.", { breakMinutes: 7 }],
    [
      "Keep the shift in the same week, or add it on the Schedule page.",
      {
        startsAt: "2026-12-28T17:00:00.000Z",
        endsAt: "2026-12-28T21:00:00.000Z",
      },
    ],
    ["A shift ends after it starts.", { endsAt: shiftPayload.startsAt }],
    [
      "Something in the form is missing. Check it again.",
      { breakMinutes: undefined },
    ],
  ])("with changes the form would not send: %s", async (error, changes) => {
    const db = asOwner(savedShift);
    expect(await approve({ ...shiftPayload, ...changes })).toEqual({
      ok: false,
      error,
    });
    expect(db.rpcs()).toEqual([]);
  });

  test("a second press after a lost answer hears that it was decided", async () => {
    const db = asOwner(saved("add_shift", shiftPayload, "approved"));
    expect(await approve()).toEqual({
      ok: false,
      error: "This suggestion was already decided on.",
    });
    expect(loadCheckRows).not.toHaveBeenCalled();
    expect(db.rpcs()).toEqual([]);
  });
});

describe("approving what Jambo cannot carry out", () => {
  const approveWith = (payload: ReorderPayload | MarkdownPayload) =>
    approveRecommendation({ recommendationId: ID, payload });

  test.each([
    [
      "reorder",
      reorderPayload,
      "Approved. Nothing was sent, because no supplier is connected. Copy the order on Purchasing and send it yourself.",
    ],
    [
      "markdown",
      markdownPayload,
      "Approved. No price was changed, because no POS is connected. Change it at your register.",
    ],
  ])(
    "a %s says what did not happen, and what to do now",
    async (kind, payload, message) => {
      const db = asOwner(saved(kind, payload), {});
      expect(await approveRecommendation({ recommendationId: ID })).toEqual({
        ok: true,
        outcome: "needs_connection",
        message,
        weekStart: null,
      });
      expect(db.rpcs()).toEqual([
        [
          "approve_recommendation",
          { target_recommendation: ID, outcome: "needs_connection" },
        ],
      ]);
    },
  );

  test("an edited reorder changes the quantities and nothing else", async () => {
    const db = asOwner(saved("reorder", reorderPayload), {});
    const sizes = [
      { size: "10", quantity: 0 },
      { size: "9.5", quantity: 1 },
      { size: "9", quantity: 2 },
      { size: "8.5", quantity: 3 },
    ];
    await approveWith({
      style: "Something else",
      supplier: "My cousin",
      unitCostCents: 1,
      arrivesOn: "2030-01-01",
      sizes,
    });
    expect(db.rpcs()[0][1]).toMatchObject({
      // In the order Jambo saved them.
      edited_payload: { ...reorderPayload, sizes: sizes.toReversed() },
    });
  });

  test("an edited reorder with other sizes, or no pairs, is refused", async () => {
    const other = reorderPayload.sizes.with(0, { size: "12", quantity: 1 });
    const none = reorderPayload.sizes.map((one) => ({ ...one, quantity: 0 }));
    for (const [sizes, error] of [
      [
        other,
        "The sizes don't match this suggestion. Reload the page, then try again.",
      ],
      [
        reorderPayload.sizes.slice(1),
        "The sizes don't match this suggestion. Reload the page, then try again.",
      ],
      [none, "Order at least one pair, or skip this suggestion."],
    ] as const) {
      const db = asOwner(saved("reorder", reorderPayload));
      expect(
        await approveWith({ ...reorderPayload, sizes: [...sizes] }),
      ).toEqual({ ok: false, error });
      expect(db.rpcs()).toEqual([]);
    }
  });

  test("an edited markdown changes the percent and nothing else", async () => {
    const db = asOwner(saved("markdown", markdownPayload), {});
    await approveWith({
      style: "Something else",
      percentOff: 15,
      originalPriceCents: 1,
      units: 1,
    });
    expect(db.rpcs()[0][1]).toMatchObject({
      edited_payload: { ...markdownPayload, percentOff: 15 },
    });
  });

  test("a percent the form does not offer is refused", async () => {
    asOwner(saved("markdown", markdownPayload));
    expect(await approveWith({ ...markdownPayload, percentOff: 90 })).toEqual({
      ok: false,
      error: "A markdown is at most 70%.",
    });
  });

  test("a payload of another kind is refused", async () => {
    const db = asOwner(saved("markdown", markdownPayload));
    expect(await approveWith(reorderPayload)).toMatchObject({ ok: false });
    expect(db.rpcs()).toEqual([]);
  });
});

describe("skipping and undoing", () => {
  test("sends the reason, and a note only with the reason Other", async () => {
    const inputs = [
      [{}, {}],
      [{ reason: "not_now", note: "typed before" }, { reason: "not_now" }],
      [
        { reason: "other", note: "  My cousin covers it " },
        { reason: "other", note: "My cousin covers it" },
      ],
      [{ reason: "other", note: "  " }, { reason: "other" }],
    ] as const;
    for (const [why, sent] of inputs) {
      const db = asOwner({});
      expect(
        await skipRecommendation({ recommendationId: ID, ...why }),
      ).toEqual({ ok: true });
      expect(db.rpcs()).toEqual([
        ["skip_recommendation", { target_recommendation: ID, ...sent }],
      ]);
    }
  });

  test("a note that is too long is refused", async () => {
    asOwner();
    expect(
      await skipRecommendation({
        recommendationId: ID,
        reason: "other",
        note: "a".repeat(201),
      }),
    ).toEqual({ ok: false, error: "Keep the reason under 200 letters." });
  });

  test("undo is one call", async () => {
    const db = asOwner({});
    expect(await undoRecommendation({ recommendationId: ID })).toEqual({
      ok: true,
    });
    expect(db.rpcs()).toEqual([
      ["undo_recommendation", { target_recommendation: ID }],
    ]);
  });
});

describe("what the database refuses, in plain words", () => {
  test.each([
    [
      "42501",
      "This suggestion is gone, or it isn't yours to decide. Reload the page.",
    ],
    ["JM001", "This suggestion was already decided on."],
    ["JM002", "The time for this suggestion has passed."],
    ["JM003", "There is nothing to undo here. Reload the page."],
    [
      "JM004",
      "The shift was changed, posted or deleted since, so this can't be undone. Change it on the Schedule page.",
    ],
    [
      "23P01",
      "This person already has a shift then. Edit the suggestion or skip it.",
    ],
  ])("%s", async (code, error) => {
    asOwner(savedShift, refusedWith(code));
    expect(await approveRecommendation({ recommendationId: ID })).toEqual({
      ok: false,
      error,
    });
    asOwner(refusedWith(code));
    expect(await skipRecommendation({ recommendationId: ID })).toEqual({
      ok: false,
      error,
    });
    asOwner(refusedWith(code));
    expect(await undoRecommendation({ recommendationId: ID })).toEqual({
      ok: false,
      error,
    });
  });

  test("a suggestion that is not in this store is not found", async () => {
    asOwner({ data: null });
    expect(await approveRecommendation({ recommendationId: ID })).toMatchObject(
      { ok: false, error: expect.stringContaining("isn't yours to decide") },
    );
  });

  test("anything else stays on the server", async () => {
    asOwner(savedShift, refusedWith("XX000"));
    expect(await approveRecommendation({ recommendationId: ID })).toEqual({
      ok: false,
      error: "Jambo couldn't save that change. Try again in a minute.",
    });
    expect(console.error).toHaveBeenCalled();
    expect(refresh).not.toHaveBeenCalled();
  });
});
