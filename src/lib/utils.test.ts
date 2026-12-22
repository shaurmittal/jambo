import { expect, test } from "vitest";
import { cn } from "@/lib/utils";

test("cn joins classes and lets the last conflicting Tailwind class win", () => {
  expect(cn("px-2", false, { "font-bold": true }, "px-4")).toBe(
    "font-bold px-4",
  );
});
