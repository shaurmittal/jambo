import { beforeEach, describe, expect, test, vi } from "vitest";
import { fakeSupabase } from "@/features/schedule/test-support/fake-supabase";
import { getViewer } from "@/lib/auth/current-store";
import { logRequest } from "./actions";
import type { LogRequestInput } from "./schema";

vi.mock("@/lib/auth/current-store", () => ({ getViewer: vi.fn() }));
const refresh = vi.hoisted(() => vi.fn());
vi.mock("next/cache", () => ({ refresh }));

const ID = "33333333-3333-4333-8333-333333333333";
const STYLE = "11111111-1111-4111-8111-111111111111";
const maya = { data: { full_name: "Maya Okonkwo" } };
const samba = { data: { name: "Adidas Samba OG", price_cents: 100_00 } };

const typed: LogRequestInput = {
  requestId: ID,
  styleId: null,
  asked: "  Red boots ",
  size: "",
  outcome: "left",
  boughtInstead: "",
  amount: "",
};

function signIn(
  role: "owner" | "manager" | "staff",
  ...answers: Parameters<typeof fakeSupabase>
) {
  const supabase = fakeSupabase(...answers);
  vi.mocked(getViewer).mockResolvedValue({
    supabase: supabase.client,
    user: { id: "user-1", email: "maya@example.com" },
    membership: { role, store: { id: "store-1" } },
  } as never);
  return supabase;
}

beforeEach(() => {
  vi.clearAllMocks();
  vi.spyOn(console, "error").mockImplementation(() => {});
});

test("only an owner or a manager can log one", async () => {
  vi.mocked(getViewer).mockResolvedValue(null);
  expect(await logRequest(typed)).toMatchObject({ ok: false });

  const staff = signIn("staff");
  expect(await logRequest(typed)).toEqual({
    ok: false,
    error: "Only an owner or a manager can change what customers asked for.",
  });
  expect(staff.calls).toEqual([]);
});

test("free text without a price is saved as an unknown amount", async () => {
  const db = signIn("manager", maya, {});
  expect(await logRequest(typed)).toEqual({ ok: true, id: ID });
  expect(db.written("insert")).toEqual({
    id: ID,
    store_id: "store-1",
    requested_at: expect.any(String),
    style_id: null,
    style_name: "Red boots",
    size: null,
    outcome: "left",
    bought_instead: null,
    value_cents: null,
    logged_by_name: "Maya",
  });
  expect(refresh).toHaveBeenCalled();
});

test("a style's name and price come from the store, not from the browser", async () => {
  const db = signIn("owner", samba, maya, {});
  await logRequest({
    ...typed,
    styleId: STYLE,
    asked: "something else",
    amount: "1",
    size: " 9 ",
    outcome: "bought_other",
    boughtInstead: "Nike Pegasus 41",
  });
  expect(db.written("insert")).toMatchObject({
    style_id: STYLE,
    style_name: "Adidas Samba OG",
    value_cents: 100_00,
    size: "9",
    bought_instead: "Nike Pegasus 41",
  });
  // Another store's style is never looked up.
  expect(db.calls).toContainEqual({
    method: "eq",
    args: ["store_id", "store-1"],
  });
});

test("a typed price is saved to the cent", async () => {
  const db = signIn("owner", maya, {});
  await logRequest({ ...typed, amount: "$89.50" });
  expect(db.written("insert")).toMatchObject({ value_cents: 89_50 });
});

test("what they took counts only when they bought something", async () => {
  const db = signIn("owner", maya, {});
  await logRequest({ ...typed, outcome: "left", boughtInstead: "Samba" });
  expect(db.written("insert")).toMatchObject({ bought_instead: null });
});

test("somebody without a name is known by their email address", async () => {
  const db = signIn("owner", { data: { full_name: null } }, {});
  await logRequest(typed);
  expect(db.written("insert")).toMatchObject({
    logged_by_name: "maya@example.com",
  });
});

describe("refusals", () => {
  test("a style that is gone", async () => {
    const db = signIn("owner", { data: null }, maya);
    expect(await logRequest({ ...typed, styleId: STYLE })).toMatchObject({
      ok: false,
      error: expect.stringContaining("isn't in your stock list"),
    });
    expect(db.written("insert")).toBeUndefined();
  });

  test("the same request twice is not an error of ours", async () => {
    signIn("owner", maya, { error: { code: "23505", message: "taken" } });
    expect(await logRequest(typed)).toEqual({
      ok: false,
      error: "This request is already in the list. Close this to see it.",
    });
    expect(refresh).toHaveBeenCalled();
  });

  test("anything else is a plain apology", async () => {
    signIn("owner", maya, { error: { code: "XX000", message: "secret" } });
    expect(await logRequest(typed)).toEqual({
      ok: false,
      error: "Jambo couldn't save that change. Try again in a minute.",
    });
  });

  test.each([
    [{ asked: "  " }, "Write what they asked for."],
    [{ asked: "x".repeat(121) }, "Keep it under 120 letters."],
    [{ size: "x".repeat(21) }, "Keep the size under 20 letters."],
    [{ outcome: null }, "Choose what happened."],
    [{ amount: "a lot" }, "Type the price as an amount, such as 120 or 89.50."],
    [{ amount: "0" }, "Leave the price empty if you don't know it."],
    [{ amount: "-5" }, "A price can't be below zero."],
    [{ amount: "9999" }, "Type a price of 5000 or less."],
    [{ requestId: "1" }, "Jambo can't tell which request this is."],
  ])("%j is refused with a sentence", async (wrong, error) => {
    const db = signIn("owner", maya, {});
    expect(await logRequest({ ...typed, ...wrong })).toEqual({
      ok: false,
      error,
    });
    expect(db.written("insert")).toBeUndefined();
  });
});
