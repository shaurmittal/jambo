import { EmptyState } from "@/components/ui/empty-state";
import { SignOutButton } from "./sign-out-button";

/** In place of every page, for someone who belongs to no store yet. */
export function NoStore({ email }: { email: string }) {
  return (
    <div className="mx-auto flex max-w-xl flex-col gap-6 md:py-16">
      <h1 className="text-center text-greeting text-balance text-ink">
        Your account isn&apos;t linked to a store yet
      </h1>
      <EmptyState
        className="rounded-card border bg-surface shadow-card"
        message={
          <>
            Jambo is invite-only for now. Ask the person who invited you to link
            your account to their store. You&apos;re signed in as{" "}
            <strong className="font-semibold wrap-anywhere text-ink">
              {email}
            </strong>
            .
          </>
        }
        action={<SignOutButton />}
      />
    </div>
  );
}
