import { beforeEach, describe, expect, test, vi } from "vitest";
import { getViewer } from "@/lib/auth/current-store";
import { demoEmployees } from "@/lib/demo/schedule";
import type { PlannedShift } from "@/lib/domain/schedule-types";
import { demoWeekInput } from "@/lib/domain/test-support/demo-week";
import { loadCheckRows } from "./check-rows";
import { createShift, deleteShift, updateShift } from "./shifts";

// The order of the steps and what is written. Row Level Security and the
// overlap rule are tested against the real database in tests/db/.
vi.mock("@/lib/auth/current-store", () => ({ getViewer: vi.fn() }));
vi.mock("./check-rows", () => ({ loadCheckRows: vi.fn() }));
const refresh = vi.hoisted(() => vi.fn());
vi.mock("next/cache", () => ({ refresh }));

const SATURDAY = "2026-12-26";
const ID = "33333333-3333-4333-8333-333333333333";
const { sam } = demoEmployees;
const week = demoWeekInput(SATURDAY);
const store = { id: "store-1", ...week.settings };

const input = {
  shiftId: ID,
  employeeId: null as string | null,
  day: SATURDAY,
  start: "12:00",
  end: "16:00",
  breakMinutes: 0,
  note: "",
};

type Answer = { data?: unknown; error?: { code: string; message: string } };

/**
 * A stand-in for Supabase. Each request is a chain of calls, and it answers
 * with the next of `answers`. `calls` holds what was asked.
 */
function fakeSupabase(...answers: Answer[]) {
  const calls: { method: string; args: unknown[] }[] = [];
  const chain: object = new Proxy(
    {},
    {
      get: (_, method: string) => {
        if (method === "then") {
          const answer = { data: null, error: null, ...answers.shift() };
          return (done: (value: unknown) => void) => done(answer);
        }
        return (...args: unknown[]) => {
          calls.push({ method, args });
          return chain;
        };
      },
    },
  );
  const written = (method: string) =>
    calls.find((call) => call.method === method)?.args[0];
  return { client: chain, calls, written };
}

function signIn(role: "owner" | "staff", supabase: { client: object }) {
  const viewer = {
    supabase: supabase.client,
    user: { id: "user-1", email: "someone@example.com" },
    membership: { role, store },
  };
  vi.mocked(getViewer).mockResolvedValue(viewer as never);
}

/** A row as the database writes it: 12 to 4 PM on Saturday, posted. */
const postedRow = {
  id: ID,
  employee_id: null,
  starts_at: "2026-12-26T17:00:00+00:00",
  ends_at: "2026-12-26T21:00:00+00:00",
  break_minutes: 0,
  note: null,
  status: "published",
  source: "copied",
  published_at: "2026-12-18T22:00:00+00:00",
};

const checkRows = (shifts: readonly PlannedShift[] = []) => ({
  ...week,
  shifts,
  employees: week.employees.filter(({ id }) => id === sam.id),
});

beforeEach(() => {
  vi.clearAllMocks();
  vi.spyOn(console, "error").mockImplementation(() => {});
  vi.mocked(loadCheckRows).mockResolvedValue(checkRows());
});

describe("who may", () => {
  test.each([
    ["createShift", () => createShift(input)],
    ["updateShift", () => updateShift(input)],
    ["deleteShift", () => deleteShift({ shiftId: ID })],
  ])("%s refuses everyone but owners and managers", async (_name, act) => {
    vi.mocked(getViewer).mockResolvedValue(null);
    expect(await act()).toMatchObject({
      ok: false,
      error: expect.stringContaining("signed out"),
    });

    const supabase = fakeSupabase();
    signIn("staff", supabase);
    expect(await act()).toEqual({
      ok: false,
      error: "Only an owner or a manager can change the schedule.",
    });
    expect(supabase.calls).toEqual([]);
  });
});

describe("createShift", () => {
  test("adds a draft in the viewer's own store", async () => {
    const supabase = fakeSupabase({});
    signIn("owner", supabase);
    const sneaky = { ...input, store_id: "store-2", status: "published" };
    expect(await createShift(sneaky)).toEqual({ ok: true, shiftId: ID });
    expect(supabase.written("insert")).toEqual({
      id: ID,
      store_id: "store-1",
      employee_id: null,
      starts_at: "2026-12-26T17:00:00.000Z",
      ends_at: "2026-12-26T21:00:00.000Z",
      break_minutes: 0,
      note: null,
      status: "draft",
      source: "manual",
    });
    expect(refresh).toHaveBeenCalledTimes(1);
  });

  test("writes nothing when a rule is broken", async () => {
    const supabase = fakeSupabase();
    signIn("owner", supabase);
    const [theirs] = week.shifts.filter(({ employeeId }) => employeeId);
    vi.mocked(loadCheckRows).mockResolvedValue(
      checkRows([
        {
          ...theirs,
          id: "other",
          employeeId: sam.id,
          startsAt: new Date("2026-12-26T18:00:00Z"),
          endsAt: new Date("2026-12-26T23:00:00Z"),
        },
      ]),
    );
    expect(await createShift({ ...input, employeeId: sam.id })).toEqual({
      ok: false,
      error: "Sam already has a shift then.",
    });
    expect(supabase.calls).toEqual([]);
  });

  test("refuses input the dialog would never send", async () => {
    const supabase = fakeSupabase();
    signIn("owner", supabase);
    expect(await createShift({ ...input, start: "12:07" })).toEqual({
      ok: false,
      error: "Choose a time on a quarter hour.",
    });
    expect(supabase.calls).toEqual([]);
  });

  test("a person who is not in the store is not found", async () => {
    signIn("owner", fakeSupabase());
    vi.mocked(loadCheckRows).mockResolvedValue({
      ...checkRows(),
      employees: [],
    });
    expect(await createShift({ ...input, employeeId: sam.id })).toEqual({
      ok: false,
      error: "That person isn't on your team.",
    });
  });

  test("the database's own overlap rule gives the same sentence", async () => {
    const message = 'violates exclusion constraint "shifts_no_overlap"';
    signIn("owner", fakeSupabase({ error: { code: "23P01", message } }));
    expect(await createShift({ ...input, employeeId: sam.id })).toEqual({
      ok: false,
      error: "Sam already has a shift then.",
    });
  });

  test("a shift that was saved the first time is not saved twice", async () => {
    const message = 'violates unique constraint "shifts_pkey"';
    signIn("owner", fakeSupabase({ error: { code: "23505", message } }));
    expect(await createShift(input)).toEqual({
      ok: false,
      error: "This shift is already on the schedule. Close this to see it.",
    });
    expect(refresh).toHaveBeenCalledTimes(1);
  });

  test("any other database error stays on the server", async () => {
    const message = 'violates check constraint "shifts_max_16_hours"';
    signIn("owner", fakeSupabase({ error: { code: "23514", message } }));
    expect(await createShift(input)).toEqual({
      ok: false,
      error: "Jambo couldn't save that change. Try again in a minute.",
    });
    expect(console.error).toHaveBeenCalled();
    expect(refresh).not.toHaveBeenCalled();
  });
});

describe("updateShift", () => {
  test("a posted shift becomes a draft, and published_at is not touched", async () => {
    const supabase = fakeSupabase({ data: postedRow }, { data: [{ id: ID }] });
    signIn("owner", supabase);
    expect(await updateShift({ ...input, end: "17:00" })).toEqual({
      ok: true,
      shiftId: ID,
    });
    expect(supabase.written("update")).toEqual({
      employee_id: null,
      starts_at: "2026-12-26T17:00:00.000Z",
      ends_at: "2026-12-26T22:00:00.000Z",
      break_minutes: 0,
      note: null,
      status: "draft",
    });
  });

  test("saving with nothing changed writes nothing", async () => {
    const supabase = fakeSupabase({ data: postedRow });
    signIn("owner", supabase);
    expect(await updateShift(input)).toEqual({ ok: true, shiftId: ID });
    expect(supabase.written("update")).toBeUndefined();
  });

  test("a shift cannot move to another week", async () => {
    const supabase = fakeSupabase({ data: postedRow });
    signIn("owner", supabase);
    expect(await updateShift({ ...input, day: "2026-12-28" })).toMatchObject({
      ok: false,
      error: expect.stringContaining("another week"),
    });
    expect(supabase.written("update")).toBeUndefined();
  });

  test("a shift that is gone, before or during the save", async () => {
    const gone = {
      ok: false,
      error: expect.stringContaining("no longer on the schedule"),
    };
    signIn("owner", fakeSupabase({ data: null }));
    expect(await updateShift(input)).toEqual(gone);
    signIn("owner", fakeSupabase({ data: postedRow }, { data: [] }));
    expect(await updateShift({ ...input, end: "17:00" })).toEqual(gone);
  });
});

describe("deleteShift", () => {
  test("says so when there was nothing to delete", async () => {
    signIn("owner", fakeSupabase({ data: [{ id: ID }] }));
    expect(await deleteShift({ shiftId: ID })).toEqual({
      ok: true,
      shiftId: ID,
    });
    signIn("owner", fakeSupabase({ data: [] }));
    expect(await deleteShift({ shiftId: ID })).toMatchObject({ ok: false });
  });
});
