"use client";

import { LogOutIcon } from "lucide-react";
import { useLayoutEffect, useState } from "react";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuGroup,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { FormError } from "@/components/ui/form-error";
import type { ShellUser } from "./types";
import { SIGN_OUT_FAILED, useSignOut } from "./use-sign-out";

/** The user's name and initials in the top bar, and the menu they open. */
export function UserMenu({ user }: { user: ShellUser }) {
  const [isOpen, setIsOpen] = useState(false);
  const { signOut, isPending, hasFailed } = useSignOut();

  // Next.js keeps a page you leave in memory, exactly as it was. Closing the
  // menu on the way out means it is not still open if you come back.
  useLayoutEffect(() => () => setIsOpen(false), []);

  return (
    <DropdownMenu open={isOpen} onOpenChange={setIsOpen}>
      {/* The button is named by its own text and not by an aria-label, so what a
          screen reader says always holds what is on the screen. On a phone only
          the initials fit, and the name is there to be heard. */}
      <DropdownMenuTrigger className="flex h-10 items-center gap-3 rounded-full p-1 text-body text-ink transition-colors duration-150 ease-out hover:bg-surface-inset aria-expanded:bg-surface-inset md:pl-3">
        <span className="sr-only">Account menu, </span>
        <span className="sr-only md:hidden">{user.name}</span>
        <span className="hidden max-w-60 truncate md:inline">{user.name}</span>
        <span
          aria-hidden
          className="flex size-8 shrink-0 items-center justify-center rounded-full border border-border bg-bg text-chip font-normal"
        >
          {user.initials}
        </span>
      </DropdownMenuTrigger>

      <DropdownMenuContent align="end" sideOffset={12} className="w-64">
        {/* The name and email label the group, so a screen reader says them on
            the way to "Sign out". They are not something to press. */}
        <DropdownMenuGroup>
          <DropdownMenuLabel>
            <span className="block text-body font-semibold wrap-anywhere text-ink">
              {user.name}
            </span>
            {user.email !== user.name && (
              <span className="block wrap-anywhere">{user.email}</span>
            )}
          </DropdownMenuLabel>
          <DropdownMenuSeparator />
          {/* It stays open while busy, to show that something is happening. */}
          <DropdownMenuItem
            onClick={signOut}
            disabled={isPending}
            closeOnClick={false}
          >
            <LogOutIcon aria-hidden />
            {isPending ? "Signing out…" : "Sign out"}
          </DropdownMenuItem>
        </DropdownMenuGroup>
        {hasFailed && (
          <div className="px-3 py-2">
            <FormError message={SIGN_OUT_FAILED} />
          </div>
        )}
      </DropdownMenuContent>
    </DropdownMenu>
  );
}
