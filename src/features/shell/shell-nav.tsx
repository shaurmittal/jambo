import { useId } from "react";
import { BearMark } from "@/components/bear-mark";
import { navSections, type NavItem, type NavSection } from "./nav-items";
import { NavLink } from "./nav-link";

/** The main navigation. The sidebar and the mobile drawer both render it. */
export function ShellNav() {
  return (
    <nav aria-label="Main" className="flex flex-col gap-4">
      {navSections.map((section) => (
        <Section key={section.label ?? "top"} section={section} />
      ))}
    </nav>
  );
}

function Section({ section }: { section: NavSection }) {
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
