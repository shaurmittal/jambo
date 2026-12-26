import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";
import { getViewer } from "@/lib/auth/current-store";
import { openAvailability } from "@/lib/domain/availability-form";
import type { SaveEmployeeInput } from "../team-schema";
import { fakeSupabase } from "../test-support/fake-supabase";
import {
  addTimeOff,
  removeTimeOff,
  saveEmployee,
  setEmployeeActive,
} from "./team";

// The order of the steps and what is sent. Row Level Security and
// `save_employee` are tested against the real database in tests/db/.
vi.mock("@/lib/auth/current-store", () => ({ getViewer: vi.fn() }));
const refresh = vi.hoisted(() => vi.fn());
vi.mock("next/cache", () => ({ refresh }));

const PERSON = "11111111-1111-4111-8111-1111111111e4";
const TIME_OFF = "44444444-4444-4444-8444-444444444444";
const store = { id: "store-1", timeZone: "America/New_York" };

const rowan: SaveEmployeeInput = {
  employeeId: null,
  fullName: " Rowan Ellis ",
  roleTitle: "Sales associate",
  hourlyRate: "$17.50",
  maxWeeklyHours: "37.5",
  color: "mustard",
  availability: openAvailability([]).map((day, weekday) =>
    weekday === 1
      ? {
          kind: "hours",
          windows: [
            { from: "10:00", to: "14:00" },
            { from: "18:00", to: "24:00" },
          ],
        }
      : weekday === 6
        ? day
        : { ...day, kind: "off" },
  ),
};

const newYear = {
  timeOffId: TIME_OFF,
  employeeId: PERSON,
  startsOn: "2026-12-31",
  endsOn: "2027-01-01",
  reason: "",
};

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

/** The names of the calls, in order: one chain is one request. */
const methods = (supabase: ReturnType<typeof fakeSupabase>) =>
  supabase.calls.map(({ method }) => method);

const TRY_AGAIN = {
  ok: false,
  error: "Jambo couldn't save that change. Try again in a minute.",
};
const NOT_ON_TEAM = { ok: false, error: "That person isn't on your team." };

beforeEach(() => {
  vi.clearAllMocks();
  vi.spyOn(console, "error").mockImplementation(() => {});
  vi.useFakeTimers({ now: new Date("2026-12-26T17:00:00Z") });
});
afterEach(() => {
  vi.useRealTimers();
});

const everyAction = [
  ["saveEmployee", () => saveEmployee(rowan)],
  [
    "setEmployeeActive",
    () => setEmployeeActive({ employeeId: PERSON, isActive: false }),
  ],
  ["addTimeOff", () => addTimeOff(newYear)],
  ["removeTimeOff", () => removeTimeOff({ timeOffId: TIME_OFF })],
] as const;

describe.each(everyAction)("%s", (_name, act) => {
  test("refuses somebody who is signed out, in no store, or staff", async () => {
    vi.mocked(getViewer).mockResolvedValue(null);
    expect(await act()).toMatchObject({
      ok: false,
      error: expect.stringContaining("signed out"),
    });

    const refused = {
      ok: false,
      error: "Only an owner or a manager can change the team.",
    };
    const supabase = fakeSupabase();
    vi.mocked(getViewer).mockResolvedValue({
      supabase: supabase.client,
      membership: null,
    } as never);
    expect(await act()).toEqual(refused);
    signIn("staff", supabase);
    expect(await act()).toEqual(refused);
    expect(supabase.calls).toEqual([]);
    expect(refresh).not.toHaveBeenCalled();
  });

  test("a database error it does not know stays on the server", async () => {
    const message = 'violates check constraint "secret_name"';
    const error = { code: "23514", message, details: "Failing row: 1750" };
    signIn("owner", fakeSupabase({ error }));
    expect(await act()).toEqual(TRY_AGAIN);
    // The details can quote the row, and with it the pay.
    expect(console.error).toHaveBeenCalledExactlyOnceWith(
      expect.any(String),
      "23514",
      message,
    );
    expect(refresh).not.toHaveBeenCalled();
  });
});

describe("saveEmployee", () => {
  test("adds a person with one call, in the viewer's own store", async () => {
    const supabase = fakeSupabase({ data: PERSON });
    signIn("manager", supabase);
    const sneaky = { ...rowan, target_store: "store-2", storeId: "store-2" };
    const result = await saveEmployee(sneaky);
    expect(supabase.calls).toEqual([
      {
        method: "rpc",
        args: [
          "save_employee",
          {
            target_store: "store-1",
            new_full_name: "Rowan Ellis",
            new_role_title: "Sales associate",
            new_max_weekly_hours: 37.5,
            new_color: "mustard",
            new_hourly_rate_cents: 1750,
            new_availability: [
              { weekday: 1, from: "10:00", to: "14:00" },
              { weekday: 1, from: "18:00", to: "24:00" },
              { weekday: 6, from: "00:00", to: "24:00" },
            ],
          },
        ],
      },
    ]);
    // Only the id. Pay never comes back.
    expect(result).toEqual({ ok: true, id: PERSON });
    expect(refresh).toHaveBeenCalledTimes(1);
  });

  test("an edit names the person, and never says if they are active", async () => {
    const supabase = fakeSupabase({ data: PERSON });
    signIn("owner", supabase);
    await saveEmployee({ ...rowan, employeeId: PERSON });
    expect(supabase.calls).toHaveLength(1);
    const sent = supabase.calls[0].args[1];
    expect(sent).toMatchObject({ target_employee: PERSON });
    // Deactivating is `setEmployeeActive`. A save that also wrote it could
    // switch somebody back on from an edit form that was left open.
    expect(sent).not.toHaveProperty("new_is_active");
  });

  test("bad input never reaches the database", async () => {
    const supabase = fakeSupabase();
    signIn("owner", supabase);
    expect(await saveEmployee({ ...rowan, hourlyRate: "-5" })).toEqual({
      ok: false,
      error: "An hourly rate can't be below zero.",
    });
    expect(supabase.calls).toEqual([]);
  });

  test("a person who is not in this store", async () => {
    const message = "This employee does not exist or is not yours to change";
    signIn("owner", fakeSupabase({ error: { code: "42501", message } }));
    expect(await saveEmployee({ ...rowan, employeeId: PERSON })).toEqual(
      NOT_ON_TEAM,
    );
  });
});

describe("setEmployeeActive", () => {
  test("is one update of one column", async () => {
    const supabase = fakeSupabase({ data: [{ id: PERSON }] });
    signIn("owner", supabase);
    expect(
      await setEmployeeActive({ employeeId: PERSON, isActive: false }),
    ).toEqual({ ok: true, id: PERSON });
    expect(supabase.written("update")).toEqual({ is_active: false });
    expect(supabase.calls).toContainEqual({
      method: "eq",
      args: ["store_id", "store-1"],
    });
    expect(methods(supabase).filter((name) => name === "from")).toHaveLength(1);
    expect(refresh).toHaveBeenCalledTimes(1);
  });

  test("says so when nobody was changed", async () => {
    signIn("owner", fakeSupabase({ data: [] }));
    expect(
      await setEmployeeActive({ employeeId: PERSON, isActive: true }),
    ).toEqual(NOT_ON_TEAM);
  });

  test("refuses anything but yes or no", async () => {
    const supabase = fakeSupabase();
    signIn("owner", supabase);
    const input = { employeeId: PERSON, isActive: "no" as unknown as boolean };
    expect(await setEmployeeActive(input)).toMatchObject({ ok: false });
    expect(supabase.calls).toEqual([]);
  });
});

describe("addTimeOff", () => {
  test("is one insert, and no reason is null", async () => {
    const supabase = fakeSupabase({});
    signIn("owner", supabase);
    expect(await addTimeOff(newYear)).toEqual({ ok: true, id: TIME_OFF });
    expect(methods(supabase)).toEqual(["from", "insert"]);
    expect(supabase.written("insert")).toEqual({
      id: TIME_OFF,
      store_id: "store-1",
      employee_id: PERSON,
      starts_on: "2026-12-31",
      ends_on: "2027-01-01",
      reason: null,
    });
  });

  test("today is the store's day, not the server's", async () => {
    // Already December 27 in London, still December 26 in New York.
    vi.setSystemTime(new Date("2026-12-27T03:00:00Z"));
    const days = { startsOn: "2026-12-26", endsOn: "2026-12-26" };
    signIn("owner", fakeSupabase({}));
    expect(await addTimeOff({ ...newYear, ...days })).toMatchObject({
      ok: true,
    });
    vi.setSystemTime(new Date("2026-12-27T06:00:00Z"));
    expect(await addTimeOff({ ...newYear, ...days })).toEqual({
      ok: false,
      error: "These days are already over. Choose a last day from today on.",
    });
  });

  test("a person of another store is refused by the database's link", async () => {
    const message = "violates foreign key constraint";
    signIn("owner", fakeSupabase({ error: { code: "23503", message } }));
    expect(await addTimeOff(newYear)).toEqual(NOT_ON_TEAM);
  });

  test("days that were saved the first time are not saved twice", async () => {
    const message = "violates unique constraint";
    signIn("owner", fakeSupabase({ error: { code: "23505", message } }));
    expect(await addTimeOff(newYear)).toEqual({
      ok: false,
      error: "These days off are already saved. Look in the list.",
    });
    expect(refresh).toHaveBeenCalledTimes(1);
  });
});

describe("removeTimeOff", () => {
  test("is one delete, and says so when there was nothing to delete", async () => {
    const supabase = fakeSupabase({ data: [{ id: TIME_OFF }] }, { data: [] });
    signIn("owner", supabase);
    const input = { timeOffId: TIME_OFF };
    expect(await removeTimeOff(input)).toEqual({ ok: true, id: TIME_OFF });
    expect(methods(supabase)).toEqual([
      "from",
      "delete",
      "eq",
      "eq",
      "select",
      "throwOnError",
    ]);
    expect(await removeTimeOff(input)).toEqual({
      ok: false,
      error: "That time off was already removed.",
    });
  });
});
