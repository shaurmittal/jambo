"use client";

import { Button } from "@/components/ui/button";
import { FormError } from "@/features/auth/form-error";
import { SIGN_OUT_FAILED, useSignOut } from "./use-sign-out";

export function SignOutButton() {
  const { signOut, isPending, hasFailed } = useSignOut();

  return (
    <div className="flex flex-col items-center gap-3">
      {/* focusableWhenDisabled keeps the keyboard's place while it is busy. */}
      <Button
        variant="secondary"
        onClick={signOut}
        disabled={isPending}
        focusableWhenDisabled
      >
        {isPending ? "Signing out…" : "Sign out"}
      </Button>
      {hasFailed && <FormError message={SIGN_OUT_FAILED} />}
    </div>
  );
}
