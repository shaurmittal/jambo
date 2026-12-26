import { beforeEach, describe, expect, test, vi } from "vitest";
import { getViewer } from "@/lib/auth/current-store";
import { demoEmployees } from "@/lib/demo/schedule";
import { COPY_NEEDS_EMPTY_WEEK } from "@/lib/domain/copy-week";
import type { PlannedShift } from "@/lib/domain/schedule-types";
import { demoWeekInput, draftShift } from "@/lib/domain/test-support/demo-week";
import { fakeSupabase } from "../test-support/fake-supabase";
import { UNKNOWN_WEEK } from "../week-schema";
import { loadTeamCheckRows } from "./check-rows";
import { copyLastWeek, postWeek } from "./week";

// The order of the steps and what is written. Row Level Security and
// `post_schedule_week` are tested against the real database in tests/db/.
vi.mock("@/lib/auth/current-store", () => ({ getViewer: vi.fn() }));
vi.mock("./check-rows", () => ({ loadTeamCheckRows: vi.fn() }));
const refresh = vi.hoisted(() => vi.fn());
vi.mock("next/cache", () => ({ refresh }));

const SATURDAY = "2026-12-26";
const THIS_WEEK = "2026-12-21";
const EMPTY_WEEK = "2026-12-28";
const { lena, sam } = demoEmployees;
const thisWeek = demoWeekInput(SATURDAY);
const emptyWeek = demoWeekInput(SATURDAY, "empty");
const store = { id: "store-1", ...thisWeek.settings };

/** A shift of the empty week. */
const added = draftShift("new", "sam", "2026-12-29", "16:00", "20:00");
/** One on a day off: an error, which has to be put right first. */
const onDayOff = draftShift("off", "lena", "2026-12-31", "10:00", "14:00");

function signIn(
  role: "owner" | "manager" | "staff",
  supabase: { client: object },
) {
  const viewer = {
    supabase: supabase.client,
    user: { id: "user-1", email: "someone@example.com" },
    membership: { role, store },
  };
  vi.mocked(getViewer).mockResolvedValue(viewer as never);
}

/** What the database holds, for both weeks unless told otherwise. */
function saved(...shifts: PlannedShift[]) {
  vi.mocked(loadTeamCheckRows).mockResolvedValue({
    ...emptyWeek,
    shifts: [...thisWeek.shifts, ...shifts],
  });
}

/** The store and the days that were read. */
const daysRead = () =>
  vi
    .mocked(loadTeamCheckRows)
    .mock.calls.map(([, { id }, ...days]) => [id, ...days]);

const methods = (supabase: ReturnType<typeof fakeSupabase>) =>
  supabase.calls.map(({ method }) => method);
const postedAt = (removed = 0) => ({
  data: {
    published_at: "2026-12-26T17:00:00Z",
    removed_since_published: removed,
  },
});
const NEVER_POSTED = { data: null };
const TRY_AGAIN = {
  ok: false,
  error: "Jambo couldn't save that change. Try again in a minute.",
};

beforeEach(() => {
  vi.clearAllMocks();
  vi.spyOn(console, "error").mockImplementation(() => {});
  saved();
});

describe.each([
  ["copyLastWeek", copyLastWeek],
  ["postWeek", postWeek],
])("%s", (_name, act) => {
  test("refuses somebody who is signed out, in no store, or staff", async () => {
    vi.mocked(getViewer).mockResolvedValue(null);
    expect(await act({ weekStart: EMPTY_WEEK })).toMatchObject({
      ok: false,
      error: expect.stringContaining("signed out"),
    });

    const refused = {
      ok: false,
      error: "Only an owner or a manager can change the schedule.",
    };
    const supabase = fakeSupabase();
    vi.mocked(getViewer).mockResolvedValue({
      supabase: supabase.client,
      membership: null,
    } as never);
    expect(await act({ weekStart: EMPTY_WEEK })).toEqual(refused);
    signIn("staff", supabase);
    expect(await act({ weekStart: EMPTY_WEEK })).toEqual(refused);
    expect(supabase.calls).toEqual([]);
    expect(loadTeamCheckRows).not.toHaveBeenCalled();
    expect(refresh).not.toHaveBeenCalled();
  });

  test("refuses a day that does not start a week, before reading", async () => {
    const supabase = fakeSupabase();
    signIn("owner", supabase);
    for (const weekStart of ["2026-12-29", "2027-02-30", "soon"]) {
      expect(await act({ weekStart })).toEqual({
        ok: false,
        error: UNKNOWN_WEEK,
      });
    }
    expect(supabase.calls).toEqual([]);
    expect(loadTeamCheckRows).not.toHaveBeenCalled();
  });
});

describe("copyLastWeek", () => {
  test("writes every shift with one insert, in the viewer's own store", async () => {
    const supabase = fakeSupabase({});
    signIn("manager", supabase);
    const sneaky = { weekStart: EMPTY_WEEK, store_id: "store-2" };
    const result = await copyLastWeek(sneaky);

    // It reads from the first day of the week before to the day after this one.
    expect(daysRead()).toEqual([["store-1", THIS_WEEK, "2027-01-04"]]);
    expect(methods(supabase)).toEqual(["from", "insert"]);
    expect(supabase.calls[0].args).toEqual(["shifts"]);
    const rows = supabase.written("insert") as Record<string, unknown>[];
    expect(rows).toHaveLength(22);
    // No note, no `published_at`, and no id: the database makes that.
    expect(rows[0]).toStrictEqual({
      store_id: "store-1",
      employee_id: demoEmployees.priya.id,
      starts_at: "2026-12-28T15:00:00.000Z",
      ends_at: "2026-12-28T23:00:00.000Z",
      break_minutes: 30,
      status: "draft",
      source: "copied",
    });
    expect(
      rows.every(
        ({ store_id, status, source }) =>
          store_id === "store-1" && status === "draft" && source === "copied",
      ),
    ).toBe(true);

    expect(result).toStrictEqual({
      ok: true,
      copied: 22,
      skipped: [
        { employeeId: lena.id, day: "2026-12-31", reason: "time_off" },
        { employeeId: lena.id, day: "2027-01-01", reason: "time_off" },
      ],
    });
    expect(refresh).toHaveBeenCalledTimes(1);
  });

  test("only fills an empty week", async () => {
    const supabase = fakeSupabase();
    signIn("owner", supabase);
    saved(added);
    expect(await copyLastWeek({ weekStart: EMPTY_WEEK })).toEqual({
      ok: false,
      error: COPY_NEEDS_EMPTY_WEEK,
    });
    expect(supabase.calls).toEqual([]);
    // The page was out of date, or the button would have been off.
    expect(refresh).toHaveBeenCalledTimes(1);
  });

  test("says so when the week before is empty too", async () => {
    const supabase = fakeSupabase();
    signIn("owner", supabase);
    vi.mocked(loadTeamCheckRows).mockResolvedValue({
      ...emptyWeek,
      // Of the week after the target, so neither week has any.
      shifts: [draftShift("later", "sam", "2027-01-04", "16:00", "20:00")],
    });
    expect(await copyLastWeek({ weekStart: EMPTY_WEEK })).toEqual({
      ok: false,
      error: "The week before this one has no shifts to copy.",
    });
    expect(supabase.calls).toEqual([]);
  });

  test("a copy that would overlap is left out, not sent", async () => {
    const supabase = fakeSupabase({});
    signIn("owner", supabase);
    vi.mocked(loadTeamCheckRows).mockResolvedValue({
      ...emptyWeek,
      shifts: [
        draftShift("early", "sam", THIS_WEEK, "05:00", "09:00"),
        draftShift("late", "sam", "2026-12-23", "16:00", "20:00"),
        // Ends on the target week's first morning.
        draftShift("night", "sam", "2026-12-27", "22:00", "06:00"),
      ],
    });
    expect(await copyLastWeek({ weekStart: EMPTY_WEEK })).toEqual({
      ok: true,
      copied: 2,
      skipped: [{ employeeId: sam.id, day: EMPTY_WEEK, reason: "overlap" }],
    });
    expect(supabase.written("insert")).toHaveLength(2);
  });

  test("writes nothing when every shift is skipped", async () => {
    const supabase = fakeSupabase();
    signIn("owner", supabase);
    vi.mocked(loadTeamCheckRows).mockResolvedValue({
      ...emptyWeek,
      // Lena's Thursday, a week before her day off.
      shifts: [draftShift("lena", "lena", "2026-12-24", "10:00", "14:00")],
    });
    expect(await copyLastWeek({ weekStart: EMPTY_WEEK })).toMatchObject({
      ok: true,
      copied: 0,
    });
    expect(supabase.calls).toEqual([]);
  });

  test("the database's own rule against double bookings", async () => {
    const message = 'violates exclusion constraint "shifts_no_overlap"';
    signIn("owner", fakeSupabase({ error: { code: "23P01", message } }));
    expect(await copyLastWeek({ weekStart: EMPTY_WEEK })).toEqual({
      ok: false,
      error:
        "Nothing was copied. Somebody just added a shift that one of these would overlap. Look at the week, then try again.",
    });
    expect(refresh).toHaveBeenCalledTimes(1);
  });

  test("an error it does not know stays on the server", async () => {
    const message = 'violates check constraint "secret_name"';
    signIn("owner", fakeSupabase({ error: { code: "23514", message } }));
    expect(await copyLastWeek({ weekStart: EMPTY_WEEK })).toEqual(TRY_AGAIN);
    expect(refresh).not.toHaveBeenCalled();
  });
});

describe("postWeek", () => {
  const post = () => postWeek({ weekStart: EMPTY_WEEK });

  test("reads the week, then posts it with one call", async () => {
    const supabase = fakeSupabase(NEVER_POSTED, { data: { any: "row" } });
    signIn("manager", supabase);
    saved(added);
    const sneaky = { weekStart: EMPTY_WEEK, target_store: "store-2" };
    // Only yes. Nothing of the row comes back.
    expect(await postWeek(sneaky)).toStrictEqual({ ok: true });

    // One day more on each side, as on the page.
    expect(daysRead()).toEqual([["store-1", "2026-12-27", "2027-01-04"]]);
    expect(supabase.calls).toContainEqual({
      method: "eq",
      args: ["store_id", "store-1"],
    });
    const writes = supabase.calls.filter(({ method }) =>
      ["rpc", "insert", "update", "upsert", "delete"].includes(method),
    );
    expect(writes).toEqual([
      {
        method: "rpc",
        args: [
          "post_schedule_week",
          { target_store: "store-1", week_start: EMPTY_WEEK },
        ],
      },
    ]);
    expect(refresh).toHaveBeenCalledTimes(1);
  });

  test("not while a shift needs fixing", async () => {
    const supabase = fakeSupabase(NEVER_POSTED);
    signIn("owner", supabase);
    saved(added, onDayOff);
    expect(await post()).toEqual({
      ok: false,
      error:
        "1 shift needs fixing before this week can be posted. Open Warnings to find it.",
    });
    expect(methods(supabase)).not.toContain("rpc");
    expect(refresh).toHaveBeenCalledTimes(1);
  });

  test("not when there is nothing to post", async () => {
    const supabase = fakeSupabase(NEVER_POSTED, postedAt());
    signIn("owner", supabase);
    expect(await post()).toMatchObject({
      ok: false,
      error: expect.stringContaining("no shifts yet"),
    });
    saved({ ...added, status: "published", publishedAt: new Date(0) });
    expect(await post()).toEqual({
      ok: false,
      error: "Nothing has changed since this week was posted.",
    });
    expect(methods(supabase)).not.toContain("rpc");
  });

  test("a deleted shift is something to post, even with none left", async () => {
    const supabase = fakeSupabase(postedAt(1), {});
    signIn("owner", supabase);
    expect(await post()).toEqual({ ok: true });
  });

  test.each([
    [
      "42501",
      "You can't post this week. Ask the store's owner to check your access.",
    ],
    ["22023", UNKNOWN_WEEK],
  ])("the database's own refusal %s, in plain words", async (code, error) => {
    const message = "raised by post_schedule_week";
    signIn("owner", fakeSupabase(NEVER_POSTED, { error: { code, message } }));
    saved(added);
    expect(await post()).toEqual({ ok: false, error });
  });

  test("an error it does not know stays on the server", async () => {
    const error = { code: "XX000", message: "something internal" };
    signIn("owner", fakeSupabase(NEVER_POSTED, { error }));
    saved(added);
    expect(await post()).toEqual(TRY_AGAIN);
    expect(refresh).not.toHaveBeenCalled();
  });
});
