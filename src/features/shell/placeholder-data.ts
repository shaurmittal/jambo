import type { ShellData } from "./types";

/**
 * PLACEHOLDER. Milestone 1 has no database, so these values are typed in.
 *
 * M2 replaces all of it with reads from the database.
 *
 * Only `src/app/(app)/layout.tsx` may import this file. Every shell component
 * takes its data as props, so the swap happens in that one place.
 */
export const placeholderShellData: ShellData = {
  store: { name: "Northside Shoes", label: "Store 1", isDemo: true },
  user: { name: "Maya Okonkwo", initials: "MO" },
  calibration: { day: 5, totalDays: 7 },
};
