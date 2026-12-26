"use client";

import { useActionState, useEffect, useRef, useState } from "react";
import type { ReactNode } from "react";
import { Button } from "@/components/ui/button";
import { FormError } from "@/components/ui/form-error";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { requestSignInLink } from "./actions";
import { LinkSentMessage } from "./link-sent-message";
import type { SignInLinkResult } from "./types";

type FormState = { typed: string; result: SignInLinkResult } | null;

async function submit(_: FormState, formData: FormData): Promise<FormState> {
  // React empties the form after every submit, so keep what was typed.
  const typed = String(formData.get("email") ?? "");
  try {
    return { typed, result: await requestSignInLink(formData) };
  } catch {
    // The request never reached Jambo, for example because the wifi dropped.
    return {
      typed,
      result: {
        ok: false,
        error: {
          code: "send_failed",
          message: "We couldn't send the link just now. Try again in a minute.",
        },
      },
    };
  }
}

/**
 * The email form, and the message that replaces it once it is sent.
 * `notice` shows above the form until the first submit.
 */
export function SignInForm({ notice }: { notice: ReactNode }) {
  const [attempt, setAttempt] = useState(0);
  // A new `key` makes React start over with a fresh, empty form.
  return (
    <SignInAttempt
      key={attempt}
      isFirst={attempt === 0}
      notice={notice}
      onStartOver={() => setAttempt(attempt + 1)}
    />
  );
}

function SignInAttempt({
  isFirst,
  notice,
  onStartOver,
}: {
  isFirst: boolean;
  notice: ReactNode;
  onStartOver: () => void;
}) {
  const [state, formAction, isPending] = useActionState(submit, null);
  const emailRef = useRef<HTMLInputElement>(null);
  const error = state && !state.result.ok ? state.result.error : null;

  // Put people back in the field: to fix it after an error, or to type a new
  // address after "Use a different email" removed the button they pressed.
  useEffect(() => {
    if (error || !isFirst) emailRef.current?.focus();
  }, [error, isFirst]);

  if (state?.result.ok) {
    return (
      <LinkSentMessage
        email={state.result.data.email}
        onStartOver={onStartOver}
      />
    );
  }

  return (
    <div className="flex flex-col gap-5">
      {isFirst && !state && notice}
      <p className="text-body text-ink-muted">
        We&apos;ll email you a link that signs you in, no password needed. Jambo
        is invite-only for now.
      </p>
      {/* noValidate: the browser's own pop-up would hide our message. */}
      <form action={formAction} noValidate className="flex flex-col gap-4">
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="email">Email</Label>
          <Input
            ref={emailRef}
            id="email"
            name="email"
            type="email"
            autoComplete="email"
            autoCapitalize="none"
            spellCheck={false}
            required
            defaultValue={state?.typed}
            aria-invalid={error ? true : undefined}
            aria-describedby={error ? "email-error" : undefined}
          />
          {error && <FormError id="email-error" message={error.message} />}
        </div>
        {/* focusableWhenDisabled keeps the keyboard's place while sending. */}
        <Button type="submit" disabled={isPending} focusableWhenDisabled>
          {isPending ? "Sending…" : "Email me a sign-in link"}
        </Button>
      </form>
    </div>
  );
}
