import { describe, expect, test } from "vitest";
import { CURRENT_STORE_COOKIE, currentMembership } from "./current-store";

const older = { storeId: "store-a", createdAt: "2026-03-01T09:00:00+00:00" };
const newer = { storeId: "store-b", createdAt: "2026-06-01T09:00:00+00:00" };

test("the cookie is called jambo_store", () => {
  expect(CURRENT_STORE_COOKIE).toBe("jambo_store");
});

describe("currentMembership", () => {
  test("uses the store in the cookie when the user belongs to it", () => {
    expect(currentMembership("store-a", [older, newer])).toBe(older);
    expect(currentMembership("store-b", [older, newer])).toBe(newer);
  });

  test.each([
    { name: "is missing", cookie: undefined },
    { name: "is empty", cookie: "" },
    { name: "is garbage", cookie: "'; drop table stores; --" },
    { name: "names a store of someone else", cookie: "store-z" },
  ])("uses the oldest membership when the cookie $name", ({ cookie }) => {
    expect(currentMembership(cookie, [newer, older])).toBe(older);
    expect(currentMembership(cookie, [older, newer])).toBe(older);
  });

  test("compares moments, not text, so another UTC offset is no problem", () => {
    // 13:30 at +05:00 is 08:30 in UTC, half an hour before the other one.
    const earlierMoment = {
      storeId: "store-c",
      createdAt: "2026-03-01T13:30:00+05:00",
    };
    expect(currentMembership(undefined, [older, earlierMoment])).toBe(
      earlierMoment,
    );
  });

  test("gives the same answer every time when two are equally old", () => {
    const twin = { ...older, storeId: "store-0" };
    expect(currentMembership(undefined, [older, twin])).toBe(twin);
    expect(currentMembership(undefined, [twin, older])).toBe(twin);
  });

  test("is null for someone without a store, whatever the cookie says", () => {
    expect(currentMembership(undefined, [])).toBeNull();
    expect(currentMembership("store-a", [])).toBeNull();
  });

  test("leaves the list it was given alone", () => {
    const memberships = [newer, older];
    currentMembership(undefined, memberships);
    expect(memberships).toEqual([newer, older]);
  });
});
