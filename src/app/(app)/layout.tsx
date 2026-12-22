import type { ReactNode } from "react";
import { DrawerContent } from "@/features/shell/drawer-content";
import { MobileDrawer } from "@/features/shell/mobile-drawer";
import { placeholderShellData as shell } from "@/features/shell/placeholder-data";
import { Sidebar } from "@/features/shell/sidebar";
import { SkipLink } from "@/features/shell/skip-link";
import { TopBar } from "@/features/shell/top-bar";

export default function AppLayout({ children }: { children: ReactNode }) {
  return (
    <>
      <SkipLink />
      <TopBar
        store={shell.store}
        user={shell.user}
        menu={
          <MobileDrawer>
            <DrawerContent {...shell} />
          </MobileDrawer>
        }
      />
      <div className="flex flex-1">
        <Sidebar badges={shell.badges} calibration={shell.calibration} />
        {/* tabIndex lets the skip link move the keyboard here. The outline is
            off because this is a region to read, not a control. */}
        <main
          id="main"
          tabIndex={-1}
          className="min-w-0 flex-1 scroll-mt-14 p-4 outline-none md:p-8"
        >
          <div className="mx-auto max-w-7xl">{children}</div>
        </main>
      </div>
    </>
  );
}
