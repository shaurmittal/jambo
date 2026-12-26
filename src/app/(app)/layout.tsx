import type { ReactNode } from "react";
import { DrawerContent } from "@/features/shell/drawer-content";
import { MobileDrawer } from "@/features/shell/mobile-drawer";
import { Sidebar } from "@/features/shell/sidebar";
import { SkipLink } from "@/features/shell/skip-link";
import { StoreGate } from "@/features/shell/store-gate";
import { TopBar } from "@/features/shell/top-bar";

/**
 * The frame around every signed-in page. The frame itself is the same for
 * everyone, so it is built ahead of time and shows at once. The parts that
 * depend on who is asking read `getShellData` inside their own `<Suspense>`.
 * Never `await` anything here: that would hold back the whole page.
 */
export default function AppLayout({ children }: { children: ReactNode }) {
  return (
    <>
      <SkipLink />
      <TopBar
        menu={
          <MobileDrawer>
            <DrawerContent />
          </MobileDrawer>
        }
      />
      <div className="flex flex-1 print:block">
        <Sidebar />
        {/* tabIndex lets the skip link move the keyboard here. The outline is
            off because this is a region to read, not a control. */}
        <main
          id="main"
          tabIndex={-1}
          className="min-w-0 flex-1 scroll-mt-14 p-4 outline-none md:p-8 print:p-px"
        >
          <div className="mx-auto max-w-7xl">
            <StoreGate>{children}</StoreGate>
          </div>
        </main>
      </div>
    </>
  );
}
