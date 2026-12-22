import { expect, test } from "vitest";
import { mustLookLikeSuccess } from "./sign-in-link-error";

test.each([
  {
    name: "an address without an account",
    code: "otp_disabled",
    message: "Signups not allowed for otp",
  },
  {
    name: "a second request moments after the first",
    code: "over_email_send_rate_limit",
    message:
      "For security purposes, you can only request this after 42 seconds.",
  },
])("$name looks like success", ({ code, message }) => {
  expect(mustLookLikeSuccess({ code, message })).toBe(true);
});

test.each([
  {
    name: "the hourly email limit",
    code: "over_email_send_rate_limit",
    message: "email rate limit exceeded",
  },
  {
    name: "too many requests",
    code: "over_request_rate_limit",
    message: "Request rate limit reached",
  },
  { name: "no connection", code: undefined, message: "fetch failed" },
])("$name is an honest error", ({ code, message }) => {
  expect(mustLookLikeSuccess({ code, message })).toBe(false);
});
