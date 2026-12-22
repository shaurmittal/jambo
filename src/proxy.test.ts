import { unstable_doesMiddlewareMatch } from "next/experimental/testing/server";
import { describe, expect, test } from "vitest";
import { config } from "./proxy";

const runsOn = (url: string) =>
  unstable_doesMiddlewareMatch({ config, nextConfig: {}, url });

describe("the proxy", () => {
  test.each(["/", "/today", "/login", "/auth/confirm", "/brandnew", "/a/b"])(
    "checks %s",
    (path) => {
      expect(runsOn(path)).toBe(true);
    },
  );

  test.each([
    "/_next/static/chunks/app.js",
    "/_next/image?url=x",
    "/brand/jambo-bear.svg",
    "/photo.png",
    "/fonts/inter.woff2",
  ])("leaves %s alone", (path) => {
    expect(runsOn(path)).toBe(false);
  });
});
