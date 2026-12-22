import { useId } from "react";
import { BearMark } from "@/components/bear-mark";
import { cn } from "@/lib/utils";
import { navSections, type NavItem, type NavSection } from "./nav-items";
import { NavLink } from "./nav-link";
import type { NavBadge, ShellData } from "./types";

type Badges = ShellData["badges"];

/** The main navigation. The sidebar and the mobile drawer both render it. */
export function ShellNav({ badges }: { badges: Badges }) {
  return (
    <nav aria-label="Main" className="flex flex-col gap-4">
      {navSections.map((section) => (
        <Section
          key={section.label ?? "top"}
          section={section}
          badges={badges}
        />
      ))}
    </nav>
  );
}

function Section({ section, badges }: { section: NavSection; badges: Badges }) {
  const labelId = useId();

  return (
    <div>
      {section.label && (
        <p id={labelId} className="px-3 pb-1 section-label">
          {section.label}
        </p>
      )}
      <ul
        aria-labelledby={section.label ? labelId : undefined}
        className="flex flex-col"
      >
        {section.items.map((item) => (
          <li key={item.href}>
            <NavLink href={item.href}>
              <ItemIcon icon={item.icon} />
              <span>{item.label}</span>
              {item.badge && (
                <CountBadge words={item.badge} badge={badges[item.badge.key]} />
              )}
            </NavLink>
          </li>
        ))}
      </ul>
    </div>
  );
}

function ItemIcon({ icon: Icon }: { icon: NavItem["icon"] }) {
  if (Icon === "bear") return <BearMark size={20} className="shrink-0" />;
  return <Icon aria-hidden size={20} strokeWidth={1.75} className="shrink-0" />;
}

function CountBadge({
  words,
  badge,
}: {
  words: { one: string; many: string };
  badge: NavBadge;
}) {
  if (badge.count === 0) return null;

  return (
    <span
      className={cn(
        "ml-auto flex h-6 min-w-6 items-center justify-center rounded-full px-1.5 text-chip tabular-nums",
        badge.needsAttention
          ? "bg-mustard-tint text-mustard-ink"
          : "border border-border bg-surface text-ink-muted",
      )}
    >
      {badge.count}
      <span className="sr-only">
        {" "}
        {badge.count === 1 ? words.one : words.many}
      </span>
    </span>
  );
}
