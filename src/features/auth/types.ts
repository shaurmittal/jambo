type Failure<Code extends string> = {
  ok: false;
  error: { code: Code; message: string };
};

/** What `requestSignInLink` answers. `email` is the address as it was used. */
export type SignInLinkResult =
  | { ok: true; data: { email: string } }
  | Failure<"invalid_email" | "send_failed">;

/** `signInAsDemoOwner` only answers when it fails. Success opens Today. */
export type DemoSignInFailure = Failure<
  "not_available" | "demo_owner_missing" | "sign_in_failed"
>;
