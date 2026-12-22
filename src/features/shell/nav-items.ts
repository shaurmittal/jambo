import {
  Building2,
  CalendarDays,
  Package,
  Search,
  Sun,
  TrendingUp,
  Truck,
  type LucideIcon,
} from "lucide-react";

export type NavItem = {
  label: string;
  href: string;
  /** "bear" draws the Jambo bear in place of a line icon. */
  icon: LucideIcon | "bear";
};

export type NavSection = {
  /** The small uppercase heading. The first section has none. */
  label?: string;
  items: NavItem[];
};

export const navSections: NavSection[] = [
  {
    items: [
      { label: "Today", href: "/today", icon: Sun },
      { label: "Ask Jambo", href: "/ask", icon: "bear" },
    ],
  },
  {
    label: "Inventory",
    items: [
      { label: "Stock and sizes", href: "/stock", icon: Package },
      { label: "Missed demand", href: "/missed-demand", icon: Search },
      { label: "Purchasing", href: "/purchasing", icon: Truck },
    ],
  },
  {
    label: "Money",
    items: [
      { label: "Profit and loss", href: "/profit-and-loss", icon: TrendingUp },
      { label: "Suppliers", href: "/suppliers", icon: Building2 },
    ],
  },
  {
    label: "Team",
    items: [{ label: "Schedule", href: "/schedule", icon: CalendarDays }],
  },
];
