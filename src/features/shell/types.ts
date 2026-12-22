/** The sidebar items that can show a count at their right edge. */
export type NavBadgeKey = "missedDemand" | "purchasing";

export type NavBadge = {
  count: number;
  /** True paints the badge mustard. False keeps it neutral. */
  needsAttention: boolean;
};

export type ShellStore = {
  name: string;
  label: string;
  isDemo: boolean;
};

export type ShellUser = {
  name: string;
  initials: string;
};

export type Calibration = {
  day: number;
  totalDays: number;
};

/** Everything the top bar and sidebar need to know. */
export type ShellData = {
  store: ShellStore;
  user: ShellUser;
  calibration: Calibration;
  badges: Record<NavBadgeKey, NavBadge>;
};
