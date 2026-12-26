"use client";

import { useActionState } from "react";
import { Button } from "@/components/ui/button";
import { FormError } from "@/components/ui/form-error";
import { signInAsDemoOwner } from "./actions";

/** The shortcut for development. The login page decides whether it exists. */
export function DemoSignInForm({ caption }: { caption: string }) {
  const [failure, formAction, isPending] = useActionState(
    signInAsDemoOwner,
    null,
  );

  return (
    <form
      action={formAction}
      className="flex flex-col items-center gap-2 rounded-card border border-dashed border-border-strong bg-surface p-5 text-center"
    >
      <Button
        type="submit"
        variant="secondary"
        disabled={isPending}
        focusableWhenDisabled
        aria-describedby="demo-sign-in-caption"
      >
        {isPending ? "Signing in…" : "Sign in as demo owner"}
      </Button>
      <p id="demo-sign-in-caption" className="text-caption text-ink-muted">
        {caption}
      </p>
      {failure && <FormError message={failure.error.message} />}
    </form>
  );
}
