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
};
