"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import type { ReactNode } from "react";
import { cn } from "@/lib/utils";

type NavLinkProps = {
  href: string;
  children: ReactNode;
};

/** One sidebar link. It runs in the browser to know which page is open. */
export function NavLink({ href, children }: NavLinkProps) {
  const isCurrent = usePathname() === href;

  return (
    <Link
      href={href}
      aria-current={isCurrent ? "page" : undefined}
      className={cn(
        "flex h-10 items-center gap-3 rounded-control border border-transparent px-3 text-body text-ink transition-colors duration-150 ease-out hover:bg-surface",
        isCurrent && "border-border bg-surface font-medium shadow-card",
      )}
    >
      {children}
    </Link>
  );
}
