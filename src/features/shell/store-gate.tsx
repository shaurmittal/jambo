import { Suspense, type ReactNode } from "react";
import { NoStore } from "./no-store";
import { PlaceholderBar } from "./placeholder-bar";
import { PrintStoreLine } from "./print-store-line";
import { getShellData } from "./queries";

/**
 * Shows a page only to a signed-in person who belongs to a store. Everything
 * in the page area sits behind this, so a new page is covered from day one.
 *
 * It decides what people see. It does not protect data. Next.js prepares the
 * page separately and sends it even when this shows something else, and this
 * does not run again on every click in the sidebar. So a page that reads data
 * must do it through a query that checks the user, with Row Level Security
 * behind it.
 */
export function StoreGate({ children }: { children: ReactNode }) {
  return (
    <Suspense fallback={<PagePlaceholder />}>
      <Gate>{children}</Gate>
    </Suspense>
  );
}

async function Gate({ children }: { children: ReactNode }) {
  const { store, user } = await getShellData();
  if (!store) return <NoStore email={user.email} />;
  return (
    <>
      <PrintStoreLine store={store} />
      {children}
    </>
  );
}

/** Sits where every page has its heading and the line below it. */
function PagePlaceholder() {
  return (
    <div role="status" className="flex flex-col">
      <span className="sr-only">Loading…</span>
      <PlaceholderBar className="my-1 h-7.5 w-40" />
      <PlaceholderBar className="mt-2 mb-1 h-3.5 w-60" />
    </div>
  );
}
