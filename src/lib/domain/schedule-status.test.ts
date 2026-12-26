import { describe, expect, test } from "vitest";
import {
  unpostedChangeCount,
  weekStatus,
  weekStatusLabel,
} from "@/lib/domain/schedule-status";

const draft = { status: "draft" } as const;
const published = { status: "published" } as const;
const posted = (removedSincePublished = 0) => ({
  publishedAt: new Date("2026-12-18T22:00:00Z"),
  removedSincePublished,
});

describe("weekStatus", () => {
  test("a week that was never posted is a draft, with or without shifts", () => {
    expect(weekStatus([], null)).toEqual({ kind: "draft" });
    expect(weekStatus([draft, draft], null)).toEqual({ kind: "draft" });
  });

  test("a posted week with nothing changed since is posted", () => {
    expect(weekStatus([published, published], posted())).toEqual({
      kind: "posted",
    });
    expect(weekStatus([], posted())).toEqual({ kind: "posted" });
  });

  test("each draft shift in a posted week is an unposted change", () => {
    expect(weekStatus([published, draft, draft], posted())).toEqual({
      kind: "posted_with_changes",
      unpostedChanges: 2,
    });
  });

  test("a removed shift is a change even when no draft is left", () => {
    expect(weekStatus([published], posted(1))).toEqual({
      kind: "posted_with_changes",
      unpostedChanges: 1,
    });
    // Every shift of the week was deleted.
    expect(weekStatus([], posted(3))).toEqual({
      kind: "posted_with_changes",
      unpostedChanges: 3,
    });
  });
});

describe("unpostedChangeCount", () => {
  test("adds the drafts and the removed shifts", () => {
    expect(unpostedChangeCount([published, draft], posted(2))).toBe(3);
    expect(unpostedChangeCount([published], posted())).toBe(0);
  });

  test("without a posting, only the drafts count", () => {
    expect(unpostedChangeCount([draft, draft], null)).toBe(2);
  });
});

describe("weekStatusLabel", () => {
  test.each([
    [{ kind: "draft" }, "Draft"],
    [{ kind: "posted" }, "Posted"],
    [
      { kind: "posted_with_changes", unpostedChanges: 1 },
      "Posted · 1 unposted change",
    ],
    [
      { kind: "posted_with_changes", unpostedChanges: 2 },
      "Posted · 2 unposted changes",
    ],
  ] as const)("%o reads %s", (status, label) => {
    expect(weekStatusLabel(status)).toBe(label);
  });
});
