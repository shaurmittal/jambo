import { describe, expect, test } from "vitest";
import { signInLinkSchema } from "./schema";

describe("signInLinkSchema", () => {
  test("trims the address and makes it lower case", () => {
    expect(signInLinkSchema.parse({ email: "  Maya@Example.COM " })).toEqual({
      email: "maya@example.com",
    });
  });

  test.each(["", "   ", "maya", "maya@", "@example.com", null, undefined])(
    "refuses %j",
    (email) => {
      expect(signInLinkSchema.safeParse({ email }).success).toBe(false);
    },
  );
});
