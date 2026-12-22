import Link from "next/link";
import type { ReactNode } from "react";
import { BearMark } from "@/components/bear-mark";
import { Chip } from "@/components/ui/chip";
import type { ShellData } from "./types";

type TopBarProps = Pick<ShellData, "store" | "user"> & {
  /** The button that opens the drawer. It hides itself on wide screens. */
  menu: ReactNode;
};

export function TopBar({ store, user, menu }: TopBarProps) {
  return (
    <header className="sticky top-0 z-40 flex h-14 shrink-0 items-center gap-2 border-b border-border bg-surface px-4 md:gap-4 md:pl-6">
      {menu}
      <Link
        href="/today"
        className="flex shrink-0 items-center gap-2.5 rounded-control"
      >
        <BearMark size={24} />
        <span className="text-title font-bold text-ink">jambo</span>
      </Link>

      <div className="hidden min-w-0 items-center gap-4 text-body text-ink-muted md:flex">
        <span aria-hidden className="h-6 w-px shrink-0 bg-border" />
        <span className="truncate">{store.name}</span>
        <span className="shrink-0">{store.label}</span>
      </div>

      {/* Not a button yet: signing out arrives in M2. */}
      <div className="ml-auto flex shrink-0 items-center gap-3">
        {store.isDemo && <Chip variant="warning">Demo data</Chip>}
        {/* On a phone only screen readers get the name. The initials stay. */}
        <span className="sr-only text-body text-ink md:not-sr-only">
          {user.name}
        </span>
        <span
          aria-hidden
          className="flex size-8 items-center justify-center rounded-full border border-border bg-bg text-chip font-normal text-ink"
        >
          {user.initials}
        </span>
      </div>
    </header>
  );
}
