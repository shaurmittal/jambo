import Link from "next/link";
import { Suspense, type ReactNode } from "react";
import { BearMark } from "@/components/bear-mark";
import { Chip } from "@/components/ui/chip";
import { PlaceholderBar } from "./placeholder-bar";
import { getShellData } from "./queries";
import { UserMenu } from "./user-menu";

type TopBarProps = {
  /** The button that opens the drawer. It hides itself on wide screens. */
  menu: ReactNode;
};

/**
 * The bar and the wordmark are built ahead of time and show straight away. The
 * store on the left and the account on the right arrive with the request. Each
 * grows into empty space, so nothing else in the bar moves when they do.
 */
export function TopBar({ menu }: TopBarProps) {
  return (
    <header className="sticky top-0 z-40 flex h-14 shrink-0 items-center gap-2 border-b border-border bg-surface px-4 md:gap-4 md:pl-6 print:hidden">
      {menu}
      <Link
        href="/today"
        className="flex shrink-0 items-center gap-2.5 rounded-control"
      >
        <BearMark size={24} />
        <span className="text-title font-bold text-ink">jambo</span>
      </Link>

      <Suspense
        fallback={
          <StoreSlot>
            <PlaceholderBar className="h-3.5 w-28" />
            <PlaceholderBar className="h-3.5 w-12" />
          </StoreSlot>
        }
      >
        <CurrentStore />
      </Suspense>

      <div className="-mr-1 ml-auto flex shrink-0 items-center gap-2">
        <Suspense
          fallback={
            <div className="flex h-10 items-center gap-3 p-1">
              <PlaceholderBar className="hidden h-3.5 w-28 md:block" />
              <PlaceholderBar className="size-8" />
            </div>
          }
        >
          <Account />
        </Suspense>
      </div>
    </header>
  );
}

async function CurrentStore() {
  const { store } = await getShellData();
  if (!store) return null;

  return (
    <StoreSlot>
      <span className="truncate">{store.name}</span>
      <span className="shrink-0">{store.label}</span>
    </StoreSlot>
  );
}

function StoreSlot({ children }: { children: ReactNode }) {
  return (
    <div className="hidden min-w-0 items-center gap-4 text-body text-ink-muted md:flex">
      <span aria-hidden className="h-6 w-px shrink-0 bg-border" />
      {children}
    </div>
  );
}

async function Account() {
  const { store, user } = await getShellData();

  return (
    <>
      {store?.isDemo && <Chip variant="warning">Demo data</Chip>}
      <UserMenu user={user} />
    </>
  );
}
