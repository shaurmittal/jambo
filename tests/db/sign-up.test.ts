import { randomUUID } from "node:crypto";
import { expect, test } from "vitest";
import { visitor } from "./clients";

// Jambo is invite-only for now, so a stranger must not be able to make an
// account through the public API.

const newAddress = () => `stranger-${randomUUID()}@example.com`;

/** Asks for a sign-in link that only works if the account already exists. */
const askForLink = (email: string) =>
  visitor().auth.signInWithOtp({ email, options: { shouldCreateUser: false } });

test("a stranger cannot sign up with a password", async () => {
  const email = newAddress();
  const { data, error } = await visitor().auth.signUp({
    email,
    password: "a-long-enough-password",
  });
  expect(error?.code).toBe("signup_disabled");
  expect(data.user).toBeNull();
  expect(data.session).toBeNull();

  // "otp_disabled" is the answer for an address that has no account.
  expect((await askForLink(email)).error?.code).toBe("otp_disabled");
});

test("a sign-in link for an unknown address is refused and creates no account", async () => {
  const email = newAddress();
  expect((await askForLink(email)).error?.code).toBe("otp_disabled");
  // The same answer again means the first request did not create the account.
  expect((await askForLink(email)).error?.code).toBe("otp_disabled");
});

test("asking for a sign-in link cannot be used to create an account", async () => {
  const email = newAddress();
  const { error } = await visitor().auth.signInWithOtp({
    email,
    options: { shouldCreateUser: true },
  });
  expect(error?.code).toBe("signup_disabled");
  expect((await askForLink(email)).error?.code).toBe("otp_disabled");
});
