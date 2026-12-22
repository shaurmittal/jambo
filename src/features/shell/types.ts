export type Calibration = {
  day: number;
  totalDays: number;
};

export type ShellStore = {
  name: string;
  label: string;
  isDemo: boolean;
  /** `null` when calibration has not started. */
  calibration: Calibration | null;
};

export type ShellUser = {
  /** Their full name, or their email address if we do not know it. */
  name: string;
  email: string;
  initials: string;
};

/** Everything the top bar, sidebar and drawer need to know. */
export type ShellData = {
  user: ShellUser;
  /** `null` when the person is signed in but belongs to no store. */
  store: ShellStore | null;
};
