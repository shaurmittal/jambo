import { describe, expect, test } from "vitest";
import { redirectFor } from "./route-guard";

const signedOut = (pathname: string, method = "GET") =>
  redirectFor({ pathname, method, isSignedIn: false });
const signedIn = (pathname: string, method = "GET") =>
  redirectFor({ pathname, method, isSignedIn: true });

describe("signed out", () => {
  test.each(["/", "/today", "/schedule", "/ask", "/a-page-nobody-listed"])(
    "%s goes to the login page",
    (path) => {
      expect(signedOut(path)).toBe("/login");
    },
  );

  test("sending a form to a private page also goes to the login page", () => {
    expect(signedOut("/today", "POST")).toBe("/login");
  });

  test.each(["/login", "/auth/confirm", "/dev/components"])(
    "%s is open to everyone",
    (path) => {
      expect(signedOut(path)).toBeNull();
    },
  );

  test.each([
    "/login-help",
    "/login/admin",
    "/auth",
    "/auth/confirm/x",
    "/dev",
  ])("%s only looks like a public page, so it stays private", (path) => {
    expect(signedOut(path)).toBe("/login");
  });
});

describe("signed in", () => {
  test("the login page goes to Today", () => {
    expect(signedIn("/login")).toBe("/today");
  });

  test("a form sent from a login page left open still gets its answer", () => {
    expect(signedIn("/login", "POST")).toBeNull();
  });

  test.each(["/today", "/schedule", "/auth/confirm", "/dev/components"])(
    "%s opens",
    (path) => {
      expect(signedIn(path)).toBeNull();
    },
  );
});
