"use client";

import { Menu } from "lucide-react";
import { usePathname } from "next/navigation";
import { useEffect, useState, type MouseEvent, type ReactNode } from "react";
import { Button } from "@/components/ui/button";
import {
  Sheet,
  SheetContent,
  SheetTitle,
  SheetTrigger,
} from "@/components/ui/sheet";

/** Where the sidebar appears and the drawer is no longer needed (768px). */
const WIDE_SCREEN = "(min-width: 48rem)";

/** The menu button on small screens, and the drawer it opens. */
export function MobileDrawer({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  // Remembering the page it was opened on means any move to another page,
  // the browser's Back button included, closes the drawer.
  const [openedOn, setOpenedOn] = useState<string | null>(null);

  useEffect(() => {
    const wideScreen = window.matchMedia(WIDE_SCREEN);
    const close = () => setOpenedOn(null);
    wideScreen.addEventListener("change", close);
    return () => wideScreen.removeEventListener("change", close);
  }, []);

  // Covers the link to the page that is already open, which moves nowhere.
  function closeOnLinkClick(event: MouseEvent) {
    if (event.target instanceof Element && event.target.closest("a")) {
      setOpenedOn(null);
    }
  }

  return (
    <Sheet
      open={openedOn === pathname}
      onOpenChange={(open) => setOpenedOn(open ? pathname : null)}
    >
      <SheetTrigger
        render={
          <Button
            variant="ghost"
            size="icon"
            aria-label="Open menu"
            className="-ml-2 md:hidden"
          />
        }
      >
        <Menu aria-hidden className="size-5" />
      </SheetTrigger>
      <SheetContent side="left" className="bg-bg">
        <SheetTitle className="sr-only">Menu</SheetTitle>
        <div
          onClick={closeOnLinkClick}
          className="flex min-h-0 flex-1 flex-col gap-6 overflow-y-auto px-3 py-4"
        >
          {children}
        </div>
      </SheetContent>
    </Sheet>
  );
}
