import { expect, test } from "vitest";
import { cn } from "@/lib/utils";

test("cn joins classes and lets the last conflicting Tailwind class win", () => {
  expect(cn("px-2", false, { "font-bold": true }, "px-4")).toBe(
    "font-bold px-4",
  );
});

test("cn keeps a Jambo text size next to a text color", () => {
  expect(cn("text-body", "text-ink")).toBe("text-body text-ink");
  expect(cn("text-small text-ink-muted")).toBe("text-small text-ink-muted");
  expect(cn("text-chip", "text-brand-ink")).toBe("text-chip text-brand-ink");
});

test("cn lets a Jambo size, radius or shadow replace a stock one", () => {
  expect(cn("text-sm", "text-body")).toBe("text-body");
  expect(cn("text-body", "text-small")).toBe("text-small");
  expect(cn("rounded-xl", "rounded-card")).toBe("rounded-card");
  expect(cn("shadow-md", "shadow-popover")).toBe("shadow-popover");
});

test("cn still lets a later Jambo color replace an earlier one", () => {
  expect(cn("text-ink", "text-brand")).toBe("text-brand");
  expect(cn("bg-surface", "bg-bg")).toBe("bg-bg");
});
